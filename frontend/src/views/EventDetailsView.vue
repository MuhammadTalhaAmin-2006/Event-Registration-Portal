
<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import PortalNav from '../components/PortalNav.vue'
import { eventsAPI } from '../services/events'

const route = useRoute()

const event = ref(null)
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const result = ref('')
const registrationError = ref('')
const needsLogin = ref(false)

let loadNumber = 0

async function load() {
  const current = ++loadNumber
  loading.value = true
  error.value = ''
  result.value = ''
  registrationError.value = ''
  needsLogin.value = false

  try {
    const data = await eventsAPI.get(route.params.id)
    if (current === loadNumber) event.value = data.event
  } catch (e) {
    if (current === loadNumber) error.value = e.message
  } finally {
    if (current === loadNumber) loading.value = false
  }
}

async function register() {
  if (!event.value || busy.value || result.value) return

  busy.value = true
  registrationError.value = ''

  try {
    result.value = (await eventsAPI.register(event.value.id)).message
  } catch (e) {
    registrationError.value = e.message
    needsLogin.value = e.status === 401
  } finally {
    busy.value = false
  }
}

function formatDate(value) {
  if (!value) return 'Date to be announced'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) return 'Date to be announced'

  return new Intl.DateTimeFormat('en', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  }).format(date)
}

function formatTime(value) {
  if (!value) return ''

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) return ''

  return new Intl.DateTimeFormat('en', {
    hour: 'numeric',
    minute: '2-digit'
  }).format(date)
}

watch(() => route.params.id, load, { immediate: true })
</script>

<template>
  <PortalNav />

  <main class="detail-page">
    <div class="detail-top">
      <router-link to="/events" class="back-link">
        <span>←</span> Back to all events
      </router-link>
      <span class="top-label">EVENT PORTAL · DISCOVER MORE</span>
    </div>

    <div v-if="loading" class="detail-state" role="status">
      <div class="loader"></div>
      <p>Preparing your event experience...</p>
    </div>

    <section v-else-if="error" class="detail-state error-state">
      <span class="state-symbol">!</span>
      <h2>Unable to load this event</h2>
      <p class="error" role="alert">{{ error }}</p>
      <button class="primary-button" @click="load">
        Try again →
      </button>
    </section>

    <template v-else-if="event">
      <section class="detail-hero">
        <div class="hero-content">
          <span class="section-label">YOUR NEXT EXPERIENCE</span>

          <h1>{{ event.title }}</h1>

          <p class="hero-description">
            {{ event.description || 'Discover more about this event and be part of the experience.' }}
          </p>

          <div class="hero-actions">
            <button
              class="primary-button"
              :disabled="busy || !!result"
              @click="register"
            >
              {{
                result
                  ? 'Registered'
                  : busy
                    ? 'Registering...'
                    : 'Register for event'
              }}
            </button>

            <span class="availability-note">
              Join the experience
            </span>
          </div>
        </div>

        <div class="hero-decoration" aria-hidden="true">
          <div class="decoration-ring ring-one"></div>
          <div class="decoration-ring ring-two"></div>
          <div class="decoration-card">
            <span>MAKE IT</span>
            <strong>COUNT.</strong>
            <span>YOUR MOMENT AWAITS ✳</span>
          </div>
          <span class="decoration-star">✳</span>
        </div>
      </section>

      <section class="detail-information">
        <div class="information-heading">
          <span class="section-label">EVENT INFORMATION</span>
          <h2>Everything you need to know<span>.</span></h2>
        </div>

        <div class="information-grid">
          <article class="information-card">
            <span class="information-icon">◷</span>
            <span class="information-label">DATE</span>
            <h3>{{ formatDate(event.starts_at) }}</h3>
            <p>{{ formatTime(event.starts_at) || 'Time to be announced' }}</p>
          </article>

          <article class="information-card">
            <span class="information-icon">⌖</span>
            <span class="information-label">LOCATION</span>
            <h3>{{ event.location || 'To be announced' }}</h3>
            <p>Event venue</p>
          </article>

          <article class="information-card">
            <span class="information-icon">✳</span>
            <span class="information-label">EXPERIENCE</span>
            <h3>Discover something new</h3>
            <p>Be part of the event</p>
          </article>
        </div>
      </section>

      <section
        v-if="result || registrationError"
        class="registration-message"
        :class="{ 'message-success': result, 'message-error': registrationError }"
      >
        <div class="message-icon">{{ result ? '✓' : '!' }}</div>

        <div class="message-content">
          <h3>{{ result ? 'You are registered!' : 'Registration unsuccessful' }}</h3>
          <p v-if="result" role="status">{{ result }}</p>
          <p v-else role="alert">{{ registrationError }}</p>

          <router-link v-if="needsLogin" to="/login" class="login-link">
            Log in to register →
          </router-link>
        </div>
      </section>

      <section class="bottom-banner">
        <div>
          <span class="section-label">DON'T MISS OUT</span>
          <h2>Make this one memorable.</h2>
          <p>Your next experience is just one registration away.</p>
        </div>

        <button
          class="primary-button"
          :disabled="busy || !!result"
          @click="register"
        >
          {{ result ? 'Already registered ✓' : 'Register now →' }}
        </button>
      </section>
    </template>

    <footer class="detail-footer">
      <span>EVENT PORTAL</span>
      <router-link to="/events">Explore more events ↗</router-link>
    </footer>
  </main>
</template>

<style scoped>
.detail-page {
  min-height: calc(100vh - 80px);
  padding: 0 6%;
  background: var(--color-background);
  color: var(--color-ink);
}

.detail-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  padding: 24px 0;
  border-bottom: 1px solid var(--color-border);
}

.back-link {
  color: var(--color-forest);
  font-size: 13px;
  font-weight: 800;
  text-decoration: none;
}

.back-link span {
  margin-right: 7px;
  color: var(--color-accent);
  font-size: 18px;
}

.top-label,
.section-label {
  color: var(--color-accent);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.8px;
}

.detail-hero {
  position: relative;
  display: flex;
  min-height: 390px;
  align-items: center;
  justify-content: space-between;
  padding: 65px 0;
  overflow: hidden;
  border-bottom: 1px solid var(--color-border);
}

.hero-content {
  position: relative;
  z-index: 2;
  max-width: 660px;
}

.hero-content h1 {
  margin: 20px 0;
  font-family: var(--font-display);
  font-size: clamp(40px, 6vw, 68px);
  font-weight: 500;
  line-height: 1.08;
  letter-spacing: -2.5px;
}

.hero-description {
  max-width: 520px;
  color: var(--color-muted);
  font-size: 16px;
  line-height: 1.8;
}

.hero-actions {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 18px;
  margin-top: 30px;
}

.primary-button {
  padding: 15px 23px;
  border: 0;
  border-radius: 8px;
  background: var(--color-forest);
  color: var(--color-surface);
  font-size: 13px;
  font-weight: 800;
  cursor: pointer;
  transition: background 180ms ease, transform 180ms ease;
}

.primary-button:hover:not(:disabled) {
  transform: translateY(-2px);
  background: var(--color-forest-deep);
}

.primary-button:disabled {
  cursor: not-allowed;
  opacity: 0.65;
}

.availability-note {
  color: var(--color-muted);
  font-size: 12px;
}

.hero-decoration {
  position: relative;
  display: grid;
  width: 280px;
  height: 270px;
  flex-shrink: 0;
  place-items: center;
  margin-right: 30px;
}

.decoration-ring {
  position: absolute;
  border: 1px solid var(--color-accent);
  border-radius: 50%;
}

.ring-one {
  width: 260px;
  height: 260px;
  opacity: 0.3;
}

.ring-two {
  width: 210px;
  height: 210px;
  opacity: 0.5;
}

.decoration-card {
  position: relative;
  display: flex;
  width: 170px;
  height: 205px;
  flex-direction: column;
  justify-content: space-between;
  padding: 23px;
  transform: rotate(6deg);
  border-radius: 5px;
  background: var(--color-forest);
  color: var(--color-surface);
  box-shadow: 12px 18px 35px rgba(0, 0, 0, 0.15);
}

.decoration-card span {
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 2px;
}

.decoration-card strong {
  font-family: var(--font-display);
  font-size: 36px;
  font-weight: 500;
}

.decoration-star {
  position: absolute;
  top: 5px;
  right: 0;
  color: var(--color-accent);
  font-size: 38px;
}

.detail-information {
  padding: 60px 0;
}

.information-heading h2 {
  margin: 12px 0 30px;
  font-family: var(--font-display);
  font-size: clamp(28px, 4vw, 40px);
  font-weight: 500;
  letter-spacing: -1px;
}

.information-heading h2 span {
  color: var(--color-accent);
}

.information-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.information-card {
  min-height: 185px;
  padding: 24px;
  border: 1px solid var(--color-border);
  border-radius: 11px;
  background: var(--color-surface);
}

.information-icon {
  display: grid;
  width: 39px;
  height: 39px;
  place-items: center;
  margin-bottom: 20px;
  border-radius: 50%;
  background: var(--color-background);
  color: var(--color-accent);
  font-size: 21px;
}

.information-label {
  color: var(--color-muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.5px;
}

.information-card h3 {
  margin: 10px 0 7px;
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 500;
}

.information-card p {
  margin: 0;
  color: var(--color-muted);
  font-size: 12px;
}

.registration-message {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  margin: 0 0 35px;
  padding: 22px;
  border: 1px solid var(--color-border);
  border-radius: 10px;
  background: var(--color-surface);
}

.message-icon {
  display: grid;
  width: 37px;
  height: 37px;
  flex-shrink: 0;
  place-items: center;
  border-radius: 50%;
  background: var(--color-background);
  color: var(--color-forest);
  font-weight: 900;
}

.message-error .message-icon {
  color: var(--color-accent);
}

.message-content h3 {
  margin: 0 0 7px;
  font-family: var(--font-display);
  font-size: 21px;
  font-weight: 500;
}

.message-content p {
  margin: 0;
  color: var(--color-muted);
  font-size: 13px;
  line-height: 1.6;
}

.login-link {
  display: inline-block;
  margin-top: 12px;
  color: var(--color-forest);
  font-size: 13px;
  font-weight: 800;
}

.bottom-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 25px;
  margin: 10px 0 50px;
  padding: 32px;
  border-radius: 12px;
  background: var(--color-forest);
  color: var(--color-surface);
}

.bottom-banner .section-label {
  color: #e5b58f;
}

.bottom-banner h2 {
  color: #fffefa;
  margin: 10px 0;
  font-family: var(--font-display);
  font-size: clamp(25px, 3vw, 35px);
  font-weight: 500;
}

.bottom-banner p {
  margin: 0;
  color: rgba(255, 255, 255, 0.75);
  font-size: 13px;
}

.bottom-banner .primary-button {
  flex-shrink: 0;
  background: var(--color-surface);
  color: var(--color-forest);
}

.bottom-banner .primary-button:hover:not(:disabled) {
  background: var(--color-background);
}

.detail-state {
  display: flex;
  min-height: 300px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 13px;
  text-align: center;
}

.detail-state h2 {
  font-family: var(--font-display);
  font-weight: 500;
}

.detail-state p {
  color: var(--color-muted);
}

.state-symbol {
  display: grid;
  width: 45px;
  height: 45px;
  place-items: center;
  border-radius: 50%;
  background: var(--color-surface);
  color: var(--color-accent);
  font-size: 24px;
}

.loader {
  width: 30px;
  height: 30px;
  border: 3px solid var(--color-border);
  border-top-color: var(--color-accent);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.detail-footer {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  padding: 23px 0;
  border-top: 1px solid var(--color-border);
  color: var(--color-muted);
  font-size: 11px;
  letter-spacing: 1px;
}

.detail-footer span {
  color: var(--color-forest);
  font-weight: 900;
}

.detail-footer a {
  color: var(--color-forest);
  font-weight: 700;
  text-decoration: none;
}

@media (max-width: 760px) {
  .detail-page {
    padding: 0 5%;
  }

  .top-label {
    display: none;
  }

  .detail-hero {
    min-height: auto;
    padding: 50px 0;
  }

  .hero-decoration {
    display: none;
  }

  .information-grid {
    grid-template-columns: 1fr;
  }

  .bottom-banner {
    align-items: flex-start;
    flex-direction: column;
  }
}

@media (prefers-reduced-motion: reduce) {
  .primary-button,
  .loader {
    animation: none;
    transition: none;
  }
}
</style>
