import { useMemo } from "react";

const COLORS = ["#22C55E", "#34D399", "#6EE7B7", "#F9E000", "#8B5CF6", "#FC8019", "#84CC16"];

export function Confetti() {
  const particles = useMemo(
    () =>
      Array.from({ length: 60 }, (_, i) => {
        const left = (i / 60) * 110 - 5 + (Math.random() * 6 - 3);
        const dur = (0.9 + Math.random() * 1.3).toFixed(2);
        const del = (Math.random() * 0.7).toFixed(2);
        const size = Math.round(5 + Math.random() * 9);
        return { i, left, dur, del, size };
      }),
    [],
  );

  return (
    <div style={{ position: "fixed", inset: 0, pointerEvents: "none", zIndex: 9998 }}>
      {particles.map((p) => (
        <div
          key={p.i}
          style={{
            position: "fixed",
            left: `${p.left}%`,
            top: -10,
            width: p.size,
            height: p.size,
            borderRadius: p.i % 3 === 0 ? "50%" : 3,
            background: COLORS[p.i % COLORS.length],
            animation: `confettiFall ${p.dur}s ${p.del}s ease-in forwards`,
            zIndex: 9998,
          }}
        />
      ))}
    </div>
  );
}
