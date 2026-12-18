<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import PortalNav from '../components/PortalNav.vue'
import { authAPI } from '../services/api'

const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const errorMessage = ref('')
const loading = ref(false)

async function handleSignup() {
  errorMessage.value = ''
  loading.value = true
  try {
    await authAPI.register(username.value, email.value, password.value)
    await router.push('/login')
  } catch (error) {
    errorMessage.value = error.message || 'Account creation failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <PortalNav />
  <main class="auth-page signup-page">
    <section class="auth-card">
      <span class="section-label">YOUR NEXT CHAPTER</span>
      <h1>Make your<br /><em>entrance.</em></h1>
      <p class="auth-intro">Create an account and start reserving your place at events worth experiencing.</p>

      <form @submit.prevent="handleSignup">
        <label for="username">Username</label>
        <input id="username" v-model="username" type="text" placeholder="Choose a username" minlength="3" maxlength="50" autocomplete="username" required />

        <label for="email">Email Address</label>
        <input id="email" v-model="email" type="email" placeholder="you@example.com" autocomplete="email" required />

        <label for="password">Password</label>
        <input id="password" v-model="password" type="password" placeholder="At least 8 characters" minlength="8" maxlength="72" autocomplete="new-password" required />

        <p v-if="errorMessage" class="auth-error" role="alert">{{ errorMessage }}</p>
        <button class="auth-submit" type="submit" :disabled="loading">{{ loading ? 'Creating account…' : 'Create Account' }}</button>
      </form>

      <p class="auth-switch">Already have an account? <router-link to="/login">Sign in</router-link></p>
    </section>
    <aside class="auth-aside" aria-hidden="true"><span>BE PART</span><strong>OF<br />THE<br /><em>MOMENT.</em></strong><i>✳</i><small>DISCOVER · CONNECT · EXPERIENCE</small></aside>
  </main>
</template>
