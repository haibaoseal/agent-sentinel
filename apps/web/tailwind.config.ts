import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#18202f",
        paper: "#f7f8fb",
        signal: "#1f8a70",
        alert: "#b42318",
        caution: "#b7791f",
      },
    },
  },
  plugins: [],
};

export default config;
