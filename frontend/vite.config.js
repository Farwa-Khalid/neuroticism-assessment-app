import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In development the React app calls /api/... on its own address, and Vite
// forwards those calls to the FastAPI backend. This avoids CORS problems.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
