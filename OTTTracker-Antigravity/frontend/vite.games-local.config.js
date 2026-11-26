// Explicit opt-in preview. Never proxy the Games QA session to production :8000.
import { defineConfig } from "vite";
export default defineConfig({
  envDir: "./src/games",
  define: { "import.meta.env.VITE_API_URL": JSON.stringify("") },
  server: {
    host: "127.0.0.1",
    port: 5188,
    strictPort: true,
    proxy: {
      "/api": { target: "http://127.0.0.1:8018", ws: true },
      "/__games_test__": "http://127.0.0.1:8018",
    },
  },
});
