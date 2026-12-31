<script setup lang="ts">
import { ref } from "vue";
import { RouterView } from "vue-router";

import { callApi } from "../api/client";
import type { components } from "../api/schema";

type Member = components["schemas"]["Member"];

const member = ref<Member>();
const problem = ref("");

callApi<Member>("/api/members/me").then(
  (answer) => {
    member.value = answer;
  },
  (error: unknown) => {
    problem.value = error instanceof Error ? error.message : String(error);
  },
);
</script>

<template>
  <p v-if="problem" role="alert">{{ problem }}</p>
  <RouterView v-else-if="member" />
</template>
