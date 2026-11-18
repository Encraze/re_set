import { mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";

import App from "./App.vue";
import { routes } from "./router";

describe("App", () => {
  it("shows the portal's title and the home screen", async () => {
    const router = createRouter({ history: createMemoryHistory(), routes });
    await router.push("/");
    await router.isReady();

    const wrapper = mount(App, { global: { plugins: [router] } });

    expect(wrapper.get("h1").text()).toBe("re-set portal");
    expect(wrapper.text()).toContain("Projects looking for people and funding");
  });
});
