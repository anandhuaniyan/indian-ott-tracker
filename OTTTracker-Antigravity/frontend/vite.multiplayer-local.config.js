// Dedicated loopback-only review. Never falls back to the production API.
import { defineConfig } from "vite";
export default defineConfig({
  envDir: "./src/games",
  define: { "import.meta.env.VITE_API_URL": JSON.stringify("") },
  server: {
    host: "127.0.0.1", port: 5189, strictPort: true,
    proxy: {
      "/api": { target: "http://127.0.0.1:8019", ws: true },
      "/__games_test__": "http://127.0.0.1:8019",
    },
  },
});
