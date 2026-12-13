import { defineConfig } from "vite";
const api = "http://127.0.0.1:8015";
export default defineConfig({
  server: { proxy: { "/api": api, "/uploads": api, "/demo": api } },
});
