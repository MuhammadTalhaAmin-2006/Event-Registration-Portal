<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import PortalNav from '../components/PortalNav.vue'
import { authAPI } from '../services/api'

const router = useRouter()
const email = ref('')
const password = ref('')
const errorMessage = ref('')
const loading = ref(false)

async function handleLogin() {
  errorMessage.value = ''
  loading.value = true
  try {
    await authAPI.login(email.value, password.value)
    await authAPI.getMe()
    await router.push('/dashboard')
  } catch (error) {
    errorMessage.value = error.message || 'Login failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <PortalNav />
  <main class="auth-page">
    <section class="auth-card">
      <span class="section-label">WELCOME BACK</span>
      <h1>Good to see<br /><em>you again.</em></h1>
      <p class="auth-intro">Sign in to manage your registrations and keep your next experience close.</p>

      <form @submit.prevent="handleLogin">
        <label for="email">Email Address</label>
        <input id="email" v-model="email" type="email" placeholder="you@example.com" autocomplete="email" required />

        <label for="password">Password</label>
        <input id="password" v-model="password" type="password" placeholder="Enter your password" autocomplete="current-password" required />

        <p v-if="errorMessage" class="auth-error" role="alert">{{ errorMessage }}</p>
        <button class="auth-submit" type="submit" :disabled="loading">{{ loading ? 'Signing in…' : 'Login' }}</button>
      </form>

      <p class="auth-switch">New to Event Portal? <router-link to="/signup">Create an account</router-link></p>
    </section>
    <aside class="auth-aside" aria-hidden="true"><span>MAKE</span><strong>ROOM<br />FOR<br /><em>MORE.</em></strong><i>✳</i><small>DISCOVER · CONNECT · EXPERIENCE</small></aside>
  </main>
</template>
