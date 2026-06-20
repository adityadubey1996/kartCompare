import type { ConsentStatus, JobStatusResponse } from "./types";

// All requests are same-origin (Vite proxy in dev, FastAPI static mount in
// prod), so the signed `kc_guest` cookie rides along automatically. We still
// set credentials: "include" to be explicit and survive any base-URL change.
const opts: RequestInit = {
  credentials: "include",
  headers: { "Content-Type": "application/json" },
};

async function json<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail: unknown = res.statusText;
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {
      /* non-JSON error body */
    }
    const err = new Error(
      typeof detail === "string" ? detail : JSON.stringify(detail),
    ) as Error & { status: number; detail: unknown };
    err.status = res.status;
    err.detail = detail;
    throw err;
  }
  return res.json() as Promise<T>;
}

export async function getConsent(): Promise<ConsentStatus> {
  return json<ConsentStatus>(await fetch("/api/consent", { ...opts, method: "GET" }));
}

export async function postConsent(accepted: boolean): Promise<ConsentStatus> {
  return json<ConsentStatus>(
    await fetch("/api/consent", {
      ...opts,
      method: "POST",
      body: JSON.stringify({ accepted }),
    }),
  );
}

export interface CompareSubmitResponse {
  job_id: string;
  status: string;
  message: string;
}

export async function submitCompare(
  share_url: string,
  lat: number,
  lon: number,
): Promise<CompareSubmitResponse> {
  return json<CompareSubmitResponse>(
    await fetch("/api/compare", {
      ...opts,
      method: "POST",
      body: JSON.stringify({ share_url, lat, lon }),
    }),
  );
}

export async function getJob(jobId: string): Promise<JobStatusResponse> {
  return json<JobStatusResponse>(
    await fetch(`/api/jobs/${jobId}`, { ...opts, method: "GET" }),
  );
}

export interface LegalDoc {
  version: string;
  content: string;
}

export async function getLegal(kind: "terms" | "privacy"): Promise<LegalDoc> {
  return json<LegalDoc>(await fetch(`/api/legal/${kind}`, { ...opts, method: "GET" }));
}

/**
 * Subscribe to live job progress over WebSocket. Falls back to polling if the
 * socket can't be opened. Returns a cleanup function.
 */
export function subscribeJob(
  jobId: string,
  onUpdate: (s: JobStatusResponse) => void,
  onError: (e: Error) => void,
): () => void {
  let closed = false;
  let pollTimer: number | undefined;
  let ws: WebSocket | undefined;

  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  const url = `${proto}//${location.host}/ws/jobs/${jobId}`;

  const startPolling = () => {
    if (closed) return;
    const tick = async () => {
      if (closed) return;
      try {
        const s = await getJob(jobId);
        onUpdate(s);
        if (s.status === "done" || s.status === "failed") return;
      } catch (e) {
        onError(e as Error);
      }
      pollTimer = window.setTimeout(tick, 1200);
    };
    tick();
  };

  try {
    ws = new WebSocket(url);
    ws.onmessage = (ev) => {
      if (closed) return;
      try {
        const data = JSON.parse(ev.data) as JobStatusResponse & { error?: string };
        onUpdate(data);
      } catch {
        /* ignore malformed frame */
      }
    };
    ws.onerror = () => {
      // Socket failed — degrade to polling rather than dying.
      if (!closed && (!ws || ws.readyState !== WebSocket.OPEN)) startPolling();
    };
    ws.onclose = (ev) => {
      if (!closed && ev.code !== 1000) {
        // Unexpected close before completion — fall back to polling.
        startPolling();
      }
    };
  } catch {
    startPolling();
  }

  return () => {
    closed = true;
    if (pollTimer) window.clearTimeout(pollTimer);
    try {
      ws?.close(1000);
    } catch {
      /* noop */
    }
  };
}
