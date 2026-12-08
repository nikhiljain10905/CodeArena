import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        arena: {
          bg: "#080E1C",
          surface: "#0F182D",
          card: "#142038",
          border: "#1F2F50",
          accent: "#2563EB",
          cyan: "#06B6D4",
        },
      },
    },
  },
  plugins: [],
};

export default config;
