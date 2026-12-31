import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter, type RouteRecordRaw } from "vue-router";

import App from "../App.vue";
import { routes as portalRoutes } from "../router";
import MemberLayout from "./MemberLayout.vue";

async function openAccount(routes: RouteRecordRaw[]) {
  const router = createRouter({ history: createMemoryHistory(), routes });
  await router.push("/account");
  await router.isReady();
  return mount(App, { global: { plugins: [router] } });
}

describe("MemberLayout", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("AC-4: shows the wordmark alone until the API says who is signed in", async () => {
    let answer: (response: Response) => void = () => undefined;
    const fetched = vi.fn(() => new Promise<Response>((resolve) => (answer = resolve)));
    vi.stubGlobal("fetch", fetched);
    const page = { render: () => "the member's page" };

    const wrapper = await openAccount([
      { path: "/account", component: MemberLayout, children: [{ path: "", component: page }] },
    ]);
    await flushPromises();

    expect(wrapper.findAll(".wordmark")).toHaveLength(1);
    expect(wrapper.text()).toBe("re-set portal");

    answer(Response.json({ displayName: "", memberId: "M-7Q4K9X2B" }));
    await flushPromises();

    expect(fetched).toHaveBeenCalledOnce();
    expect(wrapper.get("main").text()).toBe("the member's page");
  });

  it("AC-5: shows HTML in the API's answer as text, on the portal's own /account", async () => {
    const title = '<img src="x" onerror="alert(1)">';
    const body = { type: "unexpected-error", title, status: 500, correlationId: "test-id" };
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(body, { status: 500 })));

    const wrapper = await openAccount(portalRoutes);
    await flushPromises();

    expect(wrapper.findAll('[role="alert"]')).toHaveLength(1);
    expect(wrapper.get('[role="alert"]').text()).toContain(title);
    expect(wrapper.get('[role="alert"]').text()).toContain("test-id");
    expect(wrapper.find("img").exists()).toBe(false);
  });
});
