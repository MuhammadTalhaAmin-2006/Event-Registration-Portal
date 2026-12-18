# Phase 2 deployment on two Ubuntu servers

Verified on 18 December 2026 using VMware Fusion, Ubuntu Server 24.04 and application revision `d0c9eb3`. For an existing installation, start with [verification](#5-verify-the-running-portal). The setup steps assume fresh, dedicated lab VMs.

```text
Mac browser   192.168.48.1
  └── HTTP → 192.168.48.10:80   VM1 Nginx
              ├── /             Vue files in /var/www/app
              └── /api/ → api.lab.local:8000
                           192.168.48.20:8000   VM2 Gunicorn + FastAPI
                              └── TCP → 127.0.0.1:5432   PostgreSQL on VM2
```

## 1. Configure the private network

Create a host-only network (`vmnet2` in Fusion) with subnet `192.168.48.0/24`, host adapter `192.168.48.1`, DHCP off and NAT off. Attach each VM to this network and a separate NAT network. Install OpenSSH Server on both. The commands below use the Linux account `rafay`.

| Hostname | Host-only IP | Host-only MAC | Observed NAT IP | Role |
|---|---|---|---|---|
| bsai25048-web | 192.168.48.10/24 | 00:0c:29:59:02:38 | 172.16.105.134/24 | VM1 web |
| bsai25048-api | 192.168.48.20/24 | 00:0c:29:28:3e:fe | 172.16.105.135/24 | VM2 API and database |

Both VMs route `192.168.48.0/24` directly over `enp26s0` with no gateway. The default route was via `172.16.105.2` on `enp2s0` (NAT, DHCP). MAC addresses, device names and DHCP leases can differ on a new VM. Check `ip link` and `ip route` before editing.

On each VM, use the console to create `/etc/netplan/60-lab-network.yaml`. This example is for VM1. **On VM2 use 192.168.48.20/24**. Leave the existing NAT configuration in place.

```yaml
network:
  version: 2
  ethernets:
    enp26s0:
      dhcp4: false
      addresses:
        - 192.168.48.10/24
```

```bash
sudo chmod 600 /etc/netplan/60-lab-network.yaml
sudo netplan try
hostname
ip addr
ip route
```

Confirm the change at the prompt. On VM1 only, add this line once to `/etc/hosts` using `sudo nano /etc/hosts`.

```text
192.168.48.20 api.lab.local
```

On VM1, verify the lookup and connectivity.

```bash
grep '^hosts:' /etc/nsswitch.conf
getent hosts api.lab.local
ping -c 4 api.lab.local
ip neigh
```

On VM2, run `ping -c 4 192.168.48.10` followed by `ip neigh`. Both directions should use the private interface.

## 2. Prepare PostgreSQL on VM2

```bash
sudo apt update
sudo apt install git postgresql-16 postgresql-client-16 python3-venv python3-pip
sudo -u postgres psql -c "ALTER SYSTEM SET listen_addresses = '127.0.0.1';"
sudo systemctl restart postgresql
sudo grep -vE '^[[:space:]]*(#|$)' /etc/postgresql/16/main/pg_hba.conf
sudo -u postgres psql
```

The lab's matching IPv4 rule was `host all all 127.0.0.1/32 scram-sha-256`. Check that the first matching rule requires SCRAM. The listener is limited to IPv4 loopback. In psql, create the application role and database once.

```sql
CREATE ROLE eventportal LOGIN;
\password eventportal
CREATE DATABASE event_registration OWNER eventportal;
\q
```

## 3. Install the API on VM2

Use the same application revision as the Mac. The following checkout reproduces the tested code. Copy the updated deployment templates from the Mac as described below because the tested commit predates them.

```bash
cd ~
git clone https://github.com/MuhammadTalhaAmin-2006/Event-Registration-Portal.git
cd Event-Registration-Portal
git checkout --detach d0c9eb3
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install gunicorn uvicorn-worker
touch .env
chmod 600 .env
nano .env
```

The app loads `backend/.env` with python-dotenv. Replace the placeholders privately. Percent-encode reserved characters in the database password. The explicit driver selects the installed psycopg2 package.

```dotenv
DATABASE_URL=postgresql+psycopg2://eventportal:ENCODED_PASSWORD@127.0.0.1:5432/event_registration
JWT_SECRET=GENERATED_SECRET
FERNET_KEY=GENERATED_KEY
SERVER_IP=192.168.48.20
COOKIE_SECURE=false
```

For a fresh installation, generate values locally using the active virtual environment. Keep these outputs out of screenshots and Git. Preserve existing keys when redeploying, especially the Fernet key needed to decrypt stored data. Plain HTTP and `COOKIE_SECURE=false` are specific to this private Phase 2 lab.

```bash
python -c 'import secrets; print(secrets.token_urlsafe(48))'
python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'
```

After saving the values, initialize the empty database from the models. This creates missing tables and does not migrate existing schemas.

```bash
python -c 'from app.database import Base, engine; import app.models; Base.metadata.create_all(bind=engine)'
psql -h 127.0.0.1 -U eventportal -d event_registration -c '\dt'
```

Expect `users`, `events` and `registrations` owned by `eventportal`.

**Mac, from the repository root** — copy the [systemd unit](../deploy/event-portal.service) and [Nginx site](../deploy/nginx.conf) to their respective hosts.

```bash
scp deploy/event-portal.service rafay@192.168.48.20:~/
scp deploy/nginx.conf rafay@192.168.48.10:~/lab
```

**VM2** — install the service. Its user, working directory and executable path must match the checkout. Gunicorn runs two Uvicorn workers on the private address.

```bash
sudo install -m 644 ~/event-portal.service /etc/systemd/system/event-portal.service
sudo systemctl daemon-reload
sudo systemctl enable --now event-portal
systemctl status event-portal --no-pager
curl http://192.168.48.20:8000/api/v1/health
```

For an updated unit, run `sudo systemctl restart event-portal` after reloading systemd. Inspect failures with `sudo journalctl -u event-portal -n 30 --no-pager`.

## 4. Publish the frontend on VM1

**Mac** — from the project root with Node 22.12+ installed, build the Vue frontend. Only the public build files go into the web root.

```bash
cd frontend
npm ci
npm run build
scp -r dist rafay@192.168.48.10:~/
```

**VM1** — verify that `api.lab.local` resolves before testing Nginx. On a fresh installation, disable only the stock default site link. Skip the link creation if the lab site is already enabled.

```bash
sudo apt update
sudo apt install nginx
sudo install -d -m 755 /var/www/app
sudo cp -R ~/dist/. /var/www/app/
sudo install -m 644 ~/lab /etc/nginx/sites-available/lab
sudo ln -s /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
if [ -L /etc/nginx/sites-enabled/default ]; then
    sudo unlink /etc/nginx/sites-enabled/default
fi
sudo nginx -t && sudo systemctl reload nginx
```

The Vue fallback serves `index.html` for deep links. The upstream URL has no trailing slash, so Nginx preserves the full `/api/v1/...` path.

## 5. Verify the running portal

On each VM run `hostname` and `sudo ss -tulnp`. Check for Nginx on VM1 port 80, Gunicorn on VM2 at `192.168.48.20:8000` and PostgreSQL at `127.0.0.1:5432` on VM2.

**Mac** — send both requests through VM1.

```bash
curl -sS http://192.168.48.10/api/v1/health
echo
curl -sS http://192.168.48.10/api/v1/whoami
echo
```

- Health should report `bsai25048-api`, `192.168.48.20` and `database_connected: true`. The endpoint runs `SELECT 1`.
- For this Mac, whoami reported `192.168.48.1` and `REMOTE`. Nginx connected from `192.168.48.10` and sent the Mac's address in both forwarded headers. The application reads the first X-Forwarded-For value. Treat this as diagnostic information only.
- The lab VM had an extra diagnostic print inside `whoami()` in `backend/app/routers/whoami.py`. To reproduce the log on a fresh lab checkout, temporarily add the following inside that function, restart the service and repeat the Mac's whoami request. Inspect `sudo journalctl -u event-portal -n 15 --no-pager` on VM2. Remove the diagnostic and restart after capture.

```python
    print(
        f"Proxy IP: {request.client.host} | "
        f"X-Real-IP: {request.headers.get('x-real-ip')} | "
        f"X-Forwarded-For: {request.headers.get('x-forwarded-for')}",
        flush=True
    )
```

Open [the portal](http://192.168.48.10/events) on the Mac. Test signup, login, password change and logout. Use a dedicated admin account to create and edit a test event. A regular user should be able to register and cancel, and should be denied access to `/admin`. Test deletion with an unregistered event.

For a reboot check, save work and reboot VM2. After reconnecting, run `uptime` and `systemctl is-active event-portal postgresql@16-main`. Expect two active services. Repeat the health check from the Mac. See [test results](PHASE2_TESTING.md) for the recorded observations.
