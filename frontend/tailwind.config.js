/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50:  '#fdf8f3',
          100: '#f9edd9',
          200: '#f2d8af',
          300: '#e8bb7a',
          400: '#d99645',
          500: '#c47d2a',
          600: '#a86320',
          700: '#8a4e1c',
          800: '#6e3d1c',
          900: '#5a321c',
        },
        skin: {
          light: '#f5deb3',
          medium: '#c68642',
          dark: '#8b4513',
          deep: '#4a2007',
        }
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui'],
      }
    }
  },
  plugins: []
}
