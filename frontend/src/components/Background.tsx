// Ambient animated blob mesh — fixed behind all screens.
export function Background() {
  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        pointerEvents: "none",
        overflow: "hidden",
        zIndex: 0,
      }}
    >
      <div
        style={{
          position: "absolute",
          width: 720,
          height: 720,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(34,197,94,0.07) 0%, transparent 65%)",
          top: -180,
          left: -140,
          animation: "blobFloat1 26s ease-in-out infinite",
        }}
      />
      <div
        style={{
          position: "absolute",
          width: 580,
          height: 580,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(139,92,246,0.06) 0%, transparent 65%)",
          top: "28%",
          right: -100,
          animation: "blobFloat2 32s ease-in-out infinite",
        }}
      />
      <div
        style={{
          position: "absolute",
          width: 460,
          height: 460,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(249,115,22,0.04) 0%, transparent 65%)",
          bottom: -100,
          left: "38%",
          animation: "blobFloat3 22s ease-in-out infinite",
        }}
      />
    </div>
  );
}
