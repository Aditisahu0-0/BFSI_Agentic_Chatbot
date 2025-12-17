/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    darkMode: 'class',
    theme: {
        extend: {
            colors: {
                'tata-blue': {
                    50: '#f0f7ff',
                    100: '#e0effe',
                    200: '#bae0fd',
                    300: '#7cc2fc',
                    400: '#36a2fa',
                    500: '#0c87eb',
                    600: '#005eb8',
                    700: '#094896', // Header Color
                    800: '#173f7a', // Deep brand
                    900: '#113463',
                    950: '#0b2142',
                },
                'tata-yellow': {
                    400: '#e8ec53',
                    500: '#dbe422', // The Login Button
                    600: '#b8c015',
                },
                'tata-red': {
                    50: '#fff1f2',
                    100: '#ffe0e3',
                    200: '#ffc5ca',
                    300: '#ff9ba3',
                    400: '#ff6470',
                    500: '#f73243',
                    600: '#eb2226',
                    700: '#c5161c',
                    800: '#a3161c',
                    900: '#87181d',
                    950: '#4a080c',
                },
                // Keeping orange for legacy support
                'tata-orange': {
                    50: '#fff7ed',
                    100: '#ffedd5',
                    200: '#fed7aa',
                    300: '#fdba74',
                    400: '#fb923c',
                    500: '#f97316',
                },
                'tata-dark': '#37353E', // Custom Dark Background
            },
            backgroundImage: {
                'tata-gradient': 'linear-gradient(135deg, #fcfde9 0%, #ffffff 40%, #e6f4fd 100%)',
                'tata-gradient-dark': 'linear-gradient(180deg, #37353E 0%, #37353E 100%)', // Solid for uniformity
                'tata-header': 'linear-gradient(90deg, #173f7a 0%, #005eb8 100%)', // Simulated depth
            },
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
                display: ['Outfit', 'Inter', 'system-ui', 'sans-serif'],
            },
            boxShadow: {
                'glass': '0 8px 32px 0 rgba(31, 38, 135, 0.15)',
                'card': '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03)',
                'card-hover': '0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -2px rgba(0, 0, 0, 0.04)',
            },
            animation: {
                'slide-up': 'slideUp 0.3s ease-out forwards',
                'fade-in': 'fadeIn 0.2s ease-out forwards',
                'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
                'shimmer': 'shimmer 2.5s linear infinite',
                'spin-slow': 'spin 4s linear infinite', // For gradient borders
            },
            keyframes: {
                shimmer: {
                    'from': { backgroundPosition: '0 0' },
                    'to': { backgroundPosition: '-200% 0' },
                },
                slideUp: {
                    '0%': { transform: 'translateY(10px)', opacity: '0' },
                    '100%': { transform: 'translateY(0)', opacity: '1' },
                },
                fadeIn: {
                    '0%': { opacity: '0' },
                    '100%': { opacity: '1' },
                }
            }
        },
    },
    plugins: [],
}
