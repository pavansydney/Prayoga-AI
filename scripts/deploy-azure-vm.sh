#!/usr/bin/env bash

# Azure action Run Command starts scripts with /bin/sh.
if [ -z "${BASH_VERSION:-}" ]; then
  exec /bin/bash "$0" "$@"
fi

set -euo pipefail

readonly REPOSITORY=https://github.com/pavansydney/Prayoga-AI.git
readonly RELEASES=/opt/prayoga/releases
readonly DATABASE=/var/lib/prayoga/prayoga.db
readonly ENVIRONMENT=/etc/prayoga/api.env

archive=''
listing=''
previous=''
backup=''
schema_before=''
maintenance=0
switched=0
migrations_changed=0

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

current_main() {
  local refs commit rest
  refs=$(git ls-remote --exit-code "$REPOSITORY" refs/heads/main)
  read -r commit rest <<< "$refs"
  printf '%s\n' "$commit"
}

health_ready() {
  local url="$1"
  curl --fail --silent --max-time 3 "$url" 2>/dev/null |
    python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("status") == "ok" and d.get("sarvam") == "key_present" else 1)' 2>/dev/null
}

finish() {
  local result=$? schema_after=''
  trap - EXIT
  if (( result != 0 && maintenance )); then
    echo 'Deployment failed; stopping services for recovery.' >&2
    systemctl stop prayoga-web prayoga-api || echo 'Could not stop services.' >&2
    if (( switched )); then
      schema_after=$(sqlite3 "$DATABASE" \
        'SELECT group_concat(version_num) FROM alembic_version;' 2>/dev/null) || schema_after=''
    fi
    if (( ! switched )) || {
      (( ! migrations_changed )) &&
        [[ -n "$schema_after" && "$schema_before" == "$schema_after" ]]
    }; then
      if (( switched )); then
        ln -sfnT "$previous" /opt/prayoga/current
      fi
      if systemctl start prayoga-api prayoga-web; then
        echo 'Previous release restarted.' >&2
      else
        echo 'Previous release did not restart; manual recovery is required.' >&2
      fi
    else
      printf 'Migration may have changed the database. Services remain stopped; review backup %s before recovery.\n' "$backup" >&2
    fi
  fi
  [[ -z "$archive" ]] || rm -f -- "$archive"
  [[ -z "$listing" ]] || rm -f -- "$listing"
  exit "$result"
}

main() {
  local commit="${1:-}" run_id="${2:-}" attempt="${3:-}"
  local release free_kb diff_status ready=0 iteration

  [[ "$commit" =~ ^[0-9a-f]{40}$ ]] || fail 'Invalid commit SHA.'
  [[ "$run_id" =~ ^[0-9]+$ && "$attempt" =~ ^[0-9]+$ ]] ||
    fail 'Invalid workflow run identifier.'
  (( EUID == 0 )) || fail 'This script must run as root.'
  trap finish EXIT
  exec 9>/run/lock/prayoga-deploy.lock
  flock -n 9 || fail 'Another deployment is in progress.'

  if [[ "$(current_main)" != "$commit" ]]; then
    printf 'PRAYOGA_DEPLOY_SKIPPED=%s\n' "$commit"
    return
  fi
  grep -qx 'DATABASE_URL=sqlite:////var/lib/prayoga/prayoga.db' "$ENVIRONMENT" ||
    fail 'Database configuration does not match the supported SQLite deployment.'
  [[ -f "$DATABASE" ]] || fail 'SQLite database is missing.'
  previous=$(readlink -f /opt/prayoga/current)
  [[ "$previous" == "$RELEASES/"* && -d "$previous/backend/migrations" ]] ||
    fail 'Current release is not recognized.'
  free_kb=$(df -Pk "$RELEASES" | awk 'NR == 2 {print $4}')
  (( free_kb >= 2097152 )) || fail 'Less than 2 GiB of disk space remains.'
  release="$RELEASES/${commit}-${run_id}-${attempt}"
  [[ ! -e "$release" ]] || fail 'Release directory already exists.'

  archive=$(mktemp /tmp/prayoga-release.XXXXXXXX.tar.gz)
  listing=$(mktemp /tmp/prayoga-list.XXXXXXXX)
  curl --fail --silent --show-error --location --retry 2 --connect-timeout 10 \
    --max-time 300 "https://codeload.github.com/pavansydney/Prayoga-AI/tar.gz/$commit" \
    --output "$archive"
  tar -tzf "$archive" > "$listing"
  if grep -Eq '(^|/)(\.\.)(/|$)|/(backend|frontend)/(.*/)?(\.env[^/]*|\.venv|node_modules|\.next|\.git)(/|$)|/(backend|frontend)/.*\.(db|sqlite3?|pem|pfx|key)$' "$listing"; then
    fail 'Archive contains an unsafe or sensitive application path.'
  fi
  chmod 644 "$archive"
  install -d -m 755 -o azureuser -g azureuser "$release"
  sudo -H -u azureuser bash -c '
    umask 022
    tar -xzf "$1" -C "$2" --strip-components=1 --wildcards "*/backend/*" "*/frontend/*"
  ' bash "$archive" "$release"
  [[ -f "$release/backend/requirements.txt" && -f "$release/frontend/package-lock.json" ]] ||
    fail 'Release archive is missing application files.'
  printf '%s\n' "$commit" > "$release/.commit"
  sudo -H -u azureuser env RELEASE="$release" PATH="/opt/node24/bin:$PATH" \
    NEXT_TELEMETRY_DISABLED=1 BACKEND_URL=http://127.0.0.1:8000 bash -c '
      set -euo pipefail
      umask 022
      cd "$RELEASE/backend"
      python3 -m venv .venv
      .venv/bin/python -m pip install -r requirements.txt
      .venv/bin/python -m pip check
      cd "$RELEASE/frontend"
      npm ci
      npm run build
      test -s .next/BUILD_ID
    '
  install -d -o prayoga-web -g prayoga-web "$release/frontend/.next/cache"
  chown -R prayoga-web:prayoga-web "$release/frontend/.next/cache"

  diff_status=0
  diff -qr --exclude=__pycache__ --exclude='*.pyc' \
    "$previous/backend/migrations" "$release/backend/migrations" > /dev/null ||
    diff_status=$?
  (( diff_status <= 1 )) || fail 'Could not compare migrations.'
  (( diff_status == 0 )) || migrations_changed=1
  cmp -s "$previous/backend/alembic.ini" "$release/backend/alembic.ini" ||
    migrations_changed=1
  if [[ "$(current_main)" != "$commit" ]]; then
    printf 'PRAYOGA_DEPLOY_SKIPPED=%s\n' "$commit"
    return
  fi

  maintenance=1
  systemctl stop prayoga-web prayoga-api
  schema_before=$(sqlite3 "$DATABASE" \
    'SELECT group_concat(version_num) FROM alembic_version;')
  [[ -n "$schema_before" ]] || fail 'Could not read the current database schema.'
  install -d -m 700 -o root -g root /var/backups/prayoga
  backup="/var/backups/prayoga/pre-${commit:0:12}-${run_id}-${attempt}.db"
  [[ ! -e "$backup" ]] || fail 'Backup already exists.'
  (umask 077; sqlite3 "$DATABASE" ".backup '$backup'")
  [[ "$(sqlite3 "$backup" 'PRAGMA integrity_check;')" == 'ok' ]] ||
    fail 'Backup integrity check failed.'
  printf 'Database backup: %s\n' "$backup"

  ln -sfnT "$release" /opt/prayoga/current
  switched=1
  systemctl start prayoga-api prayoga-web
  for iteration in {1..30}; do
    if systemctl is-active --quiet prayoga-api &&
      systemctl is-active --quiet prayoga-web &&
      health_ready http://127.0.0.1:8000/api/v1/health &&
      health_ready http://127.0.0.1:3000/api/v1/health; then
      ready=1
      break
    fi
    sleep 2
  done
  (( ready )) || fail 'New release did not pass health checks.'
  maintenance=0
  printf 'PRAYOGA_DEPLOY_SUCCEEDED=%s\n' "$commit"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  main "$@"
fi
