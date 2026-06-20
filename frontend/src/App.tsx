import { useCallback, useEffect, useRef, useState } from "react";
import { Background } from "./components/Background";
import { ConsentGate } from "./components/ConsentGate";
import { Landing } from "./components/Landing";
import { Loading } from "./components/Loading";
import { Results } from "./components/Results";
import {
  getConsent,
  postConsent,
  submitCompare,
  subscribeJob,
} from "./api";
import type { CompareResult, JobStatus } from "./types";
import { DEMO_RESULT } from "./demo";

type Screen = "landing" | "loading" | "results";

const IS_DEMO =
  typeof window !== "undefined" &&
  new URLSearchParams(window.location.search).get("demo") === "1";

interface PendingCompare {
  shareUrl: string;
  lat: number;
  lon: number;
}

export default function App() {
  const [screen, setScreen] = useState<Screen>("landing");
  const [coords, setCoords] = useState<{ lat: number; lon: number } | null>(null);
  const [detecting, setDetecting] = useState(false);
  const [locationLabel, setLocationLabel] = useState("Tap to detect location");
  const [landingError, setLandingError] = useState<string | null>(null);

  const [consentOk, setConsentOk] = useState(false);
  const [consentBusy, setConsentBusy] = useState(false);
  const [showConsent, setShowConsent] = useState(false);
  const pendingRef = useRef<PendingCompare | null>(null);

  const [jobStatus, setJobStatus] = useState<JobStatus>("pending");
  const [progress, setProgress] = useState(0);
  const [jobMessage, setJobMessage] = useState("Queued");
  const [result, setResult] = useState<CompareResult | null>(
    IS_DEMO ? DEMO_RESULT : null,
  );
  const unsubRef = useRef<(() => void) | null>(null);

  // ?demo=1 — jump straight to a sample results screen (no backend needed).
  useEffect(() => {
    if (IS_DEMO) setScreen("results");
  }, []);

  // Check existing consent (guest cookie) on first load.
  useEffect(() => {
    getConsent()
      .then((c) => setConsentOk(c.up_to_date))
      .catch(() => setConsentOk(false));
  }, []);

  // Try to detect location on mount (non-blocking, user can also do it manually).
  useEffect(() => {
    detectLocation(true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function detectLocation(silent = false) {
    if (!("geolocation" in navigator)) {
      if (!silent) setLocationLabel("Geolocation unavailable — enter manually");
      return;
    }
    setDetecting(true);
    setLocationLabel("Detecting…");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({ lat: pos.coords.latitude, lon: pos.coords.longitude });
        setLocationLabel("📍 Location detected");
        setDetecting(false);
      },
      () => {
        setDetecting(false);
        setLocationLabel(silent ? "Tap to detect location" : "Permission denied — enter manually");
      },
      { enableHighAccuracy: true, timeout: 8000 },
    );
  }

  const startJob = useCallback((pending: PendingCompare) => {
    setScreen("loading");
    setJobStatus("pending");
    setProgress(0);
    setJobMessage("Queued");
    setResult(null);

    submitCompare(pending.shareUrl, pending.lat, pending.lon)
      .then((res) => {
        unsubRef.current?.();
        unsubRef.current = subscribeJob(
          res.job_id,
          (s) => {
            setJobStatus(s.status);
            setProgress(s.progress);
            setJobMessage(s.message);
            if (s.status === "done" && s.result) {
              setResult(s.result);
              setScreen("results");
              unsubRef.current?.();
            } else if (s.status === "failed") {
              setLandingError(s.error || "Comparison failed. Please try again.");
              setScreen("landing");
              unsubRef.current?.();
            }
          },
          () => {
            /* transient transport error — subscribeJob already retries/polls */
          },
        );
      })
      .catch((err: Error & { status?: number; detail?: any }) => {
        if (err.status === 403 || err.detail?.code === "consent_required") {
          // Consent expired between check and submit — re-open the gate.
          pendingRef.current = pending;
          setConsentOk(false);
          setShowConsent(true);
          setScreen("landing");
          return;
        }
        setLandingError(err.message || "Could not start the comparison.");
        setScreen("landing");
      });
  }, []);

  const handleCompare = useCallback(
    (shareUrl: string, lat: number, lon: number) => {
      setLandingError(null);

      if (!shareUrl || !shareUrl.toLowerCase().includes("blinkit")) {
        setLandingError("Please paste a valid Blinkit share-cart link.");
        return;
      }
      if (Number.isNaN(lat) || Number.isNaN(lon)) {
        setLandingError("Location is required. Detect it or enter latitude & longitude.");
        return;
      }

      const pending: PendingCompare = { shareUrl, lat, lon };
      if (!consentOk) {
        pendingRef.current = pending;
        setShowConsent(true);
        return;
      }
      startJob(pending);
    },
    [consentOk, startJob],
  );

  const acceptConsent = useCallback(() => {
    setConsentBusy(true);
    postConsent(true)
      .then(() => {
        setConsentOk(true);
        setShowConsent(false);
        setConsentBusy(false);
        const pending = pendingRef.current;
        pendingRef.current = null;
        if (pending) startJob(pending);
      })
      .catch(() => {
        setConsentBusy(false);
        setShowConsent(false);
        setLandingError("Could not record consent. Please try again.");
      });
  }, [startJob]);

  const goBack = useCallback(() => {
    unsubRef.current?.();
    unsubRef.current = null;
    setScreen("landing");
    setResult(null);
    setProgress(0);
  }, []);

  useEffect(() => () => unsubRef.current?.(), []);

  return (
    <>
      <Background />
      {screen === "landing" && (
        <Landing
          onCompare={handleCompare}
          detecting={detecting}
          coords={coords}
          locationLabel={locationLabel}
          onDetectLocation={() => detectLocation(false)}
          error={landingError}
        />
      )}
      {screen === "loading" && (
        <Loading
          progress={progress}
          status={jobStatus}
          message={jobMessage}
          onBack={goBack}
        />
      )}
      {screen === "results" && result && <Results result={result} onBack={goBack} />}

      {showConsent && <ConsentGate onAccept={acceptConsent} busy={consentBusy} />}
    </>
  );
}
