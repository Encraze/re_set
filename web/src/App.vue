<script setup lang="ts">
import { RouterView } from "vue-router";
</script>

<template>
  <header class="site-header">
    <h1>re-set portal</h1>
  </header>
  <main>
    <RouterView />
  </main>
</template>

<style scoped>
.site-header {
  padding: 1rem;
}
</style>
