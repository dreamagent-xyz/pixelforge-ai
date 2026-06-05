/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Space Grotesk"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
      colors: {
        ink: { 950: '#0a0e14', 900: '#10151c', 800: '#161b24', 700: '#1f2632', 600: '#2a3140' },
        acid: { DEFAULT: '#c7ff3d', 600: '#a8e024' },
        amber: { DEFAULT: '#ff9d3d', 600: '#e67e22' },
      },
    },
  },
  plugins: [],
}
