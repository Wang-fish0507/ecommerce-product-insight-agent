import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#0f172a",
        mist: "#f5f7fb",
        line: "#d8dfeb",
        accent: "#1d4ed8",
        teal: "#0f766e",
        warn: "#b45309",
        danger: "#b91c1c"
      },
      boxShadow: {
        soft: "0 20px 40px rgba(15, 23, 42, 0.08)"
      },
      backgroundImage: {
        hero: "radial-gradient(circle at top left, rgba(29,78,216,0.16), transparent 40%), radial-gradient(circle at bottom right, rgba(15,118,110,0.18), transparent 30%)"
      }
    }
  },
  plugins: []
};

export default config;
