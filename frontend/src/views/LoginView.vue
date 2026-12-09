
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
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

    const response = await authAPI.getMe()

    alert(`Welcome back, ${response.user.username}!`)
    router.push('/dashboard')
  } catch (error) {
    errorMessage.value = error.message || 'Login failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <section class="auth-card">
      <h1>Welcome Back</h1>
      <p>Login to your Event Registration Portal</p>

      <form @submit.prevent="handleLogin">
        <label for="email">Email Address</label>
        <input
          id="email"
          v-model="email"
          type="email"
          placeholder="Enter your email"
          required
        />

        <label for="password">Password</label>
        <input
          id="password"
          v-model="password"
          type="password"
          placeholder="Enter your password"
          required
        />

        <p v-if="errorMessage" style="color: red;">
          {{ errorMessage }}
        </p>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Logging In...' : 'Login' }}
        </button>
      </form>

      <p>
        Don't have an account?
        <router-link to="/signup">Sign up</router-link>
      </p>
    </section>
  </main>
</template>
