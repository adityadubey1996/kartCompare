import { COLORS, MONO, SANS, P_COLORS, P_INIT, P_NAMES, P_TEXT, PLATFORMS } from "../theme";
import type { JobStatus, Platform } from "../types";

interface LoadingProps {
  progress: number;
  status: JobStatus;
  message: string;
  onBack: () => void;
}

const CHIPS = [
  "🧈 Amul Butter", "🐂 Red Bull 250ml", "🍜 Maggi 70g", "🥚 Eggs 12pk",
  "🍫 Dairy Milk Silk", "🥤 Sprite 750ml", "🧴 Head & Shoulders", "☕ Nescafé Classic",
  "🥛 Amul Lassi", "🧅 Onions 1kg", "🍅 Tomatoes 500g", "🍪 Parle-G",
];

// Map the single backend job status to a plausible per-platform display state.
// The backend searches all platforms in parallel per item, so we reflect the
// overall phase rather than fake per-platform timings.
function platformState(status: JobStatus): "waiting" | "searching" | "done" {
  if (status === "done") return "done";
  if (status === "searching") return "searching";
  return "waiting";
}

export function Loading({ progress, status, message, onBack }: LoadingProps) {
  const pState = platformState(status);

  return (
    <div
      style={{
        position: "relative",
        zIndex: 1,
        minHeight: "100vh",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "40px 24px 100px",
      }}
    >
      <button
        onClick={onBack}
        style={{
          position: "absolute",
          top: 28,
          left: 28,
          background: "rgba(255,255,255,0.05)",
          border: "1px solid rgba(255,255,255,0.08)",
          borderRadius: 10,
          padding: "8px 16px",
          color: COLORS.textMuted,
          fontSize: 13,
        }}
      >
        ← Back
      </button>

      <div
        style={{
          width: "100%",
          maxWidth: 500,
          background: "rgba(20,23,31,0.88)",
          border: "1px solid rgba(255,255,255,0.07)",
          borderRadius: 22,
          padding: 36,
          backdropFilter: "blur(24px)",
        }}
      >
        <div style={{ marginBottom: 26 }}>
          <h2
            style={{
              fontFamily: SANS,
              fontSize: 19,
              fontWeight: 700,
              color: COLORS.textPrimary,
              margin: "0 0 6px",
            }}
          >
            {status === "parsing"
              ? "Reading your Blinkit cart…"
              : "Scanning 4 platforms for the best price"}
          </h2>
          <p
            style={{
              fontSize: 13,
              color: COLORS.textMuted,
              margin: 0,
              minHeight: 20,
            }}
          >
            {message || "Working…"}
          </p>
        </div>

        {/* Overall progress */}
        <div
          style={{
            height: 6,
            background: "rgba(255,255,255,0.06)",
            borderRadius: 100,
            overflow: "hidden",
            marginBottom: 6,
          }}
        >
          <div
            style={{
              height: "100%",
              width: `${progress}%`,
              background: "linear-gradient(90deg, #22C55E, #34D399)",
              borderRadius: 100,
              transition: "width 0.5s ease",
            }}
          />
        </div>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            marginBottom: 30,
          }}
        >
          <span style={{ fontSize: 11, color: COLORS.textFaint }}>
            {status === "parsing" ? "Parsing…" : "Scanning…"}
          </span>
          <span
            style={{ fontSize: 11, color: COLORS.textMuted, fontFamily: MONO }}
          >
            {progress}%
          </span>
        </div>

        {/* Platform rows */}
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {PLATFORMS.map((p) => (
            <PlatformRow key={p} platform={p} state={pState} progress={progress} />
          ))}
        </div>

        <p
          style={{
            textAlign: "center",
            fontSize: 12,
            color: COLORS.textFaint,
            margin: "24px 0 0",
            paddingTop: 24,
            borderTop: "1px solid rgba(255,255,255,0.04)",
          }}
        >
          This usually takes 8–15 seconds
        </p>
      </div>

      {/* Scrolling item chips */}
      <div
        style={{
          position: "fixed",
          bottom: 0,
          left: 0,
          right: 0,
          height: 60,
          display: "flex",
          alignItems: "center",
          overflow: "hidden",
          pointerEvents: "none",
          maskImage:
            "linear-gradient(to right, transparent 0%, black 8%, black 92%, transparent 100%)",
          WebkitMaskImage:
            "linear-gradient(to right, transparent 0%, black 8%, black 92%, transparent 100%)",
        }}
      >
        <div
          style={{
            display: "flex",
            gap: 10,
            animation: "chipScroll 30s linear infinite",
            paddingLeft: 10,
          }}
        >
          {[...CHIPS, ...CHIPS].map((c, i) => (
            <span
              key={i}
              style={{
                display: "inline-flex",
                alignItems: "center",
                padding: "5px 13px",
                background: "rgba(255,255,255,0.03)",
                border: "1px solid rgba(255,255,255,0.06)",
                borderRadius: 100,
                fontSize: 12,
                color: "#475569",
                whiteSpace: "nowrap",
                flexShrink: 0,
              }}
            >
              {c}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}

function PlatformRow({
  platform,
  state,
  progress,
}: {
  platform: Platform;
  state: "waiting" | "searching" | "done";
  progress: number;
}) {
  const color = P_COLORS[platform];
  const barPct = state === "done" ? 100 : state === "searching" ? Math.max(progress, 15) : 0;
  const label =
    state === "done" ? "✓ Done" : state === "searching" ? "Searching…" : "Waiting…";
  const dotStyle: React.CSSProperties =
    state === "done"
      ? { background: color }
      : state === "searching"
        ? { background: color, animation: "pulse 1.1s ease-in-out infinite" }
        : { background: "rgba(255,255,255,0.08)" };

  return (
    <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
      <div
        style={{
          width: 30,
          height: 30,
          borderRadius: 8,
          background: color,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: platform === "bigbasket" ? 9 : 13,
          fontWeight: 800,
          color: P_TEXT[platform],
          flexShrink: 0,
        }}
      >
        {P_INIT[platform]}
      </div>
      <span
        style={{
          fontSize: 13,
          fontWeight: 500,
          color: COLORS.textPrimary,
          width: 78,
          flexShrink: 0,
        }}
      >
        {P_NAMES[platform]}
      </span>
      <div
        style={{
          flex: 1,
          height: 3,
          background: "rgba(255,255,255,0.06)",
          borderRadius: 100,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${barPct}%`,
            background: color,
            borderRadius: 100,
            transition: "width 0.7s ease",
          }}
        />
      </div>
      <div style={{ width: 8, height: 8, borderRadius: "50%", flexShrink: 0, ...dotStyle }} />
      <span
        style={{
          fontSize: 11,
          color: COLORS.textMuted,
          width: 90,
          textAlign: "right",
          flexShrink: 0,
        }}
      >
        {label}
      </span>
    </div>
  );
}
