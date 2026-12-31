import { callApi, getHealth } from "./client";

describe("getHealth", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns the API's answer", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json({ status: "ok" })));

    await expect(getHealth()).resolves.toEqual({ status: "ok" });
  });

  it("throws when the API answers an error", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 503 })));

    await expect(getHealth()).rejects.toThrow("The API answered 503");
  });
});

describe("callApi", () => {
  const problem = (status: number, type: string, title: string) =>
    Response.json({ type, title, status, correlationId: "test-correlation-id" }, { status });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
    window.history.replaceState({}, "", "/");
  });

  it("AC-2: sends the browser to sign in, and back to the current path, on a 401", async () => {
    window.history.replaceState({}, "", "/account");
    const assign = vi.spyOn(window.location, "assign").mockImplementation(() => undefined);
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(problem(401, "signed-out", "Signed out.")));

    callApi("/api/members/me").catch(() => undefined);

    await vi.waitFor(() => {
      expect(assign).toHaveBeenCalledOnce();
    });
    const target = new URL(String(assign.mock.calls[0]?.[0]), "http://localhost");
    expect(target.pathname).toBe("/api/sign-in");
    expect(target.searchParams.get("return")).toBe("/account");
  });

  it("AC-3: turns any other problem into a message with its title and correlation id", async () => {
    const answer = problem(500, "unexpected-error", "Something went wrong on our side.");
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(answer));

    const message = await callApi("/api/members/me").then(
      () => "no error",
      (error: unknown) => (error as Error).message,
    );

    expect(message).toContain("Something went wrong on our side.");
    expect(message).toContain("test-correlation-id");
  });

  it("AC-6: sends the state token, read once per page load, on every write", async () => {
    vi.resetModules();
    const fresh = await import("./client");
    const fetched = vi.fn((path: string, init?: RequestInit) => {
      const body = path === "/api/session" ? { stateToken: "test-state-token" } : {};
      return Promise.resolve(Response.json(body, { headers: { "X-Method": init?.method ?? "" } }));
    });
    vi.stubGlobal("fetch", fetched);
    const write = (path: string) => fresh.callApi(path, { method: "POST", body: "{}" });

    await Promise.allSettled([write("/api/first"), write("/api/second")]);
    await write("/api/third").catch(() => undefined);

    const tokens = Object.fromEntries(
      fetched.mock.calls
        .filter(([path]) => path !== "/api/session")
        .map(([path, init]) => [path, new Headers(init?.headers).get("X-State-Token")]),
    );
    expect(tokens).toEqual({
      "/api/first": "test-state-token",
      "/api/second": "test-state-token",
      "/api/third": "test-state-token",
    });
    expect(fetched.mock.calls.filter(([path]) => path === "/api/session")).toHaveLength(1);
  });
});
