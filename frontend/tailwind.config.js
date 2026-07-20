/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        ink: 'rgb(var(--c-ink) / <alpha-value>)',
        inkraised: 'rgb(var(--c-inkraised) / <alpha-value>)',
        paper: 'rgb(var(--c-paper) / <alpha-value>)',
        papermuted: 'rgb(var(--c-papermuted) / <alpha-value>)',
        signal: 'rgb(var(--c-signal) / <alpha-value>)',
        signaldim: 'rgb(var(--c-signaldim) / <alpha-value>)',
        gap: 'rgb(var(--c-gap) / <alpha-value>)',
        danger: 'rgb(var(--c-danger) / <alpha-value>)',
        line: 'rgb(var(--c-line) / <alpha-value>)',
        oncolor: 'rgb(var(--c-oncolor) / <alpha-value>)',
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
