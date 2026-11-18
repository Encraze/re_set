import type { paths } from "./schema";

type Health = paths["/api/health"]["get"]["responses"]["200"]["content"]["application/json"];

/** Calls the API on the portal's own origin with the browser's fetch. */
export async function getHealth(): Promise<Health> {
  const response = await fetch("/api/health", { headers: { Accept: "application/json" } });
  if (!response.ok) {
    throw new Error(`The API answered ${String(response.status)}`);
  }
  return (await response.json()) as Health;
}
