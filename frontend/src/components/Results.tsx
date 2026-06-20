import { useEffect, useRef, useState } from "react";
import {
  COLORS, MONO, SANS, P_COLORS, P_FULL_NAMES, P_INIT, P_NAMES, P_TEXT, PLATFORMS, emojiFor,
} from "../theme";
import type { CompareResult, ItemRow, Platform } from "../types";
import { Confetti } from "./Confetti";

interface ResultsProps {
  result: CompareResult;
  onBack: () => void;
}

function useIsMobile(breakpoint = 768) {
  const [mobile, setMobile] = useState(
    typeof window !== "undefined" ? window.innerWidth < breakpoint : false,
  );
  useEffect(() => {
    const onResize = () => setMobile(window.innerWidth < breakpoint);
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, [breakpoint]);
  return mobile;
}

// Count-up animation for the cart totals.
function useCountUp(target: number, run: boolean, duration = 1400) {
  const [value, setValue] = useState(0);
  const raf = useRef<number>();
  useEffect(() => {
    if (!run) {
      setValue(target);
      return;
    }
    const start = performance.now();
    const tick = (now: number) => {
      const t = Math.min((now - start) / duration, 1);
      const ease = 1 - Math.pow(1 - t, 3);
      setValue(Math.round(target * ease));
      if (t < 1) raf.current = requestAnimationFrame(tick);
      else setValue(target);
    };
    raf.current = requestAnimationFrame(tick);
    return () => {
      if (raf.current) cancelAnimationFrame(raf.current);
    };
  }, [target, run, duration]);
  return value;
}

const inr = (n: number) => n.toLocaleString("en-IN");

export function Results({ result, onBack }: ResultsProps) {
  const isMobile = useIsMobile();
  const [copied, setCopied] = useState(false);
  const [revealed, setRevealed] = useState<number[]>([]);
  const cheapest = result.savings_reliable ? result.cheapest_platform : null;
  const reliableSavings = !!(result.savings_reliable && result.total_savings > 0);

  // Stagger row reveals.
  useEffect(() => {
    const timers = result.items.map((_, i) =>
      window.setTimeout(
        () => setRevealed((r) => [...r, i]),
        120 + i * 110,
      ),
    );
    return () => timers.forEach(clearTimeout);
  }, [result.items]);

  const [showConfetti, setShowConfetti] = useState(false);
  useEffect(() => {
    if (reliableSavings && result.total_savings >= 100) {
      setShowConfetti(true);
      const t = window.setTimeout(() => setShowConfetti(false), 3000);
      return () => window.clearTimeout(t);
    }
  }, [result.total_savings, reliableSavings]);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
    } catch {
      /* clipboard blocked — still flash the confirmation */
    }
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Most expensive in-stock total → the "vs" reference for savings.
  const totalsEntries = PLATFORMS.map((p) => [p, result.totals[p]] as const).filter(
    ([, v]) => v != null,
  ) as [Platform, number][];
  const mostExpensive = reliableSavings
    ? totalsEntries.reduce(
        (a, b) => (b[1] > a[1] ? b : a),
        totalsEntries[0] ?? (["blinkit", 0] as [Platform, number]),
      )
    : null;

  return (
    <div style={{ position: "relative", zIndex: 1, minHeight: "100vh" }}>
      {showConfetti && <Confetti />}

      {/* Sticky winner banner */}
      <div
        style={{
          position: "sticky",
          top: 0,
          zIndex: 50,
          background: "rgba(13,15,20,0.95)",
          backdropFilter: "blur(28px)",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
        }}
      >
        <div
          style={{
            maxWidth: 1120,
            margin: "0 auto",
            minHeight: 72,
            padding: isMobile ? "12px 18px" : "0 40px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 16,
            flexWrap: "wrap",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: isMobile ? 12 : 18 }}>
            <span style={{ fontSize: 26 }}>🏆</span>
            <div>
              <div
                style={{
                  fontSize: 10,
                  color: "#475569",
                  textTransform: "uppercase",
                  letterSpacing: "0.8px",
                  fontWeight: 700,
                  marginBottom: 2,
                }}
              >
                Cheapest platform
              </div>
              <div
                style={{
                  fontFamily: SANS,
                  fontSize: 20,
                  fontWeight: 800,
                  color: COLORS.textPrimary,
                  lineHeight: 1,
                }}
              >
                {cheapest ? P_FULL_NAMES[cheapest] : "Incomplete data"}
              </div>
              {!result.savings_reliable && (
                <div style={{ fontSize: 11, color: COLORS.textFaint, marginTop: 4 }}>
                  Not enough prices to compare fairly
                </div>
              )}
            </div>
            {reliableSavings && (
              <>
                <div
                  style={{
                    width: 1,
                    height: 38,
                    background: "rgba(255,255,255,0.07)",
                    display: isMobile ? "none" : "block",
                  }}
                />
                <div>
                  <div
                    style={{
                      fontSize: 10,
                      color: "#475569",
                      textTransform: "uppercase",
                      letterSpacing: "0.8px",
                      fontWeight: 700,
                      marginBottom: 2,
                    }}
                  >
                    You save
                  </div>
                  <div
                    style={{
                      fontFamily: MONO,
                      fontSize: 24,
                      fontWeight: 600,
                      color: COLORS.green,
                      lineHeight: 1,
                    }}
                  >
                    ₹{inr(result.total_savings)}
                  </div>
                </div>
                {!isMobile && mostExpensive && (
                  <span style={{ fontSize: 13, color: COLORS.textFaint }}>
                    vs {P_NAMES[mostExpensive[0]]}
                  </span>
                )}
              </>
            )}
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <button
              onClick={onBack}
              style={{
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.08)",
                borderRadius: 10,
                padding: "8px 18px",
                color: COLORS.textMuted,
                fontSize: 13,
                fontWeight: 500,
              }}
            >
              ← New cart
            </button>
            <button
              onClick={copy}
              style={{
                background: copied ? "rgba(34,197,94,0.18)" : "rgba(34,197,94,0.08)",
                border: `1px solid ${copied ? "rgba(34,197,94,0.35)" : "rgba(34,197,94,0.18)"}`,
                borderRadius: 10,
                padding: "8px 18px",
                color: COLORS.green,
                fontSize: 13,
                fontWeight: 600,
              }}
            >
              {copied ? "✓ Copied!" : "🔗 Share"}
            </button>
          </div>
        </div>
      </div>

      <div
        style={{
          maxWidth: 1120,
          margin: "0 auto",
          padding: isMobile ? "20px 16px 64px" : "32px 40px 64px",
        }}
      >
        {/* Platform total cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: isMobile ? "1fr 1fr" : "repeat(4, 1fr)",
            gap: isMobile ? 12 : 16,
            marginBottom: 40,
          }}
        >
          {PLATFORMS.map((p) => (
            <TotalCard
              key={p}
              platform={p}
              total={result.totals[p]}
              coverage={result.coverage?.[p]}
              isWinner={reliableSavings && p === result.cheapest_platform}
              run={revealed.length > 0}
            />
          ))}
        </div>

        {/* Comparison */}
        {isMobile ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            {result.items.map((item, i) => (
              <MobileItemCard key={i} item={item} visible={revealed.includes(i)} />
            ))}
          </div>
        ) : (
          <DesktopTable items={result.items} revealed={revealed} />
        )}

        {/* Footer note */}
        <div
          style={{
            textAlign: "center",
            marginTop: 28,
            fontSize: 12,
            color: COLORS.textFaint,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 8,
          }}
        >
          <span style={{ width: 5, height: 5, borderRadius: "50%", background: COLORS.textFaint }} />
          Prices fetched live at your location. They can change at any time and are not offers.
          <span style={{ width: 5, height: 5, borderRadius: "50%", background: COLORS.textFaint }} />
        </div>
      </div>
    </div>
  );
}

function TotalCard({
  platform,
  total,
  coverage,
  isWinner,
  run,
}: {
  platform: Platform;
  total: number | null;
  coverage?: { priced_items: number; total_items: number; complete: boolean };
  isWinner: boolean;
  run: boolean;
}) {
  const value = useCountUp(total ?? 0, run);
  const color = P_COLORS[platform];

  return (
    <div
      style={
        isWinner
          ? {
              padding: 2,
              background: "linear-gradient(135deg, #F59E0B, #EAB308, #F59E0B)",
              borderRadius: 18,
              animation: "winnerPop 1.6s ease-out 0.6s",
            }
          : { padding: 1, background: "rgba(255,255,255,0.06)", borderRadius: 16 }
      }
    >
      <div
        style={{
          background: "#14171F",
          borderRadius: isWinner ? 14 : 15,
          padding: 20,
          display: "flex",
          flexDirection: "column",
          minHeight: 130,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            marginBottom: 16,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <div
              style={{
                width: 28,
                height: 28,
                borderRadius: 7,
                background: color,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: platform === "bigbasket" ? 9 : 12,
                fontWeight: 800,
                color: P_TEXT[platform],
                flexShrink: 0,
              }}
            >
              {P_INIT[platform]}
            </div>
            <span style={{ fontSize: 13, fontWeight: 600, color: COLORS.textPrimary }}>
              {P_NAMES[platform]}
            </span>
          </div>
          {isWinner && <span style={{ fontSize: 18 }}>🏆</span>}
        </div>
        <div
          style={{
            fontFamily: MONO,
            fontSize: "clamp(24px, 6.5vw, 32px)",
            fontWeight: 600,
            color: total == null ? COLORS.textFaint : COLORS.textPrimary,
            letterSpacing: "-1.5px",
            marginBottom: 12,
            lineHeight: 1,
            whiteSpace: "nowrap",
          }}
        >
          {total == null ? "—" : `₹ ${inr(value)}`}
        </div>
        {isWinner && (
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              background: "rgba(245,158,11,0.1)",
              border: "1px solid rgba(245,158,11,0.28)",
              borderRadius: 100,
              padding: "3px 11px",
              marginBottom: 6,
              alignSelf: "flex-start",
            }}
          >
            <span style={{ fontSize: 10, fontWeight: 700, color: COLORS.gold, letterSpacing: "0.5px" }}>
              CHEAPEST
            </span>
          </div>
        )}
        {platform === "bigbasket" && total != null && (
          <div style={{ fontSize: 11, color: COLORS.textMuted, marginTop: 4 }}>⏱ 10–15 min</div>
        )}
        {coverage && !coverage.complete && coverage.priced_items > 0 && (
          <div style={{ fontSize: 11, color: COLORS.textFaint, marginTop: 4 }}>
            Partial — {coverage.priced_items}/{coverage.total_items} items priced
          </div>
        )}
        {total == null && (
          <div style={{ fontSize: 11, color: COLORS.textFaint, marginTop: 4 }}>
            {coverage && coverage.priced_items > 0
              ? `Only ${coverage.priced_items}/${coverage.total_items} items matched`
              : "No match found"}
          </div>
        )}
      </div>
    </div>
  );
}

function priceStyleOf(isCheapest: boolean): React.CSSProperties {
  return {
    fontFamily: MONO,
    fontSize: isCheapest ? 17 : 15,
    fontWeight: isCheapest ? 600 : 400,
    color: isCheapest ? COLORS.green : "#CBD5E1",
  };
}

function PriceCell({ item, platform }: { item: ItemRow; platform: Platform }) {
  const p = item.prices[platform];
  const cheapest = item.cheapest === platform;
  const status = p?.status ?? (p == null ? "not_found" : "ok");
  const dim = status !== "ok";
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        minHeight: 64,
        padding: "4px 8px",
        opacity: dim ? 0.45 : 1,
      }}
    >
      {status === "not_found" || p == null ? (
        <span style={{ fontSize: 13, color: COLORS.textFaint }}>—</span>
      ) : status === "uncertain" ? (
        <span style={{ fontSize: 10, color: COLORS.textFaint, lineHeight: 1.3 }}>
          No confident match
        </span>
      ) : status === "out_of_stock" ? (
        <span
          style={{
            fontSize: 10,
            color: COLORS.danger,
            background: "rgba(239,68,68,0.1)",
            border: "1px solid rgba(239,68,68,0.2)",
            padding: "3px 8px",
            borderRadius: 5,
            fontWeight: 600,
            letterSpacing: "0.3px",
            alignSelf: "flex-start",
          }}
        >
          OOS
        </span>
      ) : status === "no_price" ? (
        <span style={{ fontSize: 10, color: COLORS.textFaint }}>Price unavailable</span>
      ) : (
        <>
          <span style={priceStyleOf(cheapest)} title={p.name}>
            {p.price || "—"}
          </span>
          {p.quantity && (
            <span
              title={p.name}
              style={{
                fontSize: 10,
                color: COLORS.textMuted,
                marginTop: 2,
                maxWidth: "100%",
                overflow: "hidden",
                textOverflow: "ellipsis",
                whiteSpace: "nowrap",
              }}
            >
              {p.quantity}
            </span>
          )}
          {cheapest && item.savings >= 5 && (
            <div
              style={{
                width: 22,
                height: 2,
                background: COLORS.green,
                borderRadius: 1,
                marginTop: 4,
              }}
            />
          )}
        </>
      )}
    </div>
  );
}

function DesktopTable({ items, revealed }: { items: ItemRow[]; revealed: number[] }) {
  const gridCols = "1fr 145px 145px 145px 145px";
  return (
    <div
      style={{
        background: "rgba(20,23,31,0.55)",
        border: "1px solid rgba(255,255,255,0.06)",
        borderRadius: 18,
        overflow: "hidden",
      }}
    >
      {/* Column header (non-sticky — nested sticky + backdrop-filter breaks
          scrolling on Safari and hides the first row). */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: gridCols,
          background: "rgba(10,12,17,0.98)",
          borderBottom: "1px solid rgba(255,255,255,0.07)",
          padding: "13px 24px",
        }}
      >
        <span style={headerCellStyle}>Item</span>
        {PLATFORMS.map((p) => (
          <div key={p} style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <div
              style={{
                width: 16,
                height: 16,
                borderRadius: 4,
                background: P_COLORS[p],
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: 7,
                fontWeight: 800,
                color: P_TEXT[p],
                flexShrink: 0,
              }}
            >
              {P_INIT[p]}
            </div>
            <span style={headerCellStyle}>{P_NAMES[p]}</span>
          </div>
        ))}
      </div>

      {/* Rows */}
      {items.map((item, i) => {
        const visible = revealed.includes(i);
        return (
          <div
            key={i}
            style={{
              display: "grid",
              gridTemplateColumns: gridCols,
              padding: "14px 24px",
              borderBottom: "1px solid rgba(255,255,255,0.04)",
              alignItems: "center",
              background: i % 2 === 1 ? "rgba(255,255,255,0.013)" : "transparent",
              transition: "opacity 0.5s ease, transform 0.5s ease",
              opacity: visible ? 1 : 0,
              transform: visible ? "none" : "translateY(14px)",
            }}
          >
            <ItemNameCell item={item} />
            {PLATFORMS.map((p) => (
              <PriceCell key={p} item={item} platform={p} />
            ))}
          </div>
        );
      })}
    </div>
  );
}

function ItemNameCell({ item }: { item: ItemRow }) {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: 3,
        paddingRight: 16,
        minWidth: 0,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
        <span style={{ fontSize: 20, flexShrink: 0, lineHeight: 1 }}>
          {emojiFor(item.item_name)}
        </span>
        <span
          style={{
            fontSize: 14,
            fontWeight: 600,
            color: COLORS.textPrimary,
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          {item.item_name}
        </span>
      </div>
      <span style={{ fontSize: 12, color: COLORS.textMuted, marginLeft: 29 }}>
        {item.quantity_desc}
        {item.qty > 1 ? ` × ${item.qty}` : ""}
      </span>
      {item.savings >= 5 && item.cheapest && (
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            background: "rgba(34,197,94,0.08)",
            border: "1px solid rgba(34,197,94,0.18)",
            borderRadius: 100,
            padding: "2px 9px",
            maxWidth: "max-content",
            marginLeft: 29,
            marginTop: 4,
          }}
        >
          <span style={{ fontSize: 11, color: COLORS.green, fontWeight: 500 }}>
            Save ₹{item.savings} on {P_NAMES[item.cheapest]}
          </span>
        </div>
      )}
    </div>
  );
}

function MobileItemCard({ item, visible }: { item: ItemRow; visible: boolean }) {
  return (
    <div
      style={{
        background: "rgba(20,23,31,0.55)",
        border: "1px solid rgba(255,255,255,0.06)",
        borderRadius: 16,
        padding: 16,
        transition: "opacity 0.5s ease, transform 0.5s ease",
        opacity: visible ? 1 : 0,
        transform: visible ? "none" : "translateY(14px)",
      }}
    >
      <ItemNameCell item={item} />
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 8,
          marginTop: 14,
        }}
      >
        {PLATFORMS.map((p) => {
          const pr = item.prices[p];
          const cheapest = item.cheapest === p;
          const status = pr?.status ?? (pr == null ? "not_found" : "ok");
          const dim = status !== "ok";
          const label =
            status === "uncertain"
              ? "No match"
              : status === "out_of_stock"
                ? "OOS"
                : status === "no_price"
                  ? "N/A"
                  : pr?.price ?? "—";
          return (
            <div
              key={p}
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                background: cheapest && status === "ok" ? "rgba(34,197,94,0.07)" : "rgba(255,255,255,0.02)",
                border: `1px solid ${cheapest && status === "ok" ? "rgba(34,197,94,0.25)" : "rgba(255,255,255,0.05)"}`,
                borderRadius: 10,
                padding: "8px 11px",
                opacity: dim ? 0.45 : 1,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 6, minWidth: 0 }}>
                <div
                  style={{
                    width: 14,
                    height: 14,
                    borderRadius: 4,
                    background: P_COLORS[p],
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: 6,
                    fontWeight: 800,
                    color: P_TEXT[p],
                    flexShrink: 0,
                  }}
                >
                  {P_INIT[p]}
                </div>
                <div style={{ display: "flex", flexDirection: "column", minWidth: 0 }}>
                  <span style={{ fontSize: 12, color: COLORS.textMuted }}>{P_NAMES[p]}</span>
                  {status === "ok" && pr?.quantity && (
                    <span
                      title={pr.name}
                      style={{
                        fontSize: 9,
                        color: COLORS.textFaint,
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                        whiteSpace: "nowrap",
                        maxWidth: 90,
                      }}
                    >
                      {pr.quantity}
                    </span>
                  )}
                </div>
              </div>
              <span
                style={
                  dim
                    ? { fontSize: 11, color: status === "out_of_stock" ? COLORS.danger : COLORS.textFaint }
                    : priceStyleOf(cheapest)
                }
              >
                {label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

const headerCellStyle: React.CSSProperties = {
  fontSize: 10,
  fontWeight: 700,
  color: COLORS.textFaint,
  letterSpacing: "0.9px",
  textTransform: "uppercase",
};
