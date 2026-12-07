/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          navy: "#0F172A",
          green: "#10B981",
          surface: "#F8FAFC",
        },
      },
    },
  },
  plugins: [],
};
