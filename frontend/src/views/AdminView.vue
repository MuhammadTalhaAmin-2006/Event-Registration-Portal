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
  try {
    const response = await eventsAPI.list()
    events.value = response.events || []
  } catch (e) {
    error.value = e.message || 'Unable to load events.'
  } finally {
    loading.value = false
  }
}

function reset() {
  editing.value = null
  Object.assign(form, { title: '', description: '', location: '', starts_at: '' })
}

function edit(event) {
  editing.value = event.id
  const date = new Date(event.starts_at)
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  Object.assign(form, {
    title: event.title,
    location: event.location,
    description: event.description || '',
    starts_at: localDate.toISOString().slice(0, 16)
  })
  message.value = ''
  document.getElementById('event-title')?.focus()
}

async function save() {
  busy.value = true
  error.value = ''
  message.value = ''
  try {
    const data = {
      title: form.title.trim(),
      location: form.location.trim(),
      description: form.description.trim() || null,
      starts_at: new Date(form.starts_at).toISOString()
    }
    if (!data.title || !data.location) throw new Error('Title and location cannot be blank.')
    if (editing.value !== null) await eventsAPI.update(editing.value, data)
    else await eventsAPI.create(data)
    message.value = editing.value !== null ? 'Event updated.' : 'Event created.'
    reset()
    await load()
  } catch (e) {
    error.value = e.message || 'Unable to save the event.'
  } finally {
    busy.value = false
  }
}

async function remove() {
  if (!pendingDelete.value) return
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
  } finally {
    busy.value = false
  }
}

onMounted(load)
</script>

<template>
  <PortalNav />

  <main class="admin-page">
    <section class="admin-hero">
      <div>
        <span class="section-label">PORTAL CONTROL ROOM</span>
        <h1 aria-label="Event management">Make things<br /><em>happen.</em></h1>
        <p>Create, update, and manage the events available to your community.</p>
      </div>
      <div class="admin-hero-mark" aria-hidden="true"><span>EP</span><strong>ADMIN<br />STUDIO</strong><i>✳</i></div>
    </section>

    <div v-if="error" class="admin-alert error" role="alert">{{ error }}</div>
    <div v-if="message" class="admin-alert success" role="status">{{ message }}</div>

    <div class="admin-layout">
      <section class="panel admin-form-panel">
        <div class="admin-panel-heading">
          <span class="section-label">{{ editing !== null ? 'UPDATE AN EVENT' : 'ADD SOMETHING NEW' }}</span>
          <h2>{{ editing !== null ? 'Edit event' : 'Create an event' }}<span>.</span></h2>
          <p>Share the essential details so attendees know what to expect.</p>
        </div>

        <form class="event-form" @submit.prevent="save">
          <fieldset :disabled="busy">
            <label for="event-title">Title</label>
            <input id="event-title" v-model="form.title" maxlength="200" placeholder="e.g. Campus Innovation Day" required />

            <label for="event-location">Location</label>
            <input id="event-location" v-model="form.location" maxlength="255" placeholder="Venue or address" required />

            <label for="event-start">Start date (your local time)</label>
            <input id="event-start" v-model="form.starts_at" type="datetime-local" required />

            <label for="event-description">Description <span>(optional)</span></label>
            <textarea id="event-description" v-model="form.description" rows="5" maxlength="5000" placeholder="What should attendees know about this event?"></textarea>

            <div class="admin-form-actions">
              <button class="primary-button" type="submit">{{ busy ? 'Saving…' : editing !== null ? 'Save changes' : 'Create event' }}</button>
              <button v-if="editing !== null" class="secondary-button" type="button" @click="reset">Cancel edit</button>
            </div>
          </fieldset>
        </form>
      </section>

      <section class="panel admin-list-panel">
        <div class="admin-list-heading">
          <div><span class="section-label">THE COLLECTION</span><h2>Existing events<span>.</span></h2></div>
          <button class="secondary-button" :disabled="loading || busy" @click="load">↻ Refresh</button>
        </div>

        <div v-if="loading" class="admin-state" role="status"><span class="loader"></span><p>Loading events...</p></div>
        <div v-else-if="!events.length" class="admin-state"><span class="empty-star">✳</span><h3>No events yet</h3><p>Create your first event using the form.</p></div>
        <template v-else>
          <p class="admin-event-count">{{ events.length }} EVENT{{ events.length === 1 ? '' : 'S' }} IN THE PORTAL</p>
          <article v-for="(event, index) in events" :key="event.id" class="admin-event">
            <div class="admin-event-top"><span class="card-number">EVENT {{ String(index + 1).padStart(2, '0') }}</span><span class="admin-event-date">{{ new Date(event.starts_at).toLocaleString() }}</span></div>
            <h3>{{ event.title }}</h3>
            <p class="admin-event-location">⌖ {{ event.location }}</p>
            <p v-if="event.description" class="admin-event-description">{{ event.description }}</p>
            <div class="actions">
              <router-link :to="`/events/${event.id}`">Preview ↗</router-link>
              <button class="secondary-button" :disabled="busy" @click="edit(event)">Edit</button>
              <button class="danger-button" :disabled="busy" @click="pendingDelete = event">Delete</button>
            </div>
          </article>
        </template>
      </section>
    </div>

    <section v-if="pendingDelete" class="panel delete-confirm" role="alert" aria-labelledby="delete-title">
      <div><span class="section-label">PLEASE CONFIRM</span><h2 id="delete-title">Delete “{{ pendingDelete.title }}”?</h2><p>This permanently removes the event. Events with registrations may be blocked by the database.</p></div>
      <div class="actions"><button class="danger-button" :disabled="busy" @click="remove">{{ busy ? 'Deleting…' : 'Confirm delete' }}</button><button class="secondary-button" :disabled="busy" @click="pendingDelete = null">Keep event</button></div>
    </section>

    <footer class="events-footer"><span>EVENT PORTAL · ADMIN</span><span>Thoughtful events start with thoughtful details.</span></footer>
  </main>
</template>
