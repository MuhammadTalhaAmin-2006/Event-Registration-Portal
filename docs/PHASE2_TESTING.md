# Phase 2 test record

## Two-VM lab · 18 December 2026

The following results come from the manual walkthrough and terminal captures. The application checkout was `d0c9eb3` on `phase2-rafay`. The proxy log used an additional diagnostic on VM2 described in the [deployment guide](PHASE2_DEPLOYMENT.md).

| Check | Observed result |
|---|---|
| Private network | Both VMs received all four ping replies from the other VM. Neighbour entries matched the private MAC addresses. |
| Name resolution | VM1 used `files dns`. Both `getent` and ping resolved `api.lab.local` to `192.168.48.20`. |
| Listeners | Nginx listened on VM1 port 80, Gunicorn on `192.168.48.20:8000` and PostgreSQL on VM2 at `127.0.0.1:5432`. |
| Deployment | The Vite build completed, Nginx configuration validation passed and the portal loaded at `http://192.168.48.10`. |
| Accounts | Signup, login, profile display and logout worked. The tester confirmed a password change followed by login with the new password. |
| Route protection | A regular user opening `/admin` reached `/forbidden`. Opening `/dashboard` after logout led to login. |
| Event management | The admin created Computer Networks Workshop and Cyber Security Seminar. Editing the seminar changed its location to Auditorium. Deleting the unregistered seminar left the workshop visible. |
| Registration | The workshop appeared as confirmed. After cancellation, both the dashboard and the database showed zero registrations. |
| Health through VM1 | The API returned `bsai25048-api`, `192.168.48.20` and `database_connected: true`. |
| Client address | The Mac received `client_ip: 192.168.48.1` and `REMOTE` from whoami. VM2 logged peer `192.168.48.10` and both forwarded headers contained `192.168.48.1`. A packet capture showed VM1 connecting to VM2 port 8000. |
| VM2 reboot | The API and PostgreSQL cluster were active after boot. A health request through VM1 succeeded. |

### Observations and limits

- The boot journal recorded two Gunicorn worker timeouts. Both replacements completed startup. Later health and memory checks passed. The cause remains undetermined.
- The earlier local test recorded HTTP 500 when deleting an event with registrations. The VM deletion test covered only an unregistered event. The registered case remains unverified on this revision.
- Only VM2's reboot was checked. The browser tests below were run separately on the laptop.

## Local browser tests · 10 December 2026

The earlier frontend work was based on `phase2-talha` at `de292d9`. The production build and [20 Playwright checks](evidence/phase2/browser-results.txt) passed. These checks exercised signup, login, session handling, authorization, event management, registration, duplicate registration and responsive layouts. Empty-list and service-error scenarios used simulated responses.

The [local evidence folder](evidence/phase2/) contains desktop and mobile screenshots with temporary data. The test removed its temporary records. These files predate the VM walkthrough.

To repeat the local tests, follow [local development](PHASE2_LEARNING.md#8-build-and-local-development), start Chrome or install Playwright Chromium and run `npm run test:e2e` from `frontend`. Use a dedicated local test database. The run creates and removes test records and replaces the local screenshots and results.
