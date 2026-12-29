# PRAYOGA AI | Azure deployment from Windows

Prepared for commit 7ad8e1c. Goal: one HTTPS URL for a small, time-limited hackathon pilot. Follow in order. The Windows blocks run in PowerShell on your PC. The Linux blocks run in the SSH terminal on the VM. Stop at any failed command. Never paste a private key, Sarvam key, or .env into chat, GitHub, screenshots or a support ticket.

## 1. Choose the setup and set a spending limit

Browser → Azure public DNS + HTTPS → Caddy → Next.js on 127.0.0.1:3000 → /api/* rewrite → FastAPI on 127.0.0.1:8000 → SQLite on a managed OS disk and Sarvam over outbound HTTPS.

This is a single server and a single point of failure. It uses the repository's current SQLite driver, one API process and automatic Alembic migrations. Next.js reads BACKEND_URL while building rewrites. Both processes share localhost. No Docker, external database, domain purchase, public API port or key in frontend code is needed. This is a fresh cloud database. Your local students and history stay local.

1. Open [Azure portal](https://portal.azure.com/) → Subscriptions → choose your active subscription. Check remaining credit, expiry, allowed regions and whether you can create a resource group, VM and networking. The Azure credit balance and Sarvam balance are separate.
2. In [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/) price a Linux VM for your region and hours, Standard SSD managed disk, Standard public IPv4, outbound traffic and any backups. Check the VM creation estimate too. A running VM bills while idle. No free tier is assumed.
3. In Cost Management + Billing → Cost Management → Budgets → Add, scope to the subscription or the dedicated group you create below. Choose a monthly amount you accept, actual alerts at 50%, 80%, 100% and your email. Costs arrive with a delay. A budget sends alerts and does not shut anything down. [Microsoft budget guide](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets).
4. Open Resource groups → Create → select the subscription → name it rg-prayoga-pilot → choose Central India if available, otherwise a nearby permitted region → Review + create → Create. Keep unrelated resources out of this group.

## 2. Prepare a release on Windows

Open PowerShell in the project. The example uses a committed Git snapshot, so uncommitted work is excluded. Review any differences before proceeding. Use a fresh release name for each deployment. Keep this PowerShell window open.

```powershell
Set-Location 'C:\path\to\Prayoga-AI'
git status --short
git log -1 --oneline
Get-Command git, ssh, scp, tar
$release = git rev-parse --short HEAD
$bundle = Join-Path $env:TEMP "prayoga-$release.tar.gz"
git archive --format=tar.gz --output="$bundle" HEAD backend frontend
if ($LASTEXITCODE -ne 0) { throw "Archive failed" }
$files = tar -tzf $bundle
$files | Select-String '(^|/)(\.env[^/]*|\.venv|node_modules|\.next|\.git)(/|$)|\.(db|sqlite3?|pem|pfx|key)$'
Get-FileHash $bundle -Algorithm SHA256
```

Expected: no sensitive file matches. If there are matches, inspect and exclude sensitive files before uploading. Review the tracked files for embedded credentials too. Git archive omits untracked files but cannot remove secrets already committed. Record your release ID and hash. Never upload the full development directory.

Optional preflight if the repo's local dependencies are installed:

```powershell
Push-Location backend
.\.venv\Scripts\python.exe -m pytest -q
Pop-Location
Push-Location frontend
npm.cmd run lint
npm.cmd run typecheck
Pop-Location
```

Resolve failures before releasing. Run the production build on Linux below so the Next.js dependencies match the server.

## 3. Create the Linux VM

Follow [Microsoft's portal VM guide](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/quick-create-portal) with these settings.

1. Search Virtual machines → Create → Azure virtual machine. Choose the subscription and rg-prayoga-pilot.
2. Name vm-prayoga-pilot. Use the same region as the group if available. Choose no infrastructure redundancy for this pilot, Ubuntu Server 24.04 LTS x64 Gen2, standard non-Spot pricing. Prefer 2 vCPUs and 4 GiB RAM (Standard_B2s if available). If the build runs out of memory, resize to 8 GiB after checking cost. Avoid ARM for the commands below.
3. Authentication → SSH public key. Username azureuser. Generate a new key pair, name prayoga-pilot-key. Select **None** for public inbound ports initially. Do not use password login.
4. Disks → Standard SSD, managed persistent OS disk, at least 32 GiB. Avoid an ephemeral OS disk. Review the delete-with-VM options. The database will be on this disk.
5. Networking → new VNet and subnet are fine. Pick a new Standard static public IPv4 address. Ensure a network security group (NSG) is attached. Do not select a load balancer or open all ports. Allow outbound internet for package installation, certificate issuance and Sarvam.
6. Management → optionally enable auto-shutdown with the intended time zone for testing. Disable or reschedule it for the judging window. Review monitoring and backup charges before enabling optional services.
7. Review + create. Check subscription, region, price, disk and networking. Only click Create if you accept the cost. Download the private key when prompted and store it securely. Never share it. Wait for deployment complete → Go to resource.

## 4. Configure inbound access and a public hostname

VM → Networking → Network settings → Network security group → Inbound security rules → Add. Check for broader existing allow rules. Use destination Any for a dedicated single-VM NSG, source port *, action Allow, protocol TCP. If both subnet and NIC have NSGs, both must permit the required traffic.

| Priority | Name | Source | Destination port |
|---|---|---|---|
| 100 | SSH-my-PC | Your current public IPv4 address with /32 | 22 |
| 110 | HTTP-certificates | Internet | 80 |
| 120 | HTTPS-testers | Your public IP /32 initially | 443 |

Use the portal's My IP option where available. Do not use your local 192.168.x.x address. If you change Wi-Fi, update rule 100. Never open 3000, 8000 or database ports. For a private pilot add testers' public IPs to 443. To share publicly change 443 to Internet only after section 10. Port 80 is needed for HTTP certificate validation and redirects. Inspect the effective security rules if a connection fails.

VM → Overview → click the Public IP resource → Configuration → DNS name label → choose a unique lowercase label such as prayoga-pilot-4827 → Save. Copy the **actual full DNS name** from Azure. It may include a generated suffix. [Azure DNS label instructions](https://learn.microsoft.com/en-us/azure/virtual-machines/create-fqdn).

## 5. Connect and upload

Windows PowerShell, same window as section 2. Replace the hostname with the real one without https:// or a trailing slash. Adjust the key filename/location to the downloaded file.

```powershell
$fqdn = 'PASTE-AZURE-FQDN-HERE'
$key = Join-Path $HOME 'Downloads\prayoga-pilot-key.pem'
Test-Path $key
Resolve-DnsName $fqdn
Test-NetConnection $fqdn -Port 22
```

Expect True, the VM's public IP and TcpTestSucceeded True. Secure the key in your user profile. Do not overwrite an existing key.

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.ssh" | Out-Null
$privateKey = Join-Path $HOME '.ssh\prayoga-pilot-key.pem'
if (Test-Path $privateKey) { throw "Key already exists. Verify which key to use." }
Move-Item -LiteralPath $key -Destination $privateKey
$me = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
icacls.exe $privateKey /inheritance:r /grant:r "${me}:(R)"
ssh -i $privateKey "azureuser@$fqdn"
```

On first connection compare the displayed fingerprint against the VM portal → Run command → RunShellScript output from **ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub** for an ED25519 host key. If SSH identifies another algorithm, use its matching host public key. Accept only a match. Type **exit** to return to Windows. Then upload.

```powershell
scp -i $privateKey $bundle "azureuser@${fqdn}:/home/azureuser/"
ssh -i $privateKey "azureuser@$fqdn"
```

From here run the Bash blocks on Ubuntu. If you reconnect later, re-set REL, APP and DOMAIN as shown below.

## 6. Install server software and unpack the release

Replace both values with the actual release ID from Windows and the Azure DNS name. Do not type the angle brackets or protocol. Keep the same SSH session open.

```bash
REL=7ad8e1c
DOMAIN=PASTE-AZURE-FQDN-HERE
APP=/opt/prayoga/releases/$REL
sha256sum "$HOME/prayoga-$REL.tar.gz"
uname -m
df -h /
free -h
```

Compare the checksum to Windows, ignoring letter case. Expect x86_64. Stop on a mismatch.

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl xz-utils python3-venv python3-pip build-essential sqlite3 caddy
python3 --version
caddy version
```

Use Python 3.12 on Ubuntu 24.04. If apt cannot locate Caddy, use the [official Caddy Debian/Ubuntu installation steps](https://caddyserver.com/docs/install#debian-ubuntu-raspbian) and verify caddy version again. Install Node.js 24 from the [official Node distribution](https://nodejs.org/dist/latest-v24.x/) with a checksum check. This uses an isolated install directory on a fresh VM.

```bash
(
  set -eu
  work=$(mktemp -d)
  cd "$work"
  base=https://nodejs.org/dist/latest-v24.x
  curl -fsSLO "$base/SHASUMS256.txt"
  pkg=$(awk '$2 ~ /^node-v24\.[0-9]+\.[0-9]+-linux-x64.tar.xz$/ {print $2}' SHASUMS256.txt)
  test -n "$pkg"
  curl -fsSLO "$base/$pkg"
  grep -F "  $pkg" SHASUMS256.txt | sha256sum -c -
  sudo install -d /opt/node24
  sudo tar -xJf "$pkg" -C /opt/node24 --strip-components=1
)
export PATH=/opt/node24/bin:$PATH
node -v
npm -v
```

Expect checksum OK and v24.x. Apply security updates periodically and refresh the Node installation when a new security release is available. Create separate non-login users so the frontend cannot read the API key or database.

```bash
sudo useradd --system --user-group --home-dir /var/lib/prayoga --shell /usr/sbin/nologin prayoga-api
sudo useradd --system --user-group --home-dir /var/lib/prayoga-web --shell /usr/sbin/nologin prayoga-web
sudo install -d -m 750 -o prayoga-api -g prayoga-api /var/lib/prayoga
sudo install -d -m 750 -o prayoga-web -g prayoga-web /var/lib/prayoga-web
sudo install -d -m 755 /opt/prayoga/releases
sudo install -d -m 755 -o azureuser -g azureuser "$APP"
tar -xzf "$HOME/prayoga-$REL.tar.gz" -C "$APP"
ls "$APP/backend" "$APP/frontend"
```

## 7. Build both services

Use the normal azureuser account. Do not run npm or pip as root. No Sarvam secret is needed for building.

```bash
cd "$APP/backend"
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
cd "$APP/frontend"
export PATH=/opt/node24/bin:$PATH
export NEXT_TELEMETRY_DISABLED=1
export BACKEND_URL=http://127.0.0.1:8000
npm ci
npm run build
test -s .next/BUILD_ID && echo "Frontend built"
sudo install -d -o prayoga-web -g prayoga-web "$APP/frontend/.next/cache"
sudo chown -R prayoga-web:prayoga-web "$APP/frontend/.next/cache"
```

Expect no broken Python dependencies and a completed Next build. If any pinned version is unavailable, check the package index and Linux compatibility. Do not silently replace the lockfile or unpin the whole dependency set. If the build is killed, check free -h and the VM kernel logs. A larger VM may be required during builds. Confirm the new price before resizing.

## 8. Configure secrets and credit controls

Use a dedicated restricted Sarvam key for this pilot if available. These are suggested conservative settings for a small trial. Keep the key in a root-only file outside the release. A managed identity and Azure Key Vault are preferable for longer deployments. A VM administrator still has access to this file.

```bash
sudo install -d -m 700 /etc/prayoga
sudo install -m 600 /dev/null /etc/prayoga/api.env
sudo nano /etc/prayoga/api.env
```

The install command above is for first setup only. Repeating it clears the file. Paste these settings in nano, replacing the two placeholders. Use the actual hostname with https:// and no trailing slash. Enter the key only in the editor. Save with Ctrl+O, Enter, Ctrl+X.

```dotenv
DATABASE_URL=sqlite:////var/lib/prayoga/prayoga.db
CORS_ORIGINS=https://PASTE-AZURE-FQDN-HERE
SARVAM_API_KEY=PASTE-PRIVATE-KEY-HERE
SARVAM_LLM_MODEL=sarvam-105b
SARVAM_STT_MODEL=saaras:v4
SARVAM_TTS_MODEL=bulbul:v4-flash
AI_GENERATION_ENABLED=true
VOICE_INPUT_ENABLED=true
AI_TRANSLATION_ENABLED=true
DOCUMENT_AI_ENABLED=false
AI_MAX_RETRIES=0
AI_CACHE_ENABLED=true
AI_MAX_REQUESTS_PER_MINUTE=6
AI_APP_REQUESTS_PER_MINUTE=20
AI_DAILY_REQUEST_LIMIT=80
AI_DAILY_LLM_LIMIT=50
AI_DAILY_STT_LIMIT=12
AI_DAILY_TTS_LIMIT=12
AI_DAILY_TRANSLATION_LIMIT=6
AI_MAX_AUDIO_DURATION_SECONDS=20
AI_MAX_FILE_SIZE_MB=5
```

The four slashes before var specify an absolute SQLite path. These are application request counts, not currency or a guaranteed credit cap. A single exercise can generate several calls. Monitor the Sarvam dashboard before and after each pilot. Use a provider spending limit if available. Document AI starts disabled here to limit receipt privacy and extra calls. To test it later, set DOCUMENT_AI_ENABLED=true, AI_DAILY_DOCUMENT_LIMIT=2 and AI_DAILY_DOCUMENT_READ_LIMIT=20 in the same file, restart the API and use only synthetic or redacted receipts. If costs spike stop the API and revoke the pilot key. Never use NEXT_PUBLIC_ for secrets.

## 9. Keep both services running after logout and reboot

Only continue after a successful build. Create the first release link.

```bash
sudo ln -s "$APP" /opt/prayoga/current
sudo tee /etc/systemd/system/prayoga-api.service >/dev/null <<'UNIT'
[Unit]
Description=PRAYOGA FastAPI
After=network-online.target
Wants=network-online.target

[Service]
User=prayoga-api
Group=prayoga-api
WorkingDirectory=/opt/prayoga/current/backend
EnvironmentFile=/etc/prayoga/api.env
Environment=PYTHONDONTWRITEBYTECODE=1
ExecStart=/opt/prayoga/current/backend/.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
Restart=on-failure
RestartSec=5
PrivateTmp=true
NoNewPrivileges=true
UMask=0077

[Install]
WantedBy=multi-user.target
UNIT

sudo tee /etc/systemd/system/prayoga-web.service >/dev/null <<'UNIT'
[Unit]
Description=PRAYOGA Next.js
After=network-online.target prayoga-api.service

[Service]
User=prayoga-web
Group=prayoga-web
WorkingDirectory=/opt/prayoga/current/frontend
Environment=NODE_ENV=production
Environment=NEXT_TELEMETRY_DISABLED=1
Environment=BACKEND_URL=http://127.0.0.1:8000
Environment=PATH=/opt/node24/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=/opt/node24/bin/node node_modules/next/dist/bin/next start --hostname 127.0.0.1 --port 3000
Restart=on-failure
RestartSec=5
PrivateTmp=true
NoNewPrivileges=true

[Install]
WantedBy=multi-user.target
UNIT

sudo systemctl daemon-reload
sudo systemctl enable --now prayoga-api prayoga-web
sleep 6
sudo systemctl is-active prayoga-api prayoga-web
curl -fsS http://127.0.0.1:8000/api/v1/health
curl -fsS http://127.0.0.1:3000/api/v1/health
sudo -u prayoga-api sqlite3 /var/lib/prayoga/prayoga.db 'SELECT version_num FROM alembic_version;'
```

Expect two active services, two JSON responses with status ok and sarvam key_present, and a migration version. The application runs migrations at startup. Health checks do not call Sarvam. A present key may still be invalid. If direct API works but port 3000 fails, verify BACKEND_URL and rebuild. Review [Next.js self-hosting](https://nextjs.org/docs/app/guides/self-hosting).

## 10. Enable HTTPS

Check that DOMAIN prints the correct DNS name. On a fresh VM only, save the default Caddy configuration and replace it. The configuration below proxies through Next.js, preserving the existing same-origin API routing. Do not overwrite an existing shared server configuration.

```bash
echo "$DOMAIN"
sudo cp -n /etc/caddy/Caddyfile /etc/caddy/Caddyfile.original
sudo tee /etc/caddy/Caddyfile >/dev/null <<EOF
$DOMAIN {
    encode gzip
    header X-Content-Type-Options nosniff
    header Referrer-Policy strict-origin-when-cross-origin
    reverse_proxy 127.0.0.1:3000
}
EOF
sudo caddy fmt --overwrite /etc/caddy/Caddyfile
sudo caddy validate --config /etc/caddy/Caddyfile
sudo systemctl enable --now caddy
sudo systemctl reload caddy
sudo journalctl -u caddy -n 30 --no-pager
sudo ss -ltnp
```

Caddy should obtain and renew a certificate when DNS points to the VM and the certificate authority can reach it. Allow time for DNS and issuance. With restricted 443, keep 80 public for HTTP-01 validation. If issuance fails, inspect logs for DNS, CA rate limits or challenge errors. If necessary use a domain you control with an A record to the static IP, change DOMAIN and CORS_ORIGINS, reload Caddy and restart the API. Never bypass certificate warnings. See [Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https).

On Windows, open a second PowerShell window, set the actual DNS name again and verify:

```powershell
$fqdn = 'PASTE-AZURE-FQDN-HERE'
Invoke-RestMethod "https://$fqdn/api/v1/health"
Start-Process "https://$fqdn/ask"
```

Expected: valid HTTPS, the app loads, no request to the visitor's localhost. Verify only Caddy listens publicly on web ports. SSH must remain restricted.

## 11. Test before inviting builders

1. Use a private browser window. Check onboarding with a test nickname and open Discover. Avoid real student names, personal documents or sensitive audio. Tell testers which inputs go to Sarvam and obtain consent.
2. Record the Sarvam credit balance. Ask for one generated problem. Check whether its quantities, units and answer agree. Submit an answer and a short explanation. This uses live credits.
3. Switch between English, Telugu and Hindi. Verify numbers stay unchanged. Test Listen, allow microphone permission on the HTTPS origin, review a short transcript, then deny permission and check typing still works.
4. Check Growth. In a maintenance window run **sudo systemctl restart prayoga-api**. Reopen Growth in the same browser profile and confirm history survived. Do not clear the browser's session storage to test persistence.
5. Check the Sarvam usage change. Inspect the browser Network panel for failed requests. API credentials must never appear in browser assets, responses or screenshots. Avoid sharing session tokens from developer tools.
6. Test from a mobile phone on a different network. Add its IP to the 443 rule or open 443 to Internet when ready for unrestricted testing. A public URL can be used by strangers. CORS does not authenticate requests. For a small private test keep the IP allowlist. For a public review, confirm external visitors can get in without your Azure account or local computer.
7. Only after testing, share **https://YOUR-AZURE-FQDN/**. For the public hackathon update, use [Sarvam's leaderboard update form](https://www.sarvam.ai/year-end-hackathon) with the registered email, repo, live link and genuine demo. Keep the VM running through review. Approval and points are up to Sarvam.

## 12. Diagnose failures

Run these on the VM. Read locally and redact keys, authorization headers and learner data before sharing any log excerpt.

```bash
sudo systemctl status prayoga-api prayoga-web caddy --no-pager
sudo journalctl -u prayoga-api -n 60 --no-pager
sudo journalctl -u prayoga-web -n 60 --no-pager
sudo journalctl -u caddy -n 60 --no-pager
df -h /
free -h
```

| Symptom | What to check |
|---|---|
| SSH times out | VM running, correct public IP, rule 100 matches current public IP, port 22 allowed on your network |
| SSH permission denied | Username azureuser and matching private key. Do not make the key world-readable |
| API startup error | Python package install, backend/alembic.ini, database directory ownership and the absolute URL |
| Server responds 502 | Check services, then curl 8000 and 3000 separately. Do not expose them through the NSG |
| Health shows key_missing | Check the key name inside sudo nano /etc/prayoga/api.env and restart prayoga-api |
| Health OK but generation fails | Inspect API error code, provider balance, model access, usage limits and validation errors. Do not repeatedly retry billable requests |
| Microphone fails | Check trusted HTTPS, browser site permission, device settings and another supported browser |
| Mobile cannot load | Check DNS, 443 source rule, current public IP and auto-shutdown |
| API returns 429 | Respect the limit, inspect usage and wait for reset before raising limits |
| SQLite locked | Verify one API worker, one instance and no second writer or concurrent migrations |

## 13. Updates, backups and rollback

Before a release, make a consistent backup. Backups contain learner data. Keep them private and encrypted, and retain only as long as necessary. A copy on the same disk cannot protect against disk deletion. Store a protected off-VM copy before deleting or replacing the VM.

```bash
sudo install -d -m 700 /var/backups/prayoga
BACKUP=/var/backups/prayoga/$(date -u +%Y%m%dT%H%M%SZ).db
sudo sqlite3 /var/lib/prayoga/prayoga.db ".backup '$BACKUP'"
sudo sqlite3 "$BACKUP" 'PRAGMA integrity_check;'
echo "$BACKUP"
readlink -f /opt/prayoga/current
```

Expect ok. Save the backup path and previous release path. For off-VM recovery, configure [Azure VM Backup](https://learn.microsoft.com/en-us/azure/backup/quick-backup-vm-portal) after checking costs, or transfer the backup securely to approved encrypted storage. Verify recovery before relying on a backup.

1. Create and upload the new archive as in sections 2 and 5, reusing the existing private key. Do not move the key again.
2. On Ubuntu set REL to the new commit, APP=/opt/prayoga/releases/$REL, verify the checksum and repeat only the release directory creation and tar extraction at the end of section 6. Do not reinstall users or erase api.env.
3. Repeat section 7 in the new directory. Review migration compatibility. Schedule brief downtime, stop writes and take another backup using the block above immediately before switching.
4. Run these commands in the same session after confirming APP is the new path:

```bash
PREVIOUS=$(readlink -f /opt/prayoga/current)
echo "$PREVIOUS"
echo "$APP"
test -s "$APP/frontend/.next/BUILD_ID" && test -x "$APP/backend/.venv/bin/python" && echo "Release files ready"
```

Only if ready:

```bash
sudo systemctl stop prayoga-web prayoga-api
sudo ln -sfn "$APP" /opt/prayoga/current
sudo systemctl start prayoga-api prayoga-web
sleep 6
curl -fsS http://127.0.0.1:3000/api/v1/health
```

Repeat the external smoke test. For rollback with a compatible schema, stop both services, run **sudo ln -sfn "$PREVIOUS" /opt/prayoga/current** and start both again. If a migration is incompatible, keep both services stopped. Restoring an older database loses changes made since the backup. Preserve a backup of the failed state, confirm the correct pre-release backup and accept the data-loss window before restoring. With both services stopped and BACKUP pointing to the verified pre-release file:

```bash
sudo sqlite3 /var/lib/prayoga/prayoga.db ".restore '$BACKUP'"
sudo chown prayoga-api:prayoga-api /var/lib/prayoga/prayoga.db
sudo chmod 600 /var/lib/prayoga/prayoga.db
sudo ln -sfn "$PREVIOUS" /opt/prayoga/current
sudo systemctl start prayoga-api prayoga-web
```

## 14. End of testing

- To immediately pause paid AI access, run **sudo systemctl stop prayoga-api**. This also pauses the other API features. Revoke or rotate the pilot key if exposure is suspected.
- For a temporary shutdown select VM → Stop in the Azure portal and verify **Stopped (deallocated)**. An OS shutdown alone can leave compute charges running. Disks, IPs, backups and other retained services can still cost money. See [Azure billing states](https://learn.microsoft.com/en-us/azure/virtual-machines/states-billing).
- When permanently finished, verify the off-VM backup, revoke the pilot key, review every resource in rg-prayoga-pilot and delete the resource group only if everything in it may be destroyed. Check any backup vault, retained disks and Cost Management afterward. The live link will stop working.
- For larger deployments, plan managed PostgreSQL with an installed driver and tested migrations, shared rate limiting, managed secrets, access controls, monitoring and automated backups before adding replicas.
