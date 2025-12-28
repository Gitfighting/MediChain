/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    './index.html',
    './src/**/*.{vue,js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // 审计报告严格配色
        'cly-bg': '#0F172A',
        'cly-card': '#1E293B',
        'cly-accent': '#00F3FF',
        'cly-purple': '#A855F7',
        'cly-text-main': '#E2E8F0',
        'cly-text-sub': '#94A3B8',
        'cly-text-muted': '#64748B',
        'cly-success': '#22C55E',
        'cly-warning': '#F59E0B',
        'cly-danger': '#EF4444',
        'cly-border': '#334155',
        // 赛博医疗主题配色 (兼容旧代码)
        'cyber-dark': '#0f172a',
        'cyber-slate': '#1e293b',
        'cyber-cyan': '#06b6d4',
        'cyber-purple': '#a855f7',
        // 赛博朋克霓虹色板
        'neon-cyan': '#00f3ff',
        'neon-pink': '#ff0055',
        'neon-yellow': '#fcee0a',
        'neon-green': '#00ff41',
      },
      animation: {
        pulse: 'pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'flash-alert': 'flash 1s ease-in-out infinite',
        'scan-vertical': 'scanVertical 3s linear infinite',
      },
      keyframes: {
        flash: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.3' },
        },
        scanVertical: {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100%)' },
        },
      },
      boxShadow: {
        'neon-blue': '0 0 10px rgba(0, 243, 255, 0.5), 0 0 20px rgba(0, 243, 255, 0.3), 0 0 30px rgba(0, 243, 255, 0.2)',
        'neon-pink': '0 0 10px rgba(255, 0, 85, 0.5), 0 0 20px rgba(255, 0, 85, 0.3), 0 0 30px rgba(255, 0, 85, 0.2)',
        'neon-yellow': '0 0 10px rgba(252, 238, 10, 0.5), 0 0 20px rgba(252, 238, 10, 0.3), 0 0 30px rgba(252, 238, 10, 0.2)',
        'neon-green': '0 0 10px rgba(0, 255, 65, 0.5), 0 0 20px rgba(0, 255, 65, 0.3), 0 0 30px rgba(0, 255, 65, 0.2)',
      },
    },
  },
  plugins: [],
}
