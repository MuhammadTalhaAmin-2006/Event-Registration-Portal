# Phase 2 learning guide — Rafay

This guide records what changed, why it changed, and how to understand it. Deployment is prepared, but no VM has been supplied or configured yet. No Docker is involved.

## 1. Starting from Talha's work

The frontend foundation is in `phase2-talha`, commit `de292d9`, not in `muhammad-talha-amin`. We fetched the remote branches, inspected the files, and created `phase2-rafay` from the actual frontend branch. We did not create a second Vue project. A branch is your separate line of changes within the same repository; it keeps your work reviewable before the team merges it.

Talha supplied Vue 3, Vite, Vue Router, login/signup screens, a basic dashboard, and the `authAPI` helper. His existing backend already supplies event and registration endpoints. His dashboard's registration list is still a placeholder: that remains his assigned interface, not a duplicate implementation here.

## 2. Read the folders like a map

- `src/main.js` creates Vue and installs the router.
- `src/App.vue` renders the page selected by the router.
- `src/router/index.js` connects browser URLs to Vue page components.
- `src/views/` contains pages, including your event and admin pages.
- `src/components/PortalNav.vue` is navigation reused by several pages.
- `src/services/api.js` makes HTTP requests and carries the login cookie.
- `src/services/events.js` gives those requests readable event-operation names.
- `src/style.css` supplies the common blue-and-white styling and responsive rules.

The flow is: click a button → Vue function → fetch request → FastAPI → SQLAlchemy → PostgreSQL → JSON response → Vue updates the screen.

## 3. Vue concepts used in your pages

`ref()` stores a value Vue watches. Changing `loading.value` in JavaScript updates any template reading `loading`. `reactive()` is used for the admin form object. `v-model` connects an input to that object, much like assigning the user's input to a variable in Python.

`v-if` chooses which state to display. The event list has loading, error, empty, and populated states. `v-for` repeats a card for each event, similar to a Python loop. The `:key` identifies the event when Vue updates the list. `@click` and `@submit.prevent` attach functions to user actions; the latter prevents the browser from reloading the page on form submission.

`onMounted()` loads data when a page appears. The details page watches the route's event ID because Vue can reuse the same component for another event. A request counter prevents a slower previous request replacing the latest event.

## 4. Event browsing and registration

`EventsView.vue` calls `GET /api/v1/events/` and reads the existing response's `events` array. Each card links to `/events/ID`. `EventDetailsView.vue` calls `GET /api/v1/events/ID` and reads `event`. No backend response contract was changed.

The registration button calls the existing `POST /api/v1/registrations/` endpoint with `{event_id: ID}`. The server uses the cookie to identify the user. A success message disables the button for that page visit. Duplicate-registration errors remain visible; a 401 response offers a login link. Backend uniqueness and authentication remain the real enforcement, even if a user bypasses the UI.

## 5. Admin management

`AdminView.vue` uses the same form to create and edit events. A null `editing` value means create; an event ID means update. Create sends POST; edit sends PUT with all the event fields required by Talha's API. The browser's local date/time input is converted to an ISO UTC timestamp before sending; existing timestamps are converted back to local time when editing.

Delete requires an explicit confirmation in the page. It calls DELETE and refreshes the list only after success. Existing registrations can prevent database deletion; Talha's backend currently returns 500 in that case. The UI reports this without deleting registrations or changing his backend policy. It needs coordination with Talha if deletion of registered events should be supported differently.

Only admins can enter `/admin`. The router checks `/auth/me` and the returned role. This improves navigation; it is not the security boundary. The existing backend independently rejects unauthenticated or non-admin event mutations.

## 6. Approved shared integration fixes

Rafay approved these small fixes for Talha to review:

1. `/auth/me` returns a user object directly, so login now reads `response.username`, not `response.user.username`.
2. The `requiresAuth` route metadata previously had no guard using it. A guard now checks the server session before opening dashboard/admin pages. 401 goes to login; service failure goes to an explanation page; a non-admin goes to an access-denied page.
3. The dashboard's unwired Logout button is replaced by shared navigation. Logout calls Talha's existing endpoint, clears the browser cookie through the server response, and returns to login. The dashboard's own content is preserved.
4. The API URL now uses `/api/v1` rather than hard-coding the Mac's loopback IP. Vite's development proxy forwards `/api` to FastAPI. On a VM, Nginx handles the same path. This keeps cookies on the same browser origin and prevents a remote visitor's browser trying to contact its own computer.
5. API errors carry their HTTP status so the UI can distinguish a missing session from a server failure. Validation arrays become readable text.

No auth tokens are stored in localStorage. The existing HttpOnly cookie continues to be sent with `credentials: 'include'`.

## 7. Responsive UI

CSS Grid lays out event cards and the two-column admin screen. Below 720px the admin layout becomes one column. Inputs use available width, navigation wraps, and long event text can wrap. Labels, keyboard focus outlines, status messages, and alert messages support accessible interaction.

## 8. Build and local development

From `backend`, start the existing API with `.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. From `frontend`, run `npm ci`, then `npm run dev`. Use the frontend URL, normally `http://127.0.0.1:5173`.

`npm run build` compiles Vue into static HTML, JavaScript and CSS under `frontend/dist`. This is the folder Nginx serves. A build checks compilation but cannot prove login or permissions work; those need browser/API tests.

On this Mac the app-provided `node` could not load Vite's native build module due to code-signing restrictions. The bundled standalone Node executable worked. This was an execution-environment issue, not a reason to replace Talha's dependencies. The package-lock file remains the installation source of truth.

## 9. What a VM and reverse proxy are

A VM is a virtual computer. Its OS is the installed operating system; its IP/hostname is its network address; SSH is how we log in to configure it. The supplied deployment guide assumes Ubuntu 24.04 and must be checked against the real course VM before use.

Nginx accepts browser requests on port 80. It sends `/api/` requests to FastAPI on 127.0.0.1:8000 and serves the built frontend for other routes. `try_files` falls back to index.html so refreshing `/events/12` still loads Vue. PostgreSQL remains on 127.0.0.1:5432. systemd starts the backend at boot and restarts it after a failure. Environment variables provide secrets without committing them.

Read `PHASE2_DEPLOYMENT.md` for the ordered setup and verification steps. Actual VM deployment and reboot tests remain pending until the VM is available.

## 10. Review with Talha before merging

Review the shared API URL/proxy, router guard, login response correction, navigation, and dashboard integration. Ask Talha to review the backend's registered-event deletion behavior and finish his registration-list interface. Work is pushed only to `phase2-rafay`; main is not changed.

## 11. How the tests prove the changes

`frontend/tests/phase2.mjs` drives a real Chrome browser using Playwright. Start the backend on port 8000 and Vite on port 5173, then run `npm run test:e2e` from `frontend`. Install Chrome, or install Playwright Chromium and run with `PLAYWRIGHT_CHANNEL=chromium`. The script expects the existing local Python virtual environment and a configured local database; it refuses a database URL pointing away from localhost.

It creates unique temporary accounts, promotes only the temporary admin account in PostgreSQL, and exercises the actual UI/API. It checks signup/login, session redirects, role denial, create/edit/delete, registration, duplicate errors and mobile overflow. Empty-list and service-error cases use clearly identified simulated HTTP responses; other flows use the live backend. A `finally` cleanup removes the temporary users, registrations and events. Avoid interrupting the script before cleanup; if interrupted, inspect only its uniquely named `phase2-...@example.invalid` test accounts before removing leftovers.

Twenty browser checks passed on 10 December 2026. The production Vite build passed. Screenshots and the result log are in `docs/evidence/phase2/`. Screenshots show temporary test data, not permanent events in your portal. Browser tests do not prove that Nginx/systemd works on an unavailable VM.

## 12. Why we did not change the backend

Your assigned endpoints already exist. Frontend integration uses those endpoint paths and response shapes directly. The registered-event delete failure is an existing foreign-key/backend behavior, not permission to silently discard registrations. Talha should decide and implement a clear deletion policy. Likewise, his user dashboard registration-list interface is still his responsibility. Our new details-page registration button uses the API and does not replace that interface.
