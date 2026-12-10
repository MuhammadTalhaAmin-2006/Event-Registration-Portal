
<script setup>
import PortalNav from '../components/PortalNav.vue'
</script>

<template>
  <PortalNav />
  <main class="dashboard">

    <section>
      <h2>Welcome to your Dashboard!</h2>
      <p>Manage your event registrations from one place.</p>
      <router-link to="/events">Browse available events</router-link>
    </section>

    <section class="dashboard-content">
      <h3>My Events</h3>
      <p>Your registered events will appear here.</p>
    </section>
  </main>
</template>
