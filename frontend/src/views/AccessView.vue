<script setup>
import { useRoute } from 'vue-router'
import PortalNav from '../components/PortalNav.vue'
const route = useRoute()
</script>
<template>
  <PortalNav />
  <main class="portal-page panel">
    <h1>{{ route.path === '/forbidden' ? 'Admin access required' : 'Unable to verify your session' }}</h1>
    <p>{{ route.path === '/forbidden' ? 'Your account does not have permission to manage events.' : 'The server could not be reached. Please try again shortly.' }}</p>
    <router-link to="/events">Browse events</router-link>
    <router-link v-if="route.path !== '/forbidden'" to="/dashboard">Try again</router-link>
  </main>
</template>
