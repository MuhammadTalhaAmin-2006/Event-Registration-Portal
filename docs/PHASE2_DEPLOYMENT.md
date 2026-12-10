# Phase 2 VM deployment

Status: configuration prepared; not deployed or validated on a real VM. These steps assume a fresh Ubuntu 24.04 VM with Python 3.12 and PostgreSQL 16 packages. Confirm the instructor's VM OS, address, SSH access and networking before running them. Run Linux commands on the VM, not on the Mac. No Docker or Compose is used.

## 1. Understand the addresses

- VM OS: the operating system installed in the virtual computer.
- VM IP: the address your browser and SSH client use to reach it.
- SSH user: the account allowed to administer it, supplied by whoever created the VM.
- Browser → Nginx port 80 → frontend files or FastAPI on 127.0.0.1:8000 → PostgreSQL on 127.0.0.1:5432.

An example connection is `ssh YOUR_VM_USER@YOUR_VM_IP`. Replace both values; they are not real credentials. Do not share passwords/private keys in the repository. The VM network must allow your laptop to reach SSH and HTTP. NAT may require port forwarding; bridged networking may give the VM its own LAN address. Confirm the course's intended arrangement before changing networking.

## 2. Install services on the VM

```bash
sudo apt update
sudo apt install git nginx postgresql-16 python3.12-venv python3-pip
python3.12 --version
psql --version
nginx -v
sudo adduser --system --group --no-create-home --home /opt/event-portal eventportal
sudo git clone --branch phase2-rafay https://github.com/MuhammadTalhaAmin-2006/Event-Registration-Portal.git /opt/event-portal
sudo python3.12 -m venv /opt/event-portal/backend/.venv
sudo /opt/event-portal/backend/.venv/bin/python -m pip install -r /opt/event-portal/backend/requirements.txt
sudo chown -R eventportal:eventportal /opt/event-portal
```

If the checkout or service account already exists, inspect and update it instead of recreating it. Keep this branch until the team agrees to merge. No packages for the frontend are needed on the VM if the build is copied from your Mac.

## 3. Create the database (fresh VM only)

Open the configuration file:

```bash
sudo nano /etc/postgresql/16/main/postgresql.conf
```

Set `listen_addresses = '127.0.0.1'` and `port = 5432` as active, uncommented settings. In `/etc/postgresql/16/main/pg_hba.conf`, ensure TCP connections to 127.0.0.1 use `scram-sha-256`, not `trust`. Restart and inspect:

```bash
sudo systemctl restart postgresql
sudo -u postgres psql
```

Inside psql:

```sql
CREATE ROLE eventportal LOGIN;
\password eventportal
CREATE DATABASE event_registration OWNER eventportal;
\q
```

The password is entered interactively. Connect as that database user:

```bash
psql -h 127.0.0.1 -U eventportal -d event_registration
```

Run only the three `CREATE TABLE` statements from `docs/database-design.md`; the database has already been created above. Do not rerun them on an existing database. Check with `\dt` and `\d users`. Keep the database on loopback even though the website is reachable remotely.

## 4. Supply private environment values

```bash
sudo install -m 600 /dev/null /etc/event-portal.env
sudo nano /etc/event-portal.env
```

Create the environment file only once: the install command above would overwrite an existing file. For an existing deployment, edit it with nano instead.

Use this format, replacing every placeholder:

```text
DATABASE_URL=postgresql+psycopg2://eventportal:URL_ENCODED_DB_PASSWORD@127.0.0.1:5432/event_registration
JWT_SECRET=GENERATED_RANDOM_SECRET
FERNET_KEY=GENERATED_FERNET_KEY
SERVER_IP=YOUR_VM_IP
COOKIE_SECURE=false
```

The two keys can be generated on the VM with:

```bash
/opt/event-portal/backend/.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(48))'
/opt/event-portal/backend/.venv/bin/python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'
```

Paste the results only into the private environment file. A password used inside a URL must have reserved characters percent-encoded. You can use Python's `urllib.parse.quote` with `getpass.getpass()` locally to encode it without putting the plaintext in shell history. Do not commit the resulting URL. Keep the same Fernet key if moving existing encrypted phone data, or those values cannot be decrypted. This fresh-VM guide does not migrate existing user data.

systemd reads the root-only environment file before starting the unprivileged process. `COOKIE_SECURE=false` is the instructor's local HTTP configuration for Phase 2; HTTPS changes belong to the later security phase.

## 5. Install the backend service

```bash
sudo cp /opt/event-portal/deploy/event-portal.service /etc/systemd/system/event-portal.service
sudo systemd-analyze verify /etc/systemd/system/event-portal.service
sudo systemctl daemon-reload
sudo systemctl enable --now event-portal
sudo systemctl status event-portal --no-pager
curl http://127.0.0.1:8000/api/v1/health
```

The service runs Uvicorn directly, an allowed backend option, without a development reload watcher. systemd manages boot and restart. FastAPI binds only to loopback because Nginx is the public entry point. If it fails:

```bash
sudo journalctl -u event-portal -n 60 --no-pager
```

Do not publish logs containing secrets. The existing health response uses `database_connected`; confirm it is true.

## 6. Build on the Mac and copy the frontend

Install a normal Node release supported by the checked-in Vite version (Node 22.12+ or a compatible later release). From the project frontend folder:

```bash
npm ci
npm run build
scp -r dist YOUR_VM_USER@YOUR_VM_IP:~/event-portal-dist
```

For updates, use a fresh remote upload directory so that `dist` does not become nested inside an old directory. On the VM:

```bash
sudo install -d -m 755 /var/www/event-portal
sudo cp -R ~/event-portal-dist/. /var/www/event-portal/
sudo chown -R root:www-data /var/www/event-portal
sudo find /var/www/event-portal -type d -exec chmod 755 {} \;
sudo find /var/www/event-portal -type f -exec chmod 644 {} \;
```

Only built public files belong here, never backend source, `.env`, database dumps or private keys. Future builds change hashed asset names; copying the new build preserves old assets, which can be cleaned up separately after verifying the release.

## 7. Configure Nginx

```bash
sudo cp /opt/event-portal/deploy/nginx.conf /etc/nginx/sites-available/event-portal
sudo ln -s /etc/nginx/sites-available/event-portal /etc/nginx/sites-enabled/event-portal
```

If the link already exists, do not recreate it. On a fresh VM, disable only Ubuntu's default site link if it is still enabled:

```bash
sudo unlink /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
```

Do not remove another application's site. For a VM hosting multiple sites, set `server_name` to the actual domain and coordinate port/site configuration. `/api/` retains its full path when proxied to FastAPI; other URLs fall back to Vue's index.html. Nginx overwrites forwarded headers with the actual client information; Uvicorn trusts only the local proxy. Use the site on port 80, not `vite preview`, for deployment.

## 8. Verify and save evidence

```bash
curl -i http://127.0.0.1/api/v1/health
curl -i http://127.0.0.1/events
sudo ss -ltnp
sudo systemctl is-enabled event-portal
sudo systemctl is-active event-portal nginx
```

From your laptop, open `http://YOUR_VM_IP/events`. Confirm event listing/details, signup/login/logout, registration, and admin creation/edit/delete. Register a dedicated admin account, then have the database administrator explicitly promote that account's exact email using a parameterized administrative operation or an inspected psql statement; public signup must never choose its own role. Do not promote unrelated accounts or publish credentials.

Capture desktop/mobile pages, successful/failed registration, denied non-admin access, Nginx status, systemd status, listener addresses, and the health result. Confirm refreshing a deep link like `/events/ID` works. After saving work, reboot the VM and repeat the health/page checks to prove services start automatically. These VM steps are pending, not passed.

Known backend dependency: deleting an event with registrations is currently blocked by the foreign key and surfaces as a server error. The frontend reports failure; agree on a policy with Talha rather than deleting registrations silently. His dashboard registration-list UI is still a placeholder.

## Reference documentation

- Nginx proxy_pass and proxy_set_header: https://nginx.org/en/docs/http/ngx_http_proxy_module.html
- Nginx try_files: https://nginx.org/en/docs/http/ngx_http_core_module.html#try_files
- Uvicorn proxy and server settings: https://uvicorn.dev/settings/
