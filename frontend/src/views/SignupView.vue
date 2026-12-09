
<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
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
    await authAPI.register(
      username.value,
      email.value,
      password.value
    )

    alert('Account created successfully! Please log in.')
    router.push('/login')
  } catch (error) {
    errorMessage.value = Array.isArray(error.message)
      ? error.message.map(item => item.msg).join(', ')
      : error.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <section class="auth-card">
      <h1>Create Account</h1>
      <p>Join our Event Registration Portal</p>

      <form @submit.prevent="handleSignup">
        <label for="username">Username</label>
        <input
          id="username"
          v-model="username"
          type="text"
          placeholder="Choose a username"
          minlength="3"
          maxlength="50"
          required
        />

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
          placeholder="Create a password"
          minlength="8"
          maxlength="72"
          required
        />

        <p v-if="errorMessage" style="color: red;">
          {{ errorMessage }}
        </p>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Creating Account...' : 'Create Account' }}
        </button>
      </form>

      <p>
        Already have an account?
        <router-link to="/login">Login</router-link>
      </p>
    </section>
  </main>
</template>
