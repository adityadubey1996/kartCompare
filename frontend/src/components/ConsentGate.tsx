import { useState } from "react";
import { COLORS, SANS } from "../theme";
import { LegalModal } from "./LegalModal";

interface ConsentGateProps {
  onAccept: () => void;
  busy: boolean;
}

// Lightweight, functional consent bar. The backend requires a recorded consent
// before it will run a comparison (DPDP), so this gate is part of the working
// product, not legal decoration.
export function ConsentGate({ onAccept, busy }: ConsentGateProps) {
  const [doc, setDoc] = useState<null | "terms" | "privacy">(null);

  return (
    <>
      <div
        style={{
          position: "fixed",
          inset: 0,
          zIndex: 200,
          display: "flex",
          alignItems: "flex-end",
          justifyContent: "center",
          background: "rgba(8,9,13,0.55)",
          backdropFilter: "blur(4px)",
          padding: 16,
        }}
      >
        <div
          style={{
            width: "100%",
            maxWidth: 620,
            background: "rgba(20,23,31,0.96)",
            border: "1px solid rgba(255,255,255,0.09)",
            borderRadius: 18,
            padding: 24,
            boxShadow: "0 24px 60px rgba(0,0,0,0.5)",
            animation: "fadeSlideUp 0.35s ease",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 12 }}>
            <span style={{ fontSize: 20 }}>🔒</span>
            <h3
              style={{
                margin: 0,
                fontFamily: SANS,
                fontSize: 16,
                fontWeight: 700,
                color: COLORS.textPrimary,
              }}
            >
              Before we compare
            </h3>
          </div>
          <p style={{ margin: "0 0 16px", fontSize: 13.5, lineHeight: 1.7, color: COLORS.textMuted }}>
            To find local prices, KartCompare needs your approximate location and
            records each request (location, IP address, device, and the cart link
            you share). We use this only to run the comparison and improve the
            service. See our{" "}
            <button onClick={() => setDoc("terms")} style={linkBtn}>
              Terms
            </button>{" "}
            and{" "}
            <button onClick={() => setDoc("privacy")} style={linkBtn}>
              Privacy Policy
            </button>
            .
          </p>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
            <button
              onClick={onAccept}
              disabled={busy}
              style={{
                flex: 1,
                minWidth: 180,
                height: 46,
                borderRadius: 11,
                border: "none",
                background: "linear-gradient(90deg, #16A34A, #22C55E)",
                color: "#fff",
                fontSize: 14,
                fontWeight: 700,
                fontFamily: SANS,
                opacity: busy ? 0.7 : 1,
              }}
            >
              {busy ? "Saving…" : "Agree & continue"}
            </button>
          </div>
        </div>
      </div>
      {doc && <LegalModal kind={doc} onClose={() => setDoc(null)} />}
    </>
  );
}

const linkBtn: React.CSSProperties = {
  background: "none",
  border: "none",
  padding: 0,
  color: COLORS.green,
  fontSize: 13.5,
  fontWeight: 600,
  textDecoration: "underline",
  cursor: "pointer",
};
