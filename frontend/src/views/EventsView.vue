
<script setup>
import { onMounted, ref } from 'vue'
import PortalNav from '../components/PortalNav.vue'
import { eventsAPI } from '../services/events'

const events = ref([])
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''

  try {
    const response = await eventsAPI.list()
    events.value = response.events || []
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function formatDate(value) {
  if (!value) return 'Date to be announced'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) return 'Date to be announced'

  return new Intl.DateTimeFormat('en', {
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

onMounted(load)
</script>

<template>
  <PortalNav />

  <main class="events-page">
    <section class="events-hero">
      <div class="hero-copy">
        <span class="section-label">
          DISCOVER · CONNECT · EXPERIENCE
        </span>

        <h1>
          Find your next<br />
          <span>great experience.</span>
        </h1>

        <p>
          Explore events, discover new opportunities,
          and reserve your place in something meaningful.
        </p>

        <div class="hero-meta">
          <span class="meta-dot"></span>
          Your next experience starts here
        </div>
      </div>

      <div class="hero-art" aria-hidden="true">
        <div class="art-circle circle-one"></div>
        <div class="art-circle circle-two"></div>
        <div class="art-card">
          <span class="art-small">YOUR NEXT</span>
          <span class="art-large">BIG<br />MOMENT.</span>
          <span class="art-bottom">IS WAITING →</span>
        </div>
        <span class="art-star star-one">✳</span>
        <span class="art-star star-two">✳</span>
      </div>
    </section>

    <section class="events-section">
      <div class="section-heading">
        <div>
          <span class="section-label">THE EVENT COLLECTION</span>
          <h2>Explore events<span class="heading-period">.</span></h2>
          <p>Find an event that inspires you.</p>
        </div>

        <div v-if="!loading && !error" class="event-count">
          <strong>{{ events.length }}</strong>
          <span>{{ events.length === 1 ? 'EVENT' : 'EVENTS' }} AVAILABLE</span>
        </div>
      </div>

      <div v-if="loading" class="state-panel" role="status">
        <div class="loader"></div>
        <p>Finding experiences for you...</p>
      </div>

      <div v-else-if="error" class="state-panel error-panel">
        <span class="state-icon">!</span>
        <h3>Something went wrong</h3>
        <p class="error" role="alert">{{ error }}</p>
        <button class="retry-button" @click="load">
          Try again →
        </button>
      </div>

      <div v-else-if="!events.length" class="state-panel empty-panel">
        <span class="state-icon">✳</span>
        <h3>Something exciting is coming.</h3>
        <p>No events have been announced yet. Check back soon.</p>
      </div>

      <div v-else class="event-grid">
        <article
          v-for="(event, index) in events"
          :key="event.id"
          class="event-card"
        >
          <div class="card-top">
            <span class="card-number">
              EVENT {{ String(index + 1).padStart(2, '0') }}
            </span>
            <span class="card-symbol">✳</span>
          </div>

          <div class="card-date">
            <span class="date-icon">◷</span>
            <span>{{ formatDate(event.starts_at) }}</span>
            <span v-if="formatTime(event.starts_at)" class="date-time">
              · {{ formatTime(event.starts_at) }}
            </span>
          </div>

          <h3>{{ event.title }}</h3>

          <p class="card-description">
            {{ event.description || 'Discover more about this event and what it has to offer.' }}
          </p>

          <div class="card-location">
            <span>⌖</span>
            {{ event.location || 'Location to be announced' }}
          </div>

          <div class="card-footer">
            <span class="footer-label">YOUR NEXT EXPERIENCE</span>

            <router-link
              class="details-link"
              :to="`/events/${event.id}`"
            >
              View details <span>↗</span>
            </router-link>
          </div>
        </article>
      </div>
    </section>

    <footer class="events-footer">
      <span>EVENT PORTAL</span>
      <span>Discover something worth experiencing.</span>
    </footer>
  </main>
</template>

<style scoped>
.events-page {
  min-height: calc(100vh - 80px);
  padding: 0 6%;
  background: var(--color-background);
  color: var(--color-ink);
}

.events-hero {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 390px;
  padding: 65px 0;
  overflow: hidden;
  border-bottom: 1px solid var(--color-border);
}

.hero-copy {
  position: relative;
  z-index: 2;
  max-width: 610px;
}

.section-label {
  color: var(--color-accent);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 2px;
}

.hero-copy h1 {
  margin: 22px 0;
  font-family: var(--font-display);
  font-size: clamp(43px, 6vw, 76px);
  font-weight: 500;
  line-height: 1.06;
  letter-spacing: -3px;
}

.hero-copy h1 span {
  color: var(--color-accent);
  font-style: italic;
}

.hero-copy > p {
  max-width: 430px;
  color: var(--color-muted);
  font-size: 17px;
  line-height: 1.8;
}

.hero-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 27px;
  color: var(--color-forest);
  font-size: 13px;
  font-weight: 700;
}

.meta-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-accent);
}

.hero-art {
  position: relative;
  display: grid;
  width: 310px;
  height: 280px;
  flex-shrink: 0;
  place-items: center;
  margin-right: 35px;
}

.art-circle {
  position: absolute;
  border: 1px solid var(--color-accent);
  border-radius: 50%;
}

.circle-one {
  width: 270px;
  height: 270px;
  opacity: 0.3;
}

.circle-two {
  width: 220px;
  height: 220px;
  opacity: 0.45;
}

.art-card {
  position: relative;
  display: flex;
  width: 180px;
  height: 220px;
  flex-direction: column;
  justify-content: space-between;
  padding: 23px;
  transform: rotate(-7deg);
  border-radius: 5px;
  background: var(--color-forest);
  color: var(--color-surface);
  box-shadow: 12px 18px 35px rgba(0, 0, 0, 0.16);
}

.art-small,
.art-bottom {
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 2px;
}

.art-large {
  font-family: var(--font-display);
  font-size: 32px;
  line-height: 1.05;
}

.art-star {
  position: absolute;
  color: var(--color-accent);
  font-size: 36px;
}

.star-one {
  top: 12px;
  right: 0;
}

.star-two {
  bottom: 15px;
  left: 0;
  font-size: 23px;
}

.events-section {
  padding: 65px 0 90px;
}

.section-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 34px;
}

.section-heading h2 {
  margin: 12px 0 5px;
  font-family: var(--font-display);
  font-size: clamp(32px, 4vw, 43px);
  font-weight: 500;
  letter-spacing: -1.5px;
}

.heading-period {
  color: var(--color-accent);
}

.section-heading p {
  margin: 0;
  color: var(--color-muted);
  font-size: 14px;
}

.event-count {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 17px;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  color: var(--color-muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1px;
}

.event-count strong {
  color: var(--color-forest);
  font-family: var(--font-display);
  font-size: 25px;
  font-weight: 500;
}

.event-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px;
}

.event-card {
  position: relative;
  display: flex;
  min-height: 340px;
  flex-direction: column;
  padding: 27px;
  overflow: hidden;
  border: 1px solid var(--color-border);
  border-radius: 13px;
  background: var(--color-surface);
  box-shadow: 0 8px 25px rgba(31, 44, 35, 0.035);
  transition: transform 220ms ease, box-shadow 220ms ease;
}

.event-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 18px 35px rgba(31, 44, 35, 0.09);
}

.card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 28px;
}

.card-number {
  color: var(--color-muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.6px;
}

.card-symbol {
  display: grid;
  width: 36px;
  height: 36px;
  place-items: center;
  border-radius: 50%;
  background: var(--color-background);
  color: var(--color-accent);
  font-size: 19px;
}

.card-date {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  color: var(--color-accent);
  font-size: 12px;
  font-weight: 800;
}

.date-icon {
  font-size: 17px;
}

.date-time {
  color: var(--color-muted);
  font-weight: 600;
}

.event-card h3 {
  margin: 16px 0 12px;
  font-family: var(--font-display);
  font-size: clamp(23px, 3vw, 30px);
  font-weight: 500;
  line-height: 1.2;
  letter-spacing: -0.7px;
}

.card-description {
  margin: 0 0 18px;
  color: var(--color-muted);
  font-size: 14px;
  line-height: 1.7;
}

.card-location {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: auto;
  padding-top: 14px;
  color: var(--color-forest);
  font-size: 13px;
  font-weight: 700;
}

.card-location span {
  color: var(--color-accent);
  font-size: 18px;
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 23px;
  padding-top: 18px;
  border-top: 1px solid var(--color-border);
}

.footer-label {
  color: var(--color-muted);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 1px;
}

.details-link {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 11px 17px;
  border-radius: 7px;
  background: var(--color-forest);
  color: var(--color-surface);
  font-size: 12px;
  font-weight: 800;
  text-decoration: none;
  transition: background 180ms ease, gap 180ms ease;
}

.details-link:hover {
  gap: 15px;
  background: var(--color-forest-deep);
}

.details-link span {
  font-size: 17px;
}

.state-panel {
  display: flex;
  min-height: 220px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 35px;
  border: 1px solid var(--color-border);
  border-radius: 12px;
  background: var(--color-surface);
  text-align: center;
}

.state-panel p {
  color: var(--color-muted);
}

.state-panel h3 {
  margin: 5px 0 0;
  font-family: var(--font-display);
  font-size: 26px;
  font-weight: 500;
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

.state-icon {
  display: grid;
  width: 45px;
  height: 45px;
  place-items: center;
  border-radius: 50%;
  background: var(--color-background);
  color: var(--color-accent);
  font-size: 24px;
}

.retry-button {
  padding: 12px 20px;
  border: 0;
  border-radius: 7px;
  background: var(--color-forest);
  color: var(--color-surface);
  font-weight: 700;
  cursor: pointer;
}

.events-footer {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  padding: 23px 0;
  border-top: 1px solid var(--color-border);
  color: var(--color-muted);
  font-size: 11px;
  letter-spacing: 1px;
}

.events-footer span:first-child {
  color: var(--color-forest);
  font-weight: 900;
}

@media (max-width: 760px) {
  .events-page {
    padding: 0 5%;
  }

  .events-hero {
    min-height: auto;
    padding: 55px 0;
  }

  .hero-art {
    display: none;
  }

  .hero-copy h1 {
    font-size: 48px;
  }

  .event-grid {
    grid-template-columns: 1fr;
  }

  .section-heading {
    align-items: flex-start;
  }

  .event-count {
    padding: 9px;
  }

  .footer-label {
    display: none;
  }
}

@media (prefers-reduced-motion: reduce) {
  .event-card,
  .details-link,
  .loader {
    animation: none;
    transition: none;
  }
}
</style>
