import { defineConfig } from "vite";
export default defineConfig({
  root: new URL(".", import.meta.url).pathname,
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:4310",
      "/files": "http://127.0.0.1:4310",
    },
  },
  build: { outDir: "dist", emptyOutDir: true },
});
