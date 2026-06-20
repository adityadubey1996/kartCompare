import { useState } from "react";
import { COLORS, MONO, SANS } from "../theme";

interface LandingProps {
  onCompare: (shareUrl: string, lat: number, lon: number) => void;
  detecting: boolean;
  coords: { lat: number; lon: number } | null;
  locationLabel: string;
  onDetectLocation: () => void;
  error: string | null;
}

const PLATFORM_CHIPS = [
  { name: "Blinkit", color: "#F9E000" },
  { name: "Zepto", color: "#8B5CF6" },
  { name: "Swiggy Instamart", color: "#FC8019" },
  { name: "BigBasket", color: "#84CC16" },
];

// A real, working example cart link can be dropped in here later.
const EXAMPLE_URL = "https://link.blinkit.com/bln/example";

export function Landing({
  onCompare,
  detecting,
  coords,
  locationLabel,
  onDetectLocation,
  error,
}: LandingProps) {
  const [url, setUrl] = useState("");
  const [focused, setFocused] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const [latText, setLatText] = useState("");
  const [lonText, setLonText] = useState("");

  const submit = () => {
    const lat = coords?.lat ?? parseFloat(latText);
    const lon = coords?.lon ?? parseFloat(lonText);
    onCompare(url.trim(), lat, lon);
  };

  const handlePaste: React.ClipboardEventHandler<HTMLInputElement> = (e) => {
    const text = e.clipboardData.getData("text") || "";
    if (text.toLowerCase().includes("blinkit")) {
      setUrl(text);
      const lat = coords?.lat ?? parseFloat(latText);
      const lon = coords?.lon ?? parseFloat(lonText);
      if (!Number.isNaN(lat) && !Number.isNaN(lon)) {
        setTimeout(() => onCompare(text.trim(), lat, lon), 150);
      }
    }
  };

  const inputStyle: React.CSSProperties = {
    width: "100%",
    height: 60,
    background: "rgba(255,255,255,0.05)",
    border: `1.5px solid ${focused ? "rgba(34,197,94,0.5)" : "rgba(255,255,255,0.1)"}`,
    boxShadow: focused
      ? "0 0 0 4px rgba(34,197,94,0.09), inset 0 1px 2px rgba(0,0,0,0.2)"
      : "inset 0 1px 2px rgba(0,0,0,0.15)",
    borderRadius: 14,
    color: COLORS.textPrimary,
    padding: "0 20px 0 58px",
    fontFamily: "'Inter', sans-serif",
    fontSize: 14,
    letterSpacing: "0.01em",
    transition: "border-color 0.2s, box-shadow 0.2s",
  };

  return (
    <div
      style={{
        position: "relative",
        zIndex: 1,
        minHeight: "100vh",
        display: "flex",
        flexDirection: "column",
      }}
    >
      {/* Nav */}
      <nav
        style={{
          display: "flex",
          alignItems: "center",
          padding: "22px clamp(20px, 5vw, 48px)",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div
            style={{
              width: 34,
              height: 34,
              borderRadius: 9,
              background: "linear-gradient(135deg, #22C55E, #16A34A)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 16,
              fontWeight: 800,
              fontFamily: SANS,
              color: "#fff",
            }}
          >
            K
          </div>
          <span
            style={{
              fontFamily: SANS,
              fontWeight: 800,
              fontSize: 18,
              letterSpacing: "-0.4px",
              color: COLORS.textPrimary,
            }}
          >
            KartCompare
          </span>
        </div>
        <div
          style={{
            marginLeft: "auto",
            display: "flex",
            alignItems: "center",
            gap: 6,
            background: "rgba(34,197,94,0.08)",
            border: "1px solid rgba(34,197,94,0.2)",
            borderRadius: 100,
            padding: "5px 13px",
          }}
        >
          <span
            style={{
              width: 6,
              height: 6,
              borderRadius: "50%",
              background: COLORS.green,
              flexShrink: 0,
              animation: "pulse 2s ease-in-out infinite",
            }}
          />
          <span
            style={{
              fontSize: 11,
              fontWeight: 600,
              color: COLORS.green,
              letterSpacing: "0.6px",
            }}
          >
            LIVE · 4 PLATFORMS
          </span>
        </div>
      </nav>

      {/* Hero */}
      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          padding: "20px 24px 60px",
          textAlign: "center",
        }}
      >
        {/* Platform chips */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 8,
            marginBottom: 36,
            flexWrap: "wrap",
            justifyContent: "center",
          }}
        >
          {PLATFORM_CHIPS.map((p) => (
            <div
              key={p.name}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 5,
                background: `${p.color}14`,
                border: `1px solid ${p.color}33`,
                borderRadius: 100,
                padding: "5px 12px",
              }}
            >
              <span
                style={{
                  width: 7,
                  height: 7,
                  borderRadius: "50%",
                  background: p.color,
                  flexShrink: 0,
                }}
              />
              <span style={{ fontSize: 12, fontWeight: 600, color: p.color }}>
                {p.name}
              </span>
            </div>
          ))}
        </div>

        {/* Headline */}
        <h1
          style={{
            fontFamily: SANS,
            fontSize: "clamp(40px, 6vw, 78px)",
            fontWeight: 800,
            lineHeight: 1.04,
            letterSpacing: "-2.5px",
            color: COLORS.textPrimary,
            margin: "0 0 20px",
            maxWidth: 740,
            textWrap: "balance",
          }}
        >
          Your cart.
          <br />
          <span
            style={{
              background: "linear-gradient(100deg, #22C55E 20%, #34D399 80%)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              backgroundClip: "text",
            }}
          >
            Every price.
          </span>
          <br />
          One glance.
        </h1>

        <p
          style={{
            fontSize: 16,
            lineHeight: 1.8,
            color: COLORS.textMuted,
            maxWidth: 420,
            margin: "0 0 44px",
          }}
        >
          Paste your Blinkit share cart link. We search 4 platforms so you
          don't have to.
        </p>

        {/* Input card */}
        <div
          style={{
            width: "100%",
            maxWidth: 580,
            background: "rgba(20,23,31,0.75)",
            border: "1px solid rgba(255,255,255,0.07)",
            borderRadius: 20,
            padding: 24,
            backdropFilter: "blur(20px)",
            display: "flex",
            flexDirection: "column",
            gap: 14,
          }}
        >
          {/* URL input */}
          <div style={{ position: "relative" }}>
            <div
              style={{
                position: "absolute",
                left: 14,
                top: "50%",
                transform: "translateY(-50%)",
                zIndex: 1,
                pointerEvents: "none",
              }}
            >
              <div
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: 7,
                  background: "#F9E000",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 13,
                  fontWeight: 800,
                  color: "#1a1a1a",
                }}
              >
                B
              </div>
            </div>
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              onPaste={handlePaste}
              onFocus={() => setFocused(true)}
              onBlur={() => setFocused(false)}
              onKeyDown={(e) => e.key === "Enter" && submit()}
              placeholder="https://link.blinkit.com/..."
              style={inputStyle}
            />
          </div>

          {/* Location row */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 12,
            }}
          >
            <button
              onClick={() => setExpanded((v) => !v)}
              style={{
                background: "none",
                border: "none",
                color: COLORS.textMuted,
                fontSize: 13,
                display: "flex",
                alignItems: "center",
                gap: 5,
                padding: 0,
              }}
            >
              📍 {expanded ? "↑ Hide location" : "Set location manually"}
            </button>
            <span style={{ fontSize: 12, color: "#475569", textAlign: "right" }}>
              {locationLabel}
            </span>
          </div>

          {expanded && (
            <div style={{ display: "flex", gap: 8 }}>
              <input
                type="text"
                value={latText}
                onChange={(e) => setLatText(e.target.value)}
                placeholder="Latitude"
                style={manualInput}
              />
              <input
                type="text"
                value={lonText}
                onChange={(e) => setLonText(e.target.value)}
                placeholder="Longitude"
                style={manualInput}
              />
              <button
                onClick={onDetectLocation}
                style={{
                  height: 42,
                  padding: "0 14px",
                  background: "rgba(34,197,94,0.1)",
                  border: "1px solid rgba(34,197,94,0.22)",
                  borderRadius: 10,
                  color: COLORS.green,
                  fontSize: 12,
                  fontWeight: 600,
                  whiteSpace: "nowrap",
                }}
              >
                {detecting ? "…" : "Auto"}
              </button>
            </div>
          )}

          {/* CTA */}
          <button
            onClick={submit}
            style={{
              width: "100%",
              height: 54,
              borderRadius: 12,
              border: "none",
              background:
                "linear-gradient(90deg, #16A34A, #22C55E, #16A34A)",
              backgroundSize: "200% 100%",
              animation: "shimmerMove 3.5s linear infinite",
              color: "#fff",
              fontSize: 16,
              fontWeight: 700,
              fontFamily: SANS,
              letterSpacing: "-0.3px",
            }}
          >
            Compare Prices →
          </button>

          {error && (
            <div
              style={{
                fontSize: 13,
                color: COLORS.danger,
                background: "rgba(239,68,68,0.08)",
                border: "1px solid rgba(239,68,68,0.2)",
                borderRadius: 10,
                padding: "10px 14px",
                textAlign: "left",
              }}
            >
              {error}
            </div>
          )}

          <div style={{ textAlign: "center", marginTop: -4 }}>
            <button
              onClick={() => {
                setUrl(EXAMPLE_URL);
              }}
              style={{
                background: "none",
                border: "none",
                color: COLORS.textFaint,
                fontSize: 12,
                padding: 0,
              }}
            >
              No link yet? Paste our example cart link →
            </button>
          </div>
        </div>

        <p
          style={{
            fontSize: 12,
            color: "#475569",
            marginTop: 18,
            fontFamily: MONO,
          }}
        >
          {coords
            ? `📍 ${coords.lat.toFixed(4)}, ${coords.lon.toFixed(4)}`
            : "Location needed for accurate, local pricing"}
        </p>
      </div>

      {/* Footer strip — honest, no fabricated metrics */}
      <div
        style={{
          borderTop: "1px solid rgba(255,255,255,0.04)",
          padding: "18px 48px",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 0,
          flexWrap: "wrap",
        }}
      >
        <span style={{ fontSize: 13, color: "#475569", padding: "0 22px" }}>
          Prices fetched <span style={{ color: COLORS.textPrimary, fontWeight: 600 }}>live</span>
        </span>
        <span style={{ color: "rgba(255,255,255,0.07)", fontSize: 22, lineHeight: 1 }}>·</span>
        <span style={{ fontSize: 13, color: "#475569", padding: "0 22px" }}>
          <span style={{ color: COLORS.green, fontWeight: 600 }}>4</span> platforms
          compared
        </span>
        <span style={{ color: "rgba(255,255,255,0.07)", fontSize: 22, lineHeight: 1 }}>·</span>
        <span style={{ fontSize: 13, color: "#475569", padding: "0 22px" }}>
          No login required
        </span>
      </div>
    </div>
  );
}

const manualInput: React.CSSProperties = {
  flex: 1,
  height: 42,
  background: "rgba(255,255,255,0.04)",
  border: "1px solid rgba(255,255,255,0.08)",
  borderRadius: 10,
  color: "#F1F5F9",
  padding: "0 12px",
  fontSize: 13,
};
