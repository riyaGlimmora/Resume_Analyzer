/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#12151C',
        inkraised: '#1B1F29',
        paper: '#F7F5F1',
        papermuted: '#EDEAE2',
        signal: '#4FD1D9',
        signaldim: '#2E8E93',
        gap: '#E8A94C',
        danger: '#E36262',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['Inter', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
    },
  },
  plugins: [],
};
