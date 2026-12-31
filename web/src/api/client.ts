import type { paths } from "./schema";

type Health = paths["/api/health"]["get"]["responses"]["200"]["content"]["application/json"];

/**
 * Calls the API on the portal's own origin and returns the JSON it answers.
 *
 * A write carries the session's state-change token. With no live session the browser is sent to
 * sign in through `window.location.assign`; any other problem rejects with a readable message.
 */
// eslint-disable-next-line @typescript-eslint/require-await -- a stub until the next commit
export async function callApi<T>(path: string, init: RequestInit = {}): Promise<T> {
  throw new Error(`not implemented: ${init.method ?? "GET"} ${path}`);
}

/** Calls the API on the portal's own origin with the browser's fetch. */
export async function getHealth(): Promise<Health> {
  const response = await fetch("/api/health", { headers: { Accept: "application/json" } });
  if (!response.ok) {
    throw new Error(`The API answered ${String(response.status)}`);
  }
  return (await response.json()) as Health;
}
