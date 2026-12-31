import type { components, operations, paths } from "./schema";

type Health = paths["/api/health"]["get"]["responses"]["200"]["content"]["application/json"];
type Session = components["schemas"]["Session"];
type Problem =
  operations["getCurrentMember"]["responses"]["500"]["content"]["application/problem+json"];

const READ_METHODS = ["GET", "HEAD", "OPTIONS"];

let stateToken: Promise<string> | undefined;

/**
 * Calls the API on the portal's own origin and returns the JSON it answers.
 *
 * A write carries the session's state-change token. With no live session the browser is sent to
 * sign in through `window.location.assign`, and the call never settles, since the page is being
 * left; any other problem rejects with a readable message.
 */
export async function callApi<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");
  if (!READ_METHODS.includes(init.method ?? "GET")) {
    headers.set("X-State-Token", await readStateToken());
  }
  const response = await fetch(path, { ...init, headers });
  if (response.status === 401) {
    const query = new URLSearchParams({ return: window.location.pathname });
    window.location.assign(`/api/sign-in?${query.toString()}`);
    return new Promise<never>(() => undefined);
  }
  if (!response.ok) {
    throw new Error(await problemMessage(response));
  }
  return (await response.json()) as T;
}

/** Reads the state-change token once per page load; a failed read is tried again. */
function readStateToken(): Promise<string> {
  stateToken ??= callApi<Session>("/api/session").then(
    (session) => session.stateToken,
    (error: unknown) => {
      stateToken = undefined;
      throw error;
    },
  );
  return stateToken;
}

async function problemMessage(response: Response): Promise<string> {
  try {
    const { title, correlationId } = (await response.json()) as Problem;
    return `${title} If it happens again, quote the correlation id ${correlationId}.`;
  } catch {
    // The proxy answers without a problem body when the API is down.
    return `The API answered ${String(response.status)}`;
  }
}

/** Calls the API on the portal's own origin with the browser's fetch. */
export async function getHealth(): Promise<Health> {
  const response = await fetch("/api/health", { headers: { Accept: "application/json" } });
  if (!response.ok) {
    throw new Error(`The API answered ${String(response.status)}`);
  }
  return (await response.json()) as Health;
}
