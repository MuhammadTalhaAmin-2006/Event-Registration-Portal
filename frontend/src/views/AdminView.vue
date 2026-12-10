<script setup>
import { onMounted, reactive, ref } from 'vue'
import PortalNav from '../components/PortalNav.vue'
import { eventsAPI } from '../services/events'

const events = ref([])
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const message = ref('')
const editing = ref(null)
const pendingDelete = ref(null)
const form = reactive({ title: '', description: '', location: '', starts_at: '' })

async function load() {
  loading.value = true
  error.value = ''
  try { events.value = (await eventsAPI.list()).events }
  catch (e) { error.value = e.message }
  finally { loading.value = false }
}
function reset() {
  editing.value = null
  Object.assign(form, { title: '', description: '', location: '', starts_at: '' })
}
function edit(event) {
  editing.value = event.id
  const date = new Date(event.starts_at)
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  Object.assign(form, { ...event, description: event.description || '', starts_at: localDate.toISOString().slice(0, 16) })
  message.value = ''
  document.getElementById('event-title').focus()
}
async function save() {
  busy.value = true
  error.value = ''
  message.value = ''
  try {
    const data = { title: form.title.trim(), location: form.location.trim(),
      description: form.description.trim() || null, starts_at: new Date(form.starts_at).toISOString() }
    if (!data.title || !data.location) throw new Error('Title and location cannot be blank.')
    if (editing.value !== null) await eventsAPI.update(editing.value, data)
    else await eventsAPI.create(data)
    message.value = editing.value !== null ? 'Event updated.' : 'Event created.'
    reset()
    await load()
  } catch (e) { error.value = e.message }
  finally { busy.value = false }
}
async function remove() {
  busy.value = true
  error.value = ''
  message.value = ''
  try {
    await eventsAPI.remove(pendingDelete.value.id)
    if (editing.value === pendingDelete.value.id) reset()
    pendingDelete.value = null
    message.value = 'Event deleted.'
    await load()
  } catch (e) {
    error.value = e.status === 500
      ? 'The server could not delete this event. It may have registrations; ask the backend owner to check before trying again.'
      : e.message
  } finally { busy.value = false }
}
onMounted(load)
</script>

<template>
  <PortalNav />
  <main class="portal-page">
    <h1>Event management</h1>
    <p class="intro">Create and maintain the events available in the portal.</p>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="message" class="success" role="status">{{ message }}</p>
    <div class="admin-layout">
      <section class="panel">
        <h2>{{ editing !== null ? 'Edit event' : 'Create an event' }}</h2>
        <form class="event-form" @submit.prevent="save">
          <fieldset :disabled="busy">
            <label for="event-title">Title</label>
            <input id="event-title" v-model="form.title" maxlength="200" required />
            <label for="event-location">Location</label>
            <input id="event-location" v-model="form.location" maxlength="255" required />
            <label for="event-start">Start date and time (your local time)</label>
            <input id="event-start" v-model="form.starts_at" type="datetime-local" required />
            <label for="event-description">Description (optional)</label>
            <textarea id="event-description" v-model="form.description" rows="5"></textarea>
            <div class="actions">
              <button type="submit">{{ busy ? 'Saving…' : editing !== null ? 'Save changes' : 'Create event' }}</button>
              <button v-if="editing !== null" type="button" class="secondary" @click="reset">Cancel edit</button>
            </div>
          </fieldset>
        </form>
      </section>
      <section class="panel">
        <div class="section-heading"><h2>Existing events</h2><button class="secondary" :disabled="loading || busy" @click="load">Refresh</button></div>
        <p v-if="loading" role="status">Loading events…</p>
        <p v-else-if="!events.length">No events yet. Create your first event using the form.</p>
        <p v-else class="eyebrow">{{ events.length }} event{{ events.length === 1 ? '' : 's' }}</p>
        <article v-for="event in events" :key="event.id" class="admin-event">
          <h3>{{ event.title }}</h3>
          <p>{{ new Date(event.starts_at).toLocaleString() }} · {{ event.location }}</p>
          <div class="actions">
            <router-link :to="`/events/${event.id}`">View</router-link>
            <button class="secondary" :disabled="busy" @click="edit(event)">Edit</button>
            <button class="danger" :disabled="busy" @click="pendingDelete = event">Delete</button>
          </div>
        </article>
      </section>
    </div>
    <section v-if="pendingDelete" class="panel delete-confirm" role="alert" aria-labelledby="delete-title">
      <h2 id="delete-title">Delete “{{ pendingDelete.title }}”?</h2>
      <p>This permanently removes the event. Events with registrations may be blocked by the database.</p>
      <div class="actions"><button class="danger" :disabled="busy" @click="remove">Confirm delete</button><button class="secondary" :disabled="busy" @click="pendingDelete = null">Keep event</button></div>
    </section>
  </main>
</template>
