#!/usr/bin/env bash

set -euo pipefail

readonly SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/deploy-azure-vm.sh"

run_case() {
  local scenario="$1" output status
  set +e
  output=$(
    {
      source "$SCRIPT"
      maintenance=1
      previous=/opt/prayoga/releases/previous
      backup=/var/backups/prayoga/test.db
      schema_before=0002
      systemctl() { printf 'SYSTEMCTL:%s\n' "$*"; }
      ln() { printf 'LINK:%s\n' "$*"; }
      sqlite3() {
        if [[ "$scenario" == schema_unknown ]]; then
          return 1
        fi
        if [[ "$scenario" == schema_changed ]]; then
          echo 0003
        else
          echo 0002
        fi
      }
      case "$scenario" in
        before_switch) switched=0; migrations_changed=1 ;;
        unchanged) switched=1; migrations_changed=0 ;;
        migration_changed) switched=1; migrations_changed=1 ;;
        schema_changed|schema_unknown) switched=1; migrations_changed=0 ;;
      esac
      false || finish
    } 2>&1
  )
  status=$?
  set -e
  [[ "$status" -ne 0 ]] || { echo "$scenario: failure was not reported" >&2; exit 1; }
  [[ "$output" == *'SYSTEMCTL:stop prayoga-web prayoga-api'* ]] ||
    { echo "$scenario: services were not stopped" >&2; exit 1; }
  case "$scenario" in
    before_switch)
      [[ "$output" == *'SYSTEMCTL:start prayoga-api prayoga-web'* && "$output" != *'LINK:'* ]] ||
        { echo "$scenario: previous release was not restarted" >&2; exit 1; } ;;
    unchanged)
      [[ "$output" == *'LINK:-sfnT /opt/prayoga/releases/previous /opt/prayoga/current'* &&
         "$output" == *'SYSTEMCTL:start prayoga-api prayoga-web'* ]] ||
        { echo "$scenario: rollback was not attempted" >&2; exit 1; } ;;
    *)
      [[ "$output" != *'LINK:'* && "$output" != *'SYSTEMCTL:start'* &&
         "$output" == *'Services remain stopped'* ]] ||
        { echo "$scenario: unsafe rollback was attempted" >&2; exit 1; } ;;
  esac
  echo "$scenario: passed"
}

main() {
  local scenario
  for scenario in before_switch unchanged migration_changed schema_changed schema_unknown; do
    run_case "$scenario"
  done
}

main "$@"
