# Phase 2 testing evidence

Date: 10 December 2026. Branch: phase2-rafay, based on phase2-talha at de292d9.

## Completed locally

- Vite production compilation: passed.
- Twenty Playwright browser assertions: passed; see `evidence/phase2/browser-results.txt`.
- Desktop and 390px mobile layout screenshots captured and inspected.
- Browser JavaScript error collection: no uncaught errors during the tested flow.
- Temporary test accounts, events and registrations removed after the run.
- Backend source unchanged from Talha's foundation.

The live checks cover existing signup/login, the /auth/me contract correction, logout, anonymous/protected/admin navigation, backend denial of non-admin mutations, event creation/editing/deletion, event listing/details, successful registration, duplicate registration, missing events and retry. Empty-list and unavailable-service states were tested with simulated responses and are labelled in the log.

## Screenshots

- `evidence/phase2/events-desktop.png`: event browsing on desktop.
- `evidence/phase2/events-mobile.png`: event browsing at 390px width.
- `evidence/phase2/admin-desktop.png`: admin form and edited event.
- `evidence/phase2/admin-mobile.png`: stacked admin layout on mobile.
- `evidence/phase2/registration-mobile.png`: successful registration.

Screenshots show temporary demonstration records created by the test, not production data. They contain no credentials or tokens.

## Known limitations and pending checks

- Actual VM deployment, nginx configuration validation, systemd startup/reboot checks, and remote frontend/backend communication: pending VM availability.
- Deleting an event with registrations: backend returns 500 due to its existing foreign key handling; UI reports the failure. Deleting an event without registrations passed. No backend deletion policy was changed.
- Talha's user-dashboard registration list is still a placeholder. His authentication and dashboard foundation were preserved, with the approved shared fixes documented in PHASE2_LEARNING.md.
- Manual testing on additional browsers/devices is not yet performed.

## Run again

Start the API and frontend as described in PHASE2_LEARNING.md, then run `npm run test:e2e` inside frontend. A local database and Chrome are required by default. The test uses temporary accounts with unique emails and removes them in cleanup. Screenshots and logs are replaced on each run. Do not use this test against a shared production environment.
