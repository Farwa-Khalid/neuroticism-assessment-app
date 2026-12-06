/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0E2A3B",
        fog: "#EDF1F5",
        iris: "#6B5CE7",
        lagoon: "#1FA89A",
        "lagoon-deep": "#0F7F74",
        marigold: "#F4B740",
        mist: "#4F6373",
      },
      fontFamily: {
        display: ['"Young Serif"', "Georgia", "serif"],
        sans: ['"Figtree Variable"', "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
