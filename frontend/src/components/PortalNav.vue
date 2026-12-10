<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { authAPI } from '../services/api'

const router = useRouter()
const user = ref(null)
const error = ref('')
const busy = ref(false)
onMounted(async () => {
  try { user.value = await authAPI.getMe() } catch { user.value = null }
})
async function logout() {
  busy.value = true
  error.value = ''
  try {
    await authAPI.logout()
    user.value = null
    await router.push('/login')
  } catch (e) { error.value = e.message }
  finally { busy.value = false }
}
</script>

<template>
  <header class="portal-header">
    <router-link class="portal-brand" to="/events">Event Registration Portal</router-link>
    <nav aria-label="Main navigation">
      <router-link to="/events">Events</router-link>
      <router-link v-if="user" to="/dashboard">Dashboard</router-link>
      <router-link v-if="user?.role === 'admin'" to="/admin">Admin</router-link>
      <button v-if="user" :disabled="busy" @click="logout">{{ busy ? 'Logging out…' : 'Logout' }}</button>
      <router-link v-else to="/login">Login</router-link>
    </nav>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </header>
</template>
