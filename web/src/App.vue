<script setup lang="ts">
import { RouterLink, RouterView } from "vue-router";
</script>

<template>
  <header class="topbar">
    <div class="topbar-in">
      <h1><RouterLink class="wordmark" to="/">re-set portal</RouterLink></h1>
    </div>
  </header>
  <main class="page">
    <RouterView />
  </main>
</template>

<style scoped>
.topbar {
  background: var(--surface);
  border-bottom: 1px solid var(--line);
}

.topbar-in {
  max-width: 60rem;
  margin: 0 auto;
  padding: 0.85rem 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

/* Flex keeps the line box's space under the baseline from making the header taller. */
h1 {
  display: flex;
  margin: 0;
  font: inherit;
}

.wordmark {
  display: inline-block;
  font: 700 1.05rem/1 var(--font-display);
  letter-spacing: -0.01em;
  color: var(--ink);
  text-decoration: none;
  border-top: 4px solid var(--pine);
  padding-top: 0.45rem;
}

.page {
  max-width: 60rem;
  margin: 0 auto;
  padding: 2.75rem 16px 3rem;
}
</style>
