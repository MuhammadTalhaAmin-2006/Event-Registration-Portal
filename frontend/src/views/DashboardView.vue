<script setup>
import { ref, onMounted } from 'vue'
import PortalNav from '../components/PortalNav.vue'
import { request, authAPI } from '../services/api'

const registrations = ref([])
const currentUser = ref(null)
const profileLoading = ref(true)
const profileError = ref('')
const loading = ref(true)
const error = ref('')
const cancellingId = ref(null)

const currentPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const changingPassword = ref(false)
const passwordError = ref('')
const passwordSuccess = ref('')
const showPasswordForm = ref(false)

async function fetchProfile() {
  profileLoading.value = true
  profileError.value = ''

  try {
    currentUser.value = await authAPI.getMe()
  } catch (err) {
    profileError.value = err.message || 'Unable to load your profile.'
  } finally {
    profileLoading.value = false
  }
}

async function fetchRegistrations() {
  loading.value = true
  error.value = ''

  try {
    const response = await request('/registrations/')
    registrations.value = response.registrations || []
  } catch (err) {
    error.value = err.message || 'Unable to load your events.'
  } finally {
    loading.value = false
  }
}

async function cancelRegistration(id) {
  if (!confirm('Are you sure you want to cancel this registration?')) return

  cancellingId.value = id
  error.value = ''

  try {
    await request(`/registrations/${id}`, { method: 'DELETE' })
    registrations.value = registrations.value.filter(item => item.id !== id)
  } catch (err) {
    error.value = err.message || 'Unable to cancel registration.'
  } finally {
    cancellingId.value = null
  }
}

async function changePassword() {
  passwordError.value = ''
  passwordSuccess.value = ''

  if (newPassword.value !== confirmPassword.value) {
    passwordError.value = 'The new passwords do not match.'
    return
  }

  if (newPassword.value.length < 8) {
    passwordError.value = 'Your new password must be at least 8 characters long.'
    return
  }

  changingPassword.value = true

  try {
    const response = await authAPI.changePassword(
      currentPassword.value,
      newPassword.value
    )
    passwordSuccess.value = response.message || 'Your password has been changed.'
    currentPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''
  } catch (err) {
    passwordError.value = err.message || 'Unable to change your password.'
  } finally {
    changingPassword.value = false
  }
}

function formatDate(value) {
  if (!value) return 'Date unavailable'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return 'Date unavailable'
  return new Intl.DateTimeFormat(undefined, {
    weekday: 'short', day: 'numeric', month: 'long', year: 'numeric'
  }).format(date)
}

function formatTime(value) {
  if (!value) return 'Time unavailable'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return 'Time unavailable'
  return new Intl.DateTimeFormat(undefined, {
    hour: 'numeric', minute: '2-digit'
  }).format(date)
}

onMounted(() => {
  fetchRegistrations()
  fetchProfile()
})
</script>

<template>
  <PortalNav />

  <main class="dashboard dashboard-page">
    <section class="dashboard-hero">
      <div class="dashboard-hero-copy">
        <span class="section-label">YOUR EVENT SPACE</span>
        <h1>Your plans,<br /><em>all in one place.</em></h1>
        <p>Keep track of the experiences you have signed up for.</p>
        <router-link class="dashboard-browse" to="/events">Explore events <span>↗</span></router-link>
      </div>
      <div class="dashboard-hero-stamp" aria-hidden="true">
        <span>MADE</span><strong>TO<br />HAPPEN</strong><span>✳ EVENT PORTAL</span>
      </div>
    </section>

    <section class="profile-section">
      <div class="profile-heading">
        <span class="section-label">YOUR ACCOUNT</span>
        <h2>My <em>profile.</em></h2>
        <p>Your personal account information.</p>
      </div>

      <div v-if="profileLoading" class="profile-state" role="status">
        Loading your profile...
      </div>

      <div v-else-if="profileError" class="profile-state profile-error" role="alert">
        <span>{{ profileError }}</span>
        <button type="button" @click="fetchProfile">Try again →</button>
      </div>

      <div v-else-if="currentUser" class="profile-card">
        <div class="profile-avatar" aria-hidden="true">
          {{ currentUser.username?.charAt(0).toUpperCase() || 'U' }}
        </div>

        <div class="profile-details">
          <div class="profile-item">
            <span>USERNAME</span>
            <strong>{{ currentUser.username || 'Not available' }}</strong>
          </div>
          <div class="profile-item">
            <span>EMAIL ADDRESS</span>
            <strong>{{ currentUser.email || 'Not available' }}</strong>
          </div>
          <div class="profile-item">
            <span>ACCOUNT ID</span>
            <strong>#{{ currentUser.id }}</strong>
          </div>
          <div class="profile-item">
            <span>ACCOUNT ROLE</span>
            <strong class="profile-role">{{ currentUser.role || 'User' }}</strong>
          </div>
        </div>
      </div>
    </section>

    <section class="password-section">
      <div class="password-section-copy">
        <span class="section-label">ACCOUNT SECURITY</span>
        <h2>Account <em>security.</em></h2>
        <p>Manage your password and keep your account secure.</p>

        <button
          type="button"
          class="password-toggle"
          :aria-expanded="showPasswordForm"
          aria-controls="change-password-form"
          @click="showPasswordForm = !showPasswordForm"
        >
          {{ showPasswordForm ? 'Close password settings ↑' : 'Change password →' }}
        </button>
      </div>

      <form
        v-if="showPasswordForm"
        id="change-password-form"
        class="password-form"
        @submit.prevent="changePassword"
      >
        <label for="current-password">Current password</label>
        <input
          id="current-password"
          v-model="currentPassword"
          type="password"
          autocomplete="current-password"
          placeholder="Enter your current password"
          required
        />

        <label for="new-password">New password</label>
        <input
          id="new-password"
          v-model="newPassword"
          type="password"
          autocomplete="new-password"
          minlength="8"
          maxlength="72"
          placeholder="At least 8 characters"
          required
        />

        <label for="confirm-password">Confirm new password</label>
        <input
          id="confirm-password"
          v-model="confirmPassword"
          type="password"
          autocomplete="new-password"
          minlength="8"
          maxlength="72"
          placeholder="Enter the new password again"
          required
        />

        <p v-if="passwordError" class="password-feedback password-feedback-error" role="alert">
          {{ passwordError }}
        </p>
        <p v-if="passwordSuccess" class="password-feedback password-feedback-success" role="status">
          {{ passwordSuccess }}
        </p>

        <div class="password-form-actions">
          <button class="password-submit" type="submit" :disabled="changingPassword">
            {{ changingPassword ? 'Updating password…' : 'Update password →' }}
          </button>
          <button
            class="password-cancel"
            type="button"
            :disabled="changingPassword"
            @click="showPasswordForm = false"
          >
            Cancel
          </button>
        </div>
      </form>
    </section>

    <section class="dashboard-content">
      <div class="dashboard-section-heading">
        <div>
          <span class="section-label">YOUR CALENDAR</span>
          <h2>My registered events<span>.</span></h2>
          <p>Your confirmed places and upcoming plans.</p>
        </div>
        <div v-if="!loading && !error" class="dashboard-count">
          <strong>{{ registrations.length.toString().padStart(2, '0') }}</strong>
          <span>{{ registrations.length === 1 ? 'REGISTRATION' : 'REGISTRATIONS' }}</span>
        </div>
      </div>

      <div v-if="loading" class="dashboard-state" role="status">
        <span class="loader"></span><p>Loading your registered events...</p>
      </div>

      <div v-else-if="error" class="dashboard-state dashboard-error">
        <p class="error" role="alert">{{ error }}</p>
        <button class="primary-button" @click="fetchRegistrations">Try again →</button>
      </div>

      <div v-else-if="!registrations.length" class="dashboard-state empty-registrations">
        <span class="empty-star" aria-hidden="true">✳</span>
        <h3>Your next experience is waiting.</h3>
        <p>You haven't registered for any events yet. Explore the collection and reserve your place.</p>
        <router-link class="primary-button" to="/events">Discover events →</router-link>
      </div>

      <div v-else class="registration-list">
        <article v-for="(registration, index) in registrations" :key="registration.id" class="registration-card">
          <div class="registration-card-top">
            <span class="card-number">REGISTRATION {{ String(index + 1).padStart(2, '0') }}</span>
            <span class="registered-badge"><span></span> CONFIRMED</span>
          </div>
          <h3>{{ registration.event?.title || 'Event unavailable' }}</h3>
          <div class="registration-meta">
            <p><span class="meta-icon">◷</span><span><small>DATE & TIME</small>{{ formatDate(registration.event?.starts_at) }} · {{ formatTime(registration.event?.starts_at) }}</span></p>
            <p><span class="meta-icon">⌖</span><span><small>LOCATION</small>{{ registration.event?.location || 'Not available' }}</span></p>
            <p><span class="meta-icon">✓</span><span><small>REGISTERED ON</small>{{ formatDate(registration.registered_at) }}</span></p>
          </div>
          <div class="registration-card-footer">
            <router-link v-if="registration.event?.id" :to="`/events/${registration.event.id}`">View event details ↗</router-link>
            <button class="cancel-button" :disabled="cancellingId === registration.id" @click="cancelRegistration(registration.id)">
              {{ cancellingId === registration.id ? 'Cancelling…' : 'Cancel registration' }}
            </button>
          </div>
        </article>
      </div>
    </section>

    <footer class="events-footer"><span>EVENT PORTAL</span><span>Make room for something memorable.</span></footer>
  </main>
</template>

<style scoped>
.profile-section {
  max-width: 1180px;
  margin: 0 auto;
  padding: clamp(3rem, 6vw, 4.5rem) 2rem;
  border-bottom: 1px solid rgba(37, 59, 43, 0.16);
}

.profile-heading h2 {
  margin: 0.8rem 0;
  color: #203b2b;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: clamp(2rem, 4vw, 3.4rem);
  font-weight: 400;
  line-height: 1.08;
}

.profile-heading h2 em {
  color: #b7653f;
  font-weight: 400;
}

.profile-heading p {
  color: #687267;
  line-height: 1.7;
}

.profile-card {
  display: flex;
  align-items: center;
  gap: 2rem;
  margin-top: 2rem;
  padding: 2rem;
  border: 1px solid #deded2;
  border-radius: 12px;
  background: #fffefa;
}

.profile-avatar {
  display: grid;
  place-items: center;
  flex: 0 0 76px;
  width: 76px;
  height: 76px;
  border-radius: 50%;
  background: #294a35;
  color: #fffdf6;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 2rem;
}

.profile-details {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1.5rem 3rem;
  flex: 1;
  min-width: 0;
}

.profile-item {
  display: grid;
  gap: 0.5rem;
  min-width: 0;
}

.profile-item span {
  color: #85877b;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.1em;
}

.profile-item strong {
  color: #294a35;
  font-size: 1rem;
  overflow-wrap: anywhere;
}

.profile-role {
  text-transform: capitalize;
}

.profile-state {
  margin-top: 1.5rem;
  color: #687267;
}

.profile-error {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  color: #a33f32;
}

.profile-error button {
  padding: 0.5rem 0;
  border: 0;
  background: transparent;
  color: #294a35;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.password-section {
  display: grid;
  grid-template-columns: minmax(0, 0.85fr) minmax(320px, 1fr);
  gap: clamp(2rem, 6vw, 6rem);
  align-items: start;
  max-width: 1180px;
  margin: 0 auto;
  padding: clamp(3rem, 7vw, 6rem) 2rem;
  border-bottom: 1px solid rgba(37, 59, 43, 0.16);
}

.password-section-copy h2 {
  margin: 0.8rem 0;
  color: #203b2b;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: clamp(2rem, 4vw, 3.4rem);
  font-weight: 400;
  line-height: 1.08;
}

.password-section-copy h2 em {
  color: #b7653f;
  font-weight: 400;
}

.password-section-copy p {
  max-width: 390px;
  color: #687267;
  line-height: 1.7;
}

.password-form {
  display: grid;
  gap: 0.65rem;
}

.password-form label {
  margin-top: 0.5rem;
  color: #304536;
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.password-form input {
  width: 100%;
  box-sizing: border-box;
  min-height: 50px;
  padding: 0.85rem 1rem;
  border: 1px solid #d8d9ce;
  border-radius: 2px;
  background: #fffefa;
  color: #263b2d;
  font: inherit;
}

.password-form input:focus {
  outline: 2px solid #9aab91;
  outline-offset: 2px;
}

.password-submit {
  justify-self: start;
  margin-top: 0.75rem;
  padding: 0.95rem 1.35rem;
  border: 0;
  border-radius: 2px;
  background: #294a35;
  color: #fffdf6;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.password-submit:hover:not(:disabled) {
  background: #1d3828;
}

.password-submit:disabled {
  cursor: wait;
  opacity: 0.65;
}

.password-feedback {
  margin: 0.45rem 0 0;
  font-size: 0.92rem;
  line-height: 1.5;
}

.password-feedback-error {
  color: #a33f32;
}

.password-feedback-success {
  color: #2e6842;
}

.password-toggle {
  display: inline-block;
  margin-top: 0.8rem;
  padding: 0.75rem 0;
  border: 0;
  background: transparent;
  color: #294a35;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.password-toggle:hover {
  color: #b7653f;
}

.password-form-actions {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  flex-wrap: wrap;
}

.password-cancel {
  margin-top: 0.75rem;
  padding: 0.85rem 0;
  border: 0;
  background: transparent;
  color: #687267;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

.password-cancel:hover:not(:disabled) {
  color: #b7653f;
}

.password-cancel:disabled {
  cursor: wait;
  opacity: 0.6;
}

@media (max-width: 720px) {
  .profile-section {
    padding-right: 1.25rem;
    padding-left: 1.25rem;
  }

  .profile-card {
    align-items: flex-start;
    flex-direction: column;
    padding: 1.5rem;
  }

  .profile-details {
    grid-template-columns: 1fr;
    width: 100%;
  }

  .password-section {
    grid-template-columns: 1fr;
    padding-right: 1.25rem;
    padding-left: 1.25rem;
  }
}
</style>
