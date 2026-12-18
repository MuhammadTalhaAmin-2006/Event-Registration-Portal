
<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { authAPI } from '../services/api'

const router = useRouter()
const user = ref(null)
const error = ref('')
const busy = ref(false)

onMounted(async () => {
  try {
    user.value = await authAPI.getMe()
  } catch {
    user.value = null
  }
})

async function logout() {
  busy.value = true
  error.value = ''

  try {
    await authAPI.logout()
    user.value = null
    await router.push('/login')
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <header class="portal-header">
    <router-link class="portal-brand" to="/events" aria-label="Event Portal home">
      <span class="brand-mark">EP</span>
      <span class="brand-name">
        Event Registration<span> Portal</span>
      </span>
    </router-link>

    <nav aria-label="Main navigation">
      <router-link to="/events">Events</router-link>

      <router-link v-if="user" to="/dashboard">
        Dashboard
      </router-link>

      <router-link v-if="user?.role === 'admin'" to="/admin">
        Admin
      </router-link>

      <router-link v-if="!user" class="nav-login" to="/login">
        Sign in
      </router-link>

      <button
        v-if="user"
        class="nav-logout"
        :disabled="busy"
        @click="logout"
      >
        {{ busy ? 'Logging out…' : 'Sign out' }}
      </button>
    </nav>

    <p v-if="error" class="error" role="alert">
      {{ error }}
    </p>
  </header>
</template>

<style scoped>
.portal-brand {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
  color: var(--color-forest);
}

.brand-mark {
  display: grid;
  width: 42px;
  height: 42px;
  place-items: center;
  border-radius: 11px;
  background: var(--color-forest);
  color: var(--color-surface);
  font-family: var(--font-body);
  font-size: 15px;
  font-weight: 800;
  letter-spacing: -1px;
}

.brand-name {
  font-family: var(--font-display);
  font-size: 23px;
  font-weight: 700;
  letter-spacing: -1px;
}

.brand-name span {
  color: var(--color-accent);
}

.portal-header nav a {
  transition: background-color 160ms ease, color 160ms ease;
}

.portal-header nav .nav-login {
  padding: 10px 20px;
  border-radius: 8px;
  background: var(--color-forest);
  color: var(--color-surface);
}

.portal-header nav .nav-login:hover {
  background: var(--color-forest-deep);
  color: var(--color-surface);
}

.portal-header nav .router-link-active.nav-login {
  background: var(--color-forest-deep);
  color: var(--color-surface);
}

.portal-header nav .nav-logout {
  background: var(--color-accent);
}

.portal-header nav .nav-logout:hover {
  background: var(--color-accent-hover);
}

@media (prefers-reduced-motion: reduce) {
  .portal-header nav a {
    transition: none;
  }
}
</style>
