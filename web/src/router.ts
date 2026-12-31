import { createRouter, createWebHistory } from "vue-router";

import MemberLayout from "./layouts/MemberLayout.vue";
import AccountView from "./views/AccountView.vue";
import HomeView from "./views/HomeView.vue";

export const routes = [
  { path: "/", name: "home", component: HomeView },
  {
    path: "/account",
    component: MemberLayout,
    children: [{ path: "", name: "account", component: AccountView }],
  },
];

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});
