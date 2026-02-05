/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0d1117",
        tide: "#0f2d2e",
        moss: "#1f6f5a",
        ember: "#f46f3a",
        mist: "#dbe7e4",
        slate: "#1f2937"
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'Space Grotesk'", "sans-serif"]
      },
      boxShadow: {
        glow: "0 0 40px rgba(244, 111, 58, 0.35)"
      }
    }
  },
  plugins: []
};