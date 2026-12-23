import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const api = process.env.VITE_API_URL;

export default defineConfig({
  plugins: [
    api && {
      name: "api-url",
      enforce: "pre",
      transform: (code, id) =>
        id.includes("/src/") ? code.replace(/http:\/\/(localhost|127\.0\.0\.1):8000/g, api) : null,
    },
    react(),
  ],
});
