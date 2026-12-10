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
  try { events.value = (await eventsAPI.list()).events }
  catch (e) { error.value = e.message }
  finally { loading.value = false }
}
onMounted(load)
</script>

<template>
  <PortalNav />
  <main class="portal-page">
    <h1>Explore events</h1>
    <p class="intro">Find your next event and reserve your place.</p>
    <p v-if="loading" role="status">Loading events…</p>
    <section v-else-if="error" class="panel">
      <p class="error" role="alert">{{ error }}</p>
      <button @click="load">Try again</button>
    </section>
    <p v-else-if="!events.length" class="panel">No events have been announced yet. Check back soon.</p>
    <div v-else class="event-grid">
      <article v-for="event in events" :key="event.id" class="panel event-card">
        <p class="eyebrow">{{ new Date(event.starts_at).toLocaleString() }}</p>
        <h2>{{ event.title }}</h2>
        <p>{{ event.location }}</p>
        <p class="event-summary">{{ event.description || 'Open this event to find out more.' }}</p>
        <router-link class="button" :to="`/events/${event.id}`">View details</router-link>
      </article>
    </div>
  </main>
</template>
