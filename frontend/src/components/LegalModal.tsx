import { useEffect, useState } from "react";
import { getLegal } from "../api";
import { COLORS, SANS } from "../theme";

interface LegalModalProps {
  kind: "terms" | "privacy";
  onClose: () => void;
}

// Very small markdown-ish renderer — enough for headings, bold, lists and
// paragraphs from the backend legal docs without pulling a markdown dependency.
function renderMarkdown(md: string): string {
  const esc = (s: string) =>
    s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return esc(md)
    .replace(/^###\s?(.*)$/gm, "<h3>$1</h3>")
    .replace(/^##\s?(.*)$/gm, "<h2>$1</h2>")
    .replace(/^#\s?(.*)$/gm, "<h1>$1</h1>")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/^\s*[-*]\s+(.*)$/gm, "<li>$1</li>")
    .replace(/(<li>[\s\S]*?<\/li>)/g, "<ul>$1</ul>")
    .split(/\n{2,}/)
    .map((block) =>
      /^\s*<(h\d|ul|li)/.test(block.trim()) ? block : `<p>${block.replace(/\n/g, "<br/>")}</p>`,
    )
    .join("\n");
}

export function LegalModal({ kind, onClose }: LegalModalProps) {
  const [content, setContent] = useState<string>("Loading…");
  const [version, setVersion] = useState<string>("");

  useEffect(() => {
    let alive = true;
    getLegal(kind)
      .then((d) => {
        if (!alive) return;
        setContent(renderMarkdown(d.content));
        setVersion(d.version);
      })
      .catch(() => alive && setContent("<p>Could not load this document.</p>"));
    return () => {
      alive = false;
    };
  }, [kind]);

  return (
    <div
      onClick={onClose}
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 300,
        background: "rgba(8,9,13,0.7)",
        backdropFilter: "blur(6px)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: 20,
      }}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        style={{
          width: "100%",
          maxWidth: 760,
          maxHeight: "85vh",
          display: "flex",
          flexDirection: "column",
          background: "#14171F",
          border: "1px solid rgba(255,255,255,0.09)",
          borderRadius: 18,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "16px 22px",
            borderBottom: "1px solid rgba(255,255,255,0.06)",
          }}
        >
          <div style={{ display: "flex", alignItems: "baseline", gap: 10 }}>
            <h3 style={{ margin: 0, fontFamily: SANS, fontSize: 16, fontWeight: 700 }}>
              {kind === "terms" ? "Terms of Service" : "Privacy Policy"}
            </h3>
            {version && (
              <span style={{ fontSize: 11, color: COLORS.textFaint }}>v{version}</span>
            )}
          </div>
          <button
            onClick={onClose}
            style={{
              background: "rgba(255,255,255,0.05)",
              border: "1px solid rgba(255,255,255,0.08)",
              borderRadius: 8,
              width: 30,
              height: 30,
              color: COLORS.textMuted,
              fontSize: 15,
            }}
          >
            ✕
          </button>
        </div>
        <div
          className="legal-body"
          style={{
            overflowY: "auto",
            padding: "20px 26px 30px",
            fontSize: 13.5,
            lineHeight: 1.7,
            color: "#CBD5E1",
          }}
          dangerouslySetInnerHTML={{ __html: content }}
        />
      </div>
    </div>
  );
}
