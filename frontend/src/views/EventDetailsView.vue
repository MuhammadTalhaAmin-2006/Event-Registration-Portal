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
  } catch (e) { if (current === loadNumber) error.value = e.message }
  finally { if (current === loadNumber) loading.value = false }
}
async function register() {
  busy.value = true
  registrationError.value = ''
  try { result.value = (await eventsAPI.register(event.value.id)).message }
  catch (e) {
    registrationError.value = e.message
    needsLogin.value = e.status === 401
  } finally { busy.value = false }
}
watch(() => route.params.id, load, { immediate: true })
</script>

<template>
  <PortalNav />
  <main class="portal-page">
    <router-link to="/events">← All events</router-link>
    <p v-if="loading" role="status">Loading event…</p>
    <section v-else-if="error" class="panel">
      <p class="error" role="alert">{{ error }}</p><button @click="load">Try again</button>
    </section>
    <article v-else-if="event" class="panel event-details">
      <p class="eyebrow">{{ new Date(event.starts_at).toLocaleString() }}</p>
      <h1>{{ event.title }}</h1>
      <p><strong>Location:</strong> {{ event.location }}</p>
      <p class="description">{{ event.description || 'No additional description provided.' }}</p>
      <p v-if="result" class="success" role="status">{{ result }}</p>
      <p v-if="registrationError" class="error" role="alert">{{ registrationError }}</p>
      <router-link v-if="needsLogin" to="/login">Log in to register</router-link>
      <button :disabled="busy || !!result" @click="register">{{ result ? 'Registered' : busy ? 'Registering…' : 'Register for event' }}</button>
    </article>
  </main>
</template>
