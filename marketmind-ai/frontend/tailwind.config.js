/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./src/**/*.{js,jsx,ts,tsx,html}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eff6ff",
          100: "#dbeafe",
          200: "#bfdbfe",
          300: "#93c5fd",
          400: "#60a5fa",
          500: "#3b82f6",
          600: "#2563eb",
          700: "#1d4ed8",
          800: "#1e40af",
          900: "#1e3a8a"
        }
      },
      boxShadow: {
        glass: "0 18px 45px rgba(15,23,42,0.45)"
      },
      backgroundImage: {
        "radial-gradient":
          "radial-gradient(circle at top, rgba(59,130,246,0.35), transparent 60%)",
        "hero-gradient":
          "linear-gradient(135deg, #0f172a 0%, #020617 45%, #1e293b 100%)"
      }
    }
  },
  plugins: []
};

