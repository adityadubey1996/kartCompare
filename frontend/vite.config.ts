import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// Dev proxy: the browser only ever talks to the Vite origin (5173/5174), so the
// guest cookie + WebSocket are same-origin. Vite forwards /api and /ws to the
// FastAPI backend server-side — no CORS, no credentialed-wildcard trap.
//
// Default 8011 avoids a common local conflict: another app (e.g. Steel Browser
// Workbench) often binds 127.0.0.1:8000 while KartCompare listens on 0.0.0.0:8000,
// so proxying to :8000 can hit the wrong server and return HTML or 405 errors.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const BACKEND = env.BACKEND_URL || "http://127.0.0.1:8011";

  return {
    plugins: [react()],
    server: {
      port: 5173,
      proxy: {
        "/api": { target: BACKEND, changeOrigin: true },
        "/ws": { target: BACKEND, changeOrigin: true, ws: true },
      },
    },
    build: {
      outDir: "dist",
      sourcemap: false,
    },
  };
});
