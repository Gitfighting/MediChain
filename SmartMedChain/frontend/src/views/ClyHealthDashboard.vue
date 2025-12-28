<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { Bell, User } from 'lucide-vue-next'
import RiskGauge from '@/components/RiskGauge.vue'
import BioRadar from '@/components/BioRadar.vue'

// --- 图标组件定义 ---
const DatabaseIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path></svg>` }
const MessageCircleIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path></svg>` }
const ActivityIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>` }
const ChevronLeftIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 18 9 12 15 6"></polyline></svg>` }
const ArrowRightIcon = { template: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>` }
const HelpCircleIcon = { template: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>` }
const SparklesIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 2L14.5 9.5L22 12L14.5 14.5L12 22L9.5 14.5L2 12L9.5 9.5L12 2Z" fill="white" stroke="none"/></svg>` }

const isLoaded = ref(false)
const mainContent = ref<HTMLElement | null>(null)
const gaugeScore = ref(0)

// Define Risk Data for Gauge
const gaugeRisks = [
  {
    id: 'cancer',
    label: 'Cancer',
    value: '4.94%',
    valueNumeric: '4.94',
    riskLevel: '低风险',
    x: 103, y: 248,
    iconPath: "M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2 2 6.477 2 12s4.477 10 10 10zm0-5a5 5 0 1 0 0-10 5 5 0 0 0 0 10z",
    iconOffsetX: -40, iconOffsetY: -25,
    textAnchor: 'end', textX: -10, textY1: 5, textY2: 20,
    lineX2: 20, lineY2: 10
  },
  {
    id: 'heart',
    label: '心脏病',
    value: '34.21%',
    valueNumeric: '34.21',
    riskLevel: '高风险',
    x: 497, y: 248,
    iconPath: "M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z",
    iconOffsetX: 25, iconOffsetY: -25,
    textAnchor: 'start', textX: 10, textY1: 5, textY2: 20,
    lineX2: -20, lineY2: 10
  },
  {
    id: 'copd',
    label: '慢阻肺',
    value: '14.45%',
    valueNumeric: '14.45',
    riskLevel: '中风险',
    x: 110, y: 130,
    iconPath: "M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2",
    iconOffsetX: -8, iconOffsetY: -50,
    textAnchor: 'middle', textX: 0, textY1: -15, textY2: 30,
    lineX2: 10, lineY2: 20
  },
  {
    id: 'diabetes',
    label: '2型糖尿病',
    value: '17.32%',
    valueNumeric: '17.32',
    riskLevel: '中风险',
    x: 490, y: 130,
    iconPath: "M12 2.69l5.74 5.74a8.11 8.11 0 0 1 0 11.47 8.11 8.11 0 0 1-11.48 0 8.11 8.11 0 0 1 0-11.47L12 2.69z",
    iconOffsetX: -8, iconOffsetY: -50,
    textAnchor: 'middle', textX: 0, textY1: -15, textY2: 30,
    lineX2: -10, lineY2: 20
  },
  {
    id: 'stroke',
    label: '中风',
    value: '17.54%',
    valueNumeric: '17.54',
    riskLevel: '中风险',
    x: 300, y: 40,
    iconPath: "M13 2L3 14h9l-1 8 10-12h-9l1-8z",
    iconOffsetX: -8, iconOffsetY: -68,
    textAnchor: 'middle', textX: 0, textY1: -25, textY2: -5,
    lineX2: 0, lineY2: 40
  },
  // New Ticks
  {
    id: 'hypertension',
    label: '高血压',
    value: '22.10%',
    valueNumeric: '22.10',
    riskLevel: '中风险',
    x: 197, y: 71,
    iconPath: "M22 12h-4l-3 9L9 3l-3 9H2",
    iconOffsetX: -8, iconOffsetY: -50,
    textAnchor: 'middle', textX: 0, textY1: -15, textY2: 30,
    lineX2: 5, lineY2: 20
  },
  {
    id: 'obesity',
    label: '肥胖',
    value: '18.50%',
    valueNumeric: '18.50',
    riskLevel: '中风险',
    x: 403, y: 71,
    iconPath: "M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2 M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8",
    iconOffsetX: -8, iconOffsetY: -50,
    textAnchor: 'middle', textX: 0, textY1: -15, textY2: 30,
    lineX2: -5, lineY2: 20
  }
] as any; // Type casting as quick fix, better to import interface

// 汉化雷达图数据
const radarData = [
  { label: '生物机能', value: 80 },
  { label: '代谢水平', value: 65 },
  { label: '血脂健康', value: 45 },
  { label: '免疫血液', value: 70 },
  { label: '肾脏健康', value: 85 },
  { label: '肝脏健康', value: 60 },
]

const handleScroll = () => {
  if (!mainContent.value) return
  const { scrollTop, scrollHeight, clientHeight } = mainContent.value
  const indicator = document.querySelector('.scroll-indicator') as HTMLElement
  if (indicator) {
    if (scrollHeight > clientHeight && scrollHeight - scrollTop - clientHeight > 20) {
      indicator.style.opacity = '1'
    } else {
      indicator.style.opacity = '0'
    }
  }
}

onMounted(() => {
  setTimeout(() => {
    isLoaded.value = true
    setTimeout(() => {
      gaugeScore.value = 74
    }, 500)
  }, 100)
  if (mainContent.value) {
    mainContent.value.addEventListener('scroll', handleScroll)
    handleScroll()
    window.addEventListener('resize', handleScroll)
  }
})

onUnmounted(() => {
  if (mainContent.value) {
    mainContent.value.removeEventListener('scroll', handleScroll)
  }
  window.removeEventListener('resize', handleScroll)
})
</script>

<template>
  <div
    class="h-screen bg-[#0b101b] text-slate-200 font-sans flex flex-col selection:bg-cyan-400 selection:text-black overflow-hidden relative">

    <div
      class="fixed top-[-10%] left-[10%] w-[800px] h-[600px] bg-blue-700/10 rounded-full blur-[140px] pointer-events-none">
    </div>
    <div
      class="fixed bottom-[-10%] right-[0%] w-[600px] h-[600px] bg-cyan-900/10 rounded-full blur-[120px] pointer-events-none">
    </div>

    <!-- Header 修复: 增加 min-w-0 防止内容溢出，按钮组添加 flex-shrink-0 防止挤压 -->
    <header class="h-[64px] w-full relative z-20 flex-none bg-[#0b101b]/80 backdrop-blur-md border-b border-white/5">
      <div class="h-full w-full max-w-[1800px] mx-auto px-6 md:px-8 flex items-center justify-between gap-4">
        <div class="flex items-center gap-4 min-w-0 overflow-hidden">
          <div class="text-[20px] md:text-[24px] font-bold text-white tracking-tight flex items-center gap-3 min-w-0">
          <div
            class="w-8 h-8 rounded-full bg-gradient-to-tr from-cyan-400 to-purple-500 flex items-center justify-center shadow-lg shadow-cyan-500/20 flex-shrink-0">
            <svg width="18" height="18" viewBox="0 0 24 24" stroke="white" stroke-width="2.5" fill="none">
              <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"></path>
            </svg>
          </div>
          <!-- 标题修复: whitespace-nowrap 防止换行, truncate 优雅处理溢出 -->
          <span
            class="bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400 whitespace-nowrap truncate">智医链·全息健康助手</span>
        </div>

        <div
          class="hidden lg:flex items-center gap-6 ml-4 xl:ml-12 bg-[#172033] px-5 py-2.5 rounded-full border border-slate-700/30 shadow-xl flex-shrink-0">
          <div class="flex items-center gap-1.5">
            <div class="flex gap-[2px]">
              <div v-for="i in 8" :key="i" class="w-1 h-3 rounded-[1px] transition-all duration-500"
                :class="i <= 5 ? 'bg-blue-500' : 'bg-slate-700'"></div>
            </div>
            <div
              class="px-2 py-0.5 ml-1 bg-blue-600/20 rounded text-blue-400 text-xs font-bold border border-blue-500/20">
              +5 岁</div>
          </div>
          <div class="h-4 w-[1px] bg-slate-700"></div>
          <div class="flex items-baseline gap-2">
            <span class="text-slate-400 text-xs uppercase font-semibold tracking-wide">生物学年龄</span>
            <span class="text-xl font-bold text-white">47</span>
            <span class="text-[10px] text-slate-500">岁</span>
          </div>
          <div class="h-4 w-[1px] bg-slate-700"></div>
          <div class="flex items-baseline gap-2">
            <span class="text-slate-400 text-xs uppercase font-semibold tracking-wide">实际年龄</span>
            <span class="text-xl font-bold text-white">42</span>
            <span class="text-[10px] text-slate-500">岁</span>
          </div>
        </div>
        <div class="hidden xl:block text-xs text-slate-400 ml-4 leading-tight whitespace-nowrap">
          您的身体衰老速度比实际年龄<br>快 <span class="text-red-400 font-bold">5 岁</span>
        </div>
      </div>

      <!-- 按钮组修复: flex-shrink-0 确保绿色按钮不被压缩 -->
      <div class="flex items-center gap-2 md:gap-4 flex-shrink-0">
        <router-link to="/knowledge-base"
          class="flex items-center justify-center gap-2 bg-slate-700 hover:bg-slate-600 text-white w-9 h-9 md:w-auto md:h-auto md:px-4 md:py-2 rounded-full transition-colors shadow-lg shadow-slate-900/20 mr-0 md:mr-2 group">
          <component :is="DatabaseIcon" class="w-4 h-4 group-hover:scale-110 transition-transform" />
          <span class="text-sm font-bold hidden md:inline">知识库</span>
        </router-link>
        <router-link to="/qa"
          class="flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-500 text-white w-9 h-9 md:w-auto md:h-auto md:px-4 md:py-2 rounded-full transition-colors shadow-lg shadow-blue-500/20 mr-0 md:mr-2 group">
          <component :is="MessageCircleIcon" class="w-4 h-4 group-hover:scale-110 transition-transform" />
          <span class="text-sm font-bold hidden md:inline">智能问答</span>
        </router-link>
        <router-link to="/sereniq"
          class="flex items-center justify-center gap-2 bg-[#50C878] hover:bg-[#45b069] text-white w-9 h-9 md:w-auto md:h-auto md:px-4 md:py-2 rounded-full transition-colors shadow-lg shadow-[#50C878]/30 mr-0 md:mr-2 group">
          <component :is="ActivityIcon" class="w-4 h-4 group-hover:scale-110 transition-transform" />
          <span class="text-sm font-bold hidden md:inline">心理疗愈</span>
        </router-link>


        <div
          class="hidden sm:flex items-center bg-blue-600 rounded-full p-1 w-12 cursor-pointer shadow-inner hover:bg-blue-500 transition-colors">
          <div
            class="w-5 h-5 bg-white rounded-full shadow-md translate-x-5 transition-transform flex items-center justify-center">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="3"
              stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
            </svg>
          </div>
        </div>

        <button
          class="w-9 h-9 rounded-full hover:bg-white/5 flex items-center justify-center transition-colors text-slate-400 hover:text-white relative flex-shrink-0">
          <Bell class="w-4 h-4" />
          <span class="absolute top-2 right-2 w-1.5 h-1.5 bg-red-500 rounded-full border border-[#0f1523]"></span>
        </button>
        <button
          class="w-9 h-9 rounded-full bg-gradient-to-br from-slate-700 to-slate-800 border border-white/10 flex items-center justify-center shadow-inner flex-shrink-0">
          <User class="w-4 h-4 text-slate-300" />
        </button>
      </div>
      </div>
    </header>

    <main ref="mainContent"
      class="flex-1 min-h-0 relative z-10 overflow-y-auto scroll-smooth custom-scrollbar">

      <div class="w-full max-w-[1800px] mx-auto px-6 md:px-8 py-6 flex flex-col gap-6">
        <div
          class="fixed bottom-0 left-0 right-0 h-16 bg-gradient-to-t from-[#0f1523] to-transparent pointer-events-none z-50 opacity-0 transition-opacity duration-300 scroll-indicator">
        </div>

        <section class="flex-none p-0 relative">
          <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">

          <div class="lg:col-span-3 flex flex-col justify-between h-full min-h-[300px]">
            <div class="mt-2">
              <div
                class="flex items-center gap-2 text-slate-400 mb-2 cursor-pointer hover:text-white transition-colors group">
                <span class="text-sm font-medium">年龄报告</span>
                <span
                  class="text-[10px] px-2 py-0.5 rounded bg-[#3f1619] text-red-500 ml-2 font-bold uppercase tracking-wider border border-red-900/50">待改善</span>
              </div>
              <h1 class="text-5xl font-bold text-white mb-2 tracking-tight">生物学年龄</h1>
              <p class="text-slate-400 text-sm leading-relaxed max-w-[250px] opacity-80">
                评估身体衰老程度，揭示真实生物学年龄
              </p>
            </div>

            <div class="relative w-full aspect-square max-w-[280px] mx-auto lg:mx-0 mt-6 lg:mt-0 transition-transform duration-500 ease-out">
              <BioRadar :data="radarData" :offsetX="5" :scale="1.2" />
            </div>
          </div>

          <div class="lg:col-span-6 relative flex items-end justify-center">
            <div class="transform scale-110">
              <RiskGauge :score="gaugeScore" :percentile="74" :risks="gaugeRisks" />
            </div>
          </div>

          <div class="lg:col-span-3 flex flex-col justify-center">
            <div
              class="bg-[#1e293b]/60 backdrop-blur-md rounded-2xl p-5 border border-slate-700/50 shadow-xl h-full flex flex-col relative overflow-hidden group">

              <div class="flex justify-between items-start mb-3">
                <div class="flex items-baseline gap-1">
                  <span class="text-5xl font-bold text-white tracking-tight">5.2</span>
                  <span class="text-lg text-slate-400 font-medium">Kb</span>
                </div>
                <div
                  class="flex items-center gap-1.5 bg-[#1a1600] border border-yellow-500/30 px-2.5 py-1 rounded-full">
                  <div
                    class="w-3.5 h-3.5 rounded-full bg-yellow-500 flex items-center justify-center text-[#1a1600] text-[10px] font-bold">
                    !</div>
                  <span class="text-xs font-bold text-yellow-500">中等</span>
                </div>
              </div>

              <div class="w-full h-2.5 bg-slate-800/80 rounded-full mb-6 relative overflow-hidden">
                <div
                  class="absolute top-0 left-0 h-full w-[65%] bg-gradient-to-r from-blue-600 to-cyan-400 rounded-full shadow-[0_0_10px_rgba(34,211,238,0.4)]">
                </div>
              </div>

              <div class="mb-2">
                <h3 class="text-base font-bold text-white mb-1">端粒长度</h3>
                <p class="text-slate-400 text-xs leading-relaxed opacity-80 font-light">
                  您的端粒长度相当于典型的 50 岁人群水平
                </p>
              </div>

              <div class="relative w-full flex-1 min-h-[140px] mt-2">
                <svg class="w-full h-full overflow-visible" viewBox="0 0 240 130" preserveAspectRatio="none">
                  <defs>
                    <linearGradient id="chartFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stop-color="#3b82f6" stop-opacity="0.2" />
                      <stop offset="100%" stop-color="#3b82f6" stop-opacity="0" />
                    </linearGradient>
                    <filter id="glowLine" x="-50%" y="-50%" width="200%" height="200%">
                      <feDropShadow dx="0" dy="0" stdDeviation="2" flood-color="#ffffff" flood-opacity="0.5" />
                    </filter>
                  </defs>

                  <text x="-65" y="15" transform="rotate(-90)" class="text-[8px] fill-slate-500 font-sans"
                    text-anchor="middle">端粒长度 (kb)</text>

                  <g class="text-[9px] fill-slate-500 font-mono text-right">
                    <text x="21" y="10">6</text>
                    <text x="21" y="35">5.5</text>
                    <text x="21" y="60">5</text>
                    <text x="21" y="85">4.5</text>
                    <text x="21" y="110">4</text>
                  </g>

                  <g stroke="#334155" stroke-width="0.5" stroke-dasharray="2 2" opacity="0.4">
                    <line x1="40" y1="8" x2="240" y2="8" />
                    <line x1="40" y1="33" x2="240" y2="33" />
                    <line x1="40" y1="58" x2="240" y2="58" />
                    <line x1="40" y1="83" x2="240" y2="83" />
                    <line x1="40" y1="108" x2="240" y2="108" />
                  </g>

                  <line x1="190" y1="8" x2="190" y2="110" stroke="#94a3b8" stroke-width="1" stroke-dasharray="3 3"
                    opacity="0.5" />
                  <path d="M190 8 L188 12 H192 Z" fill="#94a3b8" opacity="0.5" />
                  <path d="M190 110 L188 106 H192 Z" fill="#94a3b8" opacity="0.5" />

                  <path d="M40,18 L90,23 L140,33 L180,38 L230,73 V110 H40 Z" fill="url(#chartFill)" />
                  <path d="M40,18 L90,23 L140,33 L180,38 L230,73" fill="none" stroke="#60a5fa" stroke-width="1.5" />

                  <circle cx="40" cy="18" r="2" fill="#1e293b" stroke="#60a5fa" stroke-width="1.5" />
                  <circle cx="90" cy="23" r="2" fill="#1e293b" stroke="#60a5fa" stroke-width="1.5" />
                  <circle cx="140" cy="33" r="2" fill="#1e293b" stroke="#60a5fa" stroke-width="1.5" />

                  <circle cx="190" cy="45" r="3.5" fill="#1e293b" stroke="white" stroke-width="2"
                    class="drop-shadow-[0_0_8px_rgba(255,255,255,0.8)] z-10" />

                  <circle cx="230" cy="73" r="2" fill="#1e293b" stroke="#60a5fa" stroke-width="1.5" />

                  <g class="text-[9px] fill-slate-500 font-mono text-center" transform="translate(0, 122)">
                    <text x="40" text-anchor="middle">10</text>
                    <text x="90" text-anchor="middle">20</text>
                    <text x="140" text-anchor="middle">30</text>
                    <text x="190" text-anchor="middle">40</text>
                    <text x="230" text-anchor="middle">50</text>
                  </g>
                </svg>

                <div class="absolute bottom-[-15px] w-full text-center">
                  <span class="text-[8px] text-slate-600 bg-[#1e293b]/80 px-2 rounded">年龄 (岁)</span>
                </div>
              </div>

              <div class="mt-5">
                <button
                  class="w-full py-2 bg-white hover:bg-slate-100 text-slate-900 rounded-full flex items-center justify-center gap-2 transition-all duration-300 shadow-lg group">
                  <span class="text-xs font-bold">查看完整报告</span>
                  <component :is="ArrowRightIcon" class="w-3.5 h-3.5 transition-transform group-hover:translate-x-1" />
                </button>
              </div>

            </div>
          </div>
        </div>
      </section>

      <!-- Grid 修复: 移除了 h-[385px] 固定高度，改为自动高度，修复了卡片内容截断问题 -->
      <section class="grid grid-cols-1 lg:grid-cols-12 gap-5 pb-8 relative">

        <div class="lg:col-span-4 flex flex-col gap-5">

          <div
            class="bg-white/95 rounded-[24px] p-6 shadow-sm border border-slate-200 backdrop-blur-sm relative flex-shrink-0">
            <div class="flex justify-between items-center mb-5">
              <h3 class="text-[16px] font-bold text-slate-900 tracking-tight">
                甲基化风险评分
              </h3>
              <button
                class="flex items-center gap-1 pl-3 pr-2 py-1 bg-white border border-slate-200 rounded-full shadow-sm hover:shadow-md hover:scale-105 transition-all group">
                <span class="text-[11px] font-bold text-slate-700">查看报告</span>
                <component :is="ChevronLeftIcon"
                  class="w-3 h-3 text-slate-400 rotate-180 group-hover:text-slate-600 transition-colors" />
              </button>
            </div>

            <p class="text-[15px] text-slate-500 mb-6 leading-[1.6] tracking-wide">
              甲基化评分为 <span class="font-bold text-slate-800">0.76</span> 相当于生物学年龄 47 岁，
              表明衰老加速。
            </p>

            <div class="flex items-end gap-5 mb-7">
              <div class="flex items-baseline gap-2">
                <span class="text-[42px] font-bold text-slate-900 leading-[0.85] tracking-tight">0.76</span>
                <span class="text-[11px] text-slate-400 font-medium whitespace-nowrap">(相当于 47 岁)</span>
              </div>

              <div class="w-[1px] h-10 bg-slate-200 mb-1"></div>

              <div class="flex flex-col gap-1 pb-0.5">
                <div class="flex items-baseline gap-1.5">
                  <span class="text-[28px] font-bold text-slate-800 leading-[0.85]">42</span>
                  <span class="text-[9px] text-slate-400 uppercase tracking-wider font-bold">实际年龄</span>
                </div>
                <div class="flex items-center gap-1.5 self-start mt-1">
                  <div class="w-1.5 h-1.5 rounded-full bg-yellow-400 shadow-[0_0_4px_rgba(250,204,21,0.8)]"></div>
                  <span class="text-[10px] font-bold text-slate-600">中等风险</span>
                </div>
              </div>
            </div>

            <div class="relative h-2.5 w-full bg-slate-100 rounded-full mb-1.5 overflow-visible">
              <div
                class="absolute inset-0 rounded-full bg-gradient-to-r from-emerald-500 via-yellow-400 to-orange-400 opacity-90">
              </div>

              <div
                class="absolute top-1/2 -translate-y-1/2 left-[62%] w-[2.5px] h-[16px] bg-slate-900 rounded-full z-10 border-[0.5px] border-white/40 shadow-sm">
              </div>
            </div>

            <div class="flex justify-between text-[10px] text-slate-400 font-bold tracking-wider px-0.5">
              <span>低</span>
              <span class="absolute left-1/2 -translate-x-1/2">中</span>
              <span>高</span>
            </div>
          </div>

          <div
            class="bg-white/95 rounded-[24px] p-6 shadow-sm border border-slate-200 flex-1 backdrop-blur-sm flex flex-col min-h-0">
            <h3 class="text-[16px] font-bold text-slate-900 mb-5 flex-shrink-0">表观遗传标记</h3>

            <div class="flex-1 overflow-y-auto custom-scrollbar pr-2 -mr-2">
              <div class="flex items-center gap-3 mb-5">
                <div
                  class="w-[22px] h-[22px] rounded-full bg-blue-500 text-white text-[11px] flex items-center justify-center font-bold shadow-md shadow-blue-500/20 pt-[1px]">
                  1
                </div>
                <span class="text-[12px] font-bold text-slate-800">组蛋白修饰标记</span>
              </div>

              <div class="grid grid-cols-2 gap-x-2 gap-y-5">
                <div class="group cursor-pointer">
                  <div class="flex items-center gap-2 mb-0.5">
                    <component :is="ChevronLeftIcon"
                      class="w-3 h-3 text-slate-400 rotate-180 group-hover:text-blue-500 transition-colors flex-shrink-0" />
                    <span class="text-[14px] font-bold text-slate-700 truncate">PON3 基因</span>
                  </div>
                  <div class="text-[12px] text-slate-400 pl-5 leading-tight truncate">(对氧磷酶 3)</div>
                </div>

                <div class="group cursor-pointer">
                  <div class="flex items-center gap-2 mb-0.5">
                    <component :is="ChevronLeftIcon"
                      class="w-3 h-3 text-slate-400 rotate-180 group-hover:text-blue-500 transition-colors flex-shrink-0" />
                    <span class="text-[14px] font-bold text-slate-700 truncate">TNF-α</span>
                  </div>
                  <div class="text-[12px] text-slate-400 pl-5 leading-tight truncate">(肿瘤坏死因子)</div>
                </div>


              </div>
            </div>
          </div>
        </div>

        <div
          class="lg:col-span-4 bg-[#f8fafc] rounded-[24px] p-6 shadow-sm border border-slate-200 flex flex-col relative overflow-hidden">

          <div class="relative z-10 mb-6">
            <h3 class="text-[16px] font-bold text-slate-900 tracking-tight">免疫系统</h3>
          </div>

          <div class="flex gap-3 mb-6">
            <div class="w-[120px] flex-shrink-0 flex flex-col pt-1">
              <div class="text-[13px] text-slate-500 font-medium leading-[1.3] mb-1.5 opacity-90">
                您的 %,<br>T 细胞 (总计)
              </div>
              <div class="flex items-start">
                <span class="text-[36px] font-bold text-slate-900 tracking-tighter leading-[0.9]">60-80</span>
                <span class="text-[10px] font-medium text-slate-400 mt-1 ml-0.5">%</span>
              </div>
            </div>

            <div class="flex-1 flex flex-col gap-2">
              <div
                class="flex justify-between items-center bg-white pl-3 pr-2 py-2.5 rounded-[10px] shadow-sm border border-slate-100">
                <span class="text-[13px] text-slate-600 font-bold truncate pr-1">CD4+ T 细胞 (辅助)</span>
                <div class="flex items-center gap-1 flex-shrink-0">
                  <span class="text-[14px] font-bold text-slate-900">30-60 <span
                      class="text-[12px] font-normal text-slate-400">%</span></span>
                  <component :is="HelpCircleIcon" class="w-3 h-3 text-slate-400" />
                </div>
              </div>

              <div
                class="flex justify-between items-center bg-white pl-3 pr-2 py-2.5 rounded-[10px] shadow-sm border border-slate-100">
                <span class="text-[13px] text-slate-600 font-bold truncate pr-1">CD8+ T 细胞 (毒性)</span>
                <div class="flex items-center gap-1 flex-shrink-0">
                  <span class="text-[14px] font-bold text-slate-900">20-40 <span
                      class="text-[12px] font-normal text-slate-400">%</span></span>
                  <component :is="HelpCircleIcon" class="w-3 h-3 text-slate-400" />
                </div>
              </div>

              <div
                class="flex justify-between items-center bg-white pl-3 pr-2 py-2.5 rounded-[10px] shadow-sm border border-slate-100">
                <span class="text-[13px] text-slate-600 font-bold truncate pr-1">B 细胞</span>
                <div class="flex items-center gap-1 flex-shrink-0">
                  <span class="text-[14px] font-bold text-slate-900">5-15 <span
                      class="text-[12px] font-normal text-slate-400">%</span></span>
                  <component :is="HelpCircleIcon" class="w-3 h-3 text-slate-400" />
                </div>
              </div>

              <div
                class="flex justify-between items-center bg-white pl-3 pr-2 py-2.5 rounded-[10px] shadow-sm border border-slate-100">
                <span class="text-[13px] text-slate-600 font-bold truncate pr-1">单核细胞</span>
                <div class="flex items-center gap-1 flex-shrink-0">
                  <span class="text-[14px] font-bold text-slate-900">2-10 <span
                      class="text-[12px] font-normal text-slate-400">%</span></span>
                  <component :is="HelpCircleIcon" class="w-3 h-3 text-slate-400" />
                </div>
              </div>
            </div>
          </div>

          <div class="mt-auto">
            <div class="flex justify-between items-center pl-1 pr-1 py-1">
              <div class="flex items-center gap-2.5">
                <div
                  class="w-[18px] h-[18px] rounded-full bg-blue-500 text-white text-[10px] flex items-center justify-center font-bold shadow-sm shadow-blue-500/20 pt-[1px]">
                  1</div>
                <span class="text-[13px] font-bold text-slate-700">CD4/CD8 T 细胞比率</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="text-[10px] text-slate-400 font-medium tracking-tight">待改善</span>
                <span class="text-[12px] font-bold text-slate-900">1.4</span>
                <div class="w-2 h-2 rounded-full border-[1.5px] border-orange-400 bg-transparent"></div>
                <component :is="HelpCircleIcon" class="w-3.5 h-3.5 text-slate-300" />
              </div>
            </div>

            <div class="h-[1px] bg-slate-200/100 my-2"></div>

            <div class="flex justify-between items-center pl-1 pr-1 py-1">
              <div class="flex items-center gap-2.5">
                <div
                  class="w-[18px] h-[18px] rounded-full bg-blue-500 text-white text-[10px] flex items-center justify-center font-bold shadow-sm shadow-blue-500/20 pt-[1px]">
                  2</div>
                <span class="text-[13px] font-bold text-slate-700">淋巴/单核细胞比率</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="text-[10px] text-slate-400 font-medium tracking-tight">正常</span>
                <span class="text-[12px] font-bold text-slate-900">3.7</span>
                <div class="w-2 h-2 rounded-full border-[1.5px] border-emerald-500 bg-transparent"></div>
                <component :is="HelpCircleIcon" class="w-3.5 h-3.5 text-slate-300" />
              </div>
            </div>
          </div>
        </div>

        <div
          class="lg:col-span-4 bg-[#f8fafc] rounded-[24px] p-6 shadow-sm border border-slate-200 flex flex-col relative overflow-hidden">

          <div class="relative z-10 mb-6">
            <h3 class="text-[16px] font-bold text-slate-900 mb-1 tracking-tight">炎症指标</h3>
            <div class="flex items-center gap-1.5">
              <span
                class="text-[14px] text-slate-500 font-medium border-b border-slate-300 border-dashed cursor-help pb-[1px]">
                DNAm CRP (DNA 甲基化 C-反应蛋白)
              </span>
              <component :is="HelpCircleIcon" class="w-3.5 h-3.5 text-slate-400" />
            </div>
          </div>

          <div class="grid grid-cols-12 gap-2 mb-6 relative z-10 items-end">
            <div class="col-span-3">
              <div class="bg-slate-200/50 inline-block px-1.5 py-[1px] rounded-[2px] mb-1">
                <span class="text-[9px] text-slate-500 font-bold uppercase tracking-widest">评分</span>
              </div>
              <div class="flex items-baseline gap-1">
                <span class="text-[32px] font-bold text-slate-900 leading-[0.9] tracking-tighter">3.2</span>
                <span class="text-[13px] font-medium text-slate-500">mg/L</span>
              </div>
            </div>
            <div class="col-span-3 pl-1">
              <div class="bg-slate-200/50 inline-block px-1.5 py-[1px] rounded-[2px] mb-1">
                <span class="text-[9px] text-slate-500 font-bold uppercase tracking-widest">百分位</span>
              </div>
              <div class="flex items-baseline gap-1">
                <span class="text-[32px] font-bold text-slate-900 leading-[0.9] tracking-tighter">75</span>
                <span class="text-[13px] font-medium text-slate-500">th</span>
              </div>
            </div>
            <div class="col-span-6 pb-0.5 pl-2">
              <div class="relative h-2 w-full bg-slate-200/80 rounded-full mb-1">
                <div
                  class="absolute inset-0 rounded-full bg-gradient-to-r from-[#4ade80] via-[#fbbf24] to-[#ef4444] opacity-90">
                </div>
                <div class="absolute top-[-3px] left-[75%] w-[2px] h-[14px] bg-slate-900 z-10 ring-1 ring-white/50">
                </div>
              </div>
              <div class="flex justify-between text-[8px] text-slate-400 font-mono w-full px-[1px]">
                <span>0</span><span>20</span><span>40</span><span>60</span><span>80</span><span>100</span>
              </div>
            </div>
          </div>

          <div
            class="bg-white rounded-[16px] p-3.5 border border-slate-100 shadow-[0_1px_2px_rgba(0,0,0,0.02)] text-[14px] text-slate-600 leading-[1.6] mb-6">
            这意味着评分高于 75% 的参考人群，表明存在
            <span
              class="font-bold text-slate-900 bg-[#fef08a] px-1 py-0.5 rounded-[3px] mx-0.5 box-decoration-clone">高于平均水平</span>
            的慢性炎症
          </div>

          <div class="flex justify-between items-center mb-4 px-1">
            <span class="text-[13px] font-bold text-slate-800">随时间变化</span>
            <div class="flex items-center gap-3">
              <span class="text-[13px] font-bold text-slate-900">2.5 <span
                  class="text-slate-400 font-normal text-[11px]">mg/L</span></span>
              <span
                class="text-emerald-700 bg-emerald-50 px-1.5 py-0.5 rounded text-[10px] font-bold flex items-center gap-0.5 border border-emerald-100/50">
                <span class="text-[10px]">↑</span> 14.2%
              </span>
            </div>
          </div>

          <ul class="space-y-2.5 px-1">
            <li class="flex gap-2.5 items-start">
              <svg width="8" height="8" viewBox="0 0 10 10" class="mt-[5px] flex-shrink-0 fill-blue-500">
                <path d="M1 2 L9 5 L1 8 Z" />
              </svg>
              <span class="text-[14px] text-slate-500 font-medium leading-[1.4]">
                提示心血管疾病和代谢综合征的风险增加。
                <component :is="HelpCircleIcon" class="w-3 h-3 text-slate-400 inline-block ml-1 mb-[2px]" />
              </span>
            </li>
            <li class="flex gap-2.5 items-start">
              <svg width="8" height="8" viewBox="0 0 10 10" class="mt-[5px] flex-shrink-0 fill-blue-500">
                <path d="M1 2 L9 5 L1 8 Z" />
              </svg>
              <span class="text-[14px] text-slate-500 font-medium leading-[1.4]">
                提示心血管疾病和代谢综合征的风险增加。
                <component :is="HelpCircleIcon" class="w-3 h-3 text-slate-400 inline-block ml-1 mb-[2px]" />
              </span>
            </li>
            <li class="flex gap-2.5 items-start">
              <svg width="8" height="8" viewBox="0 0 10 10" class="mt-[5px] flex-shrink-0 fill-blue-500">
                <path d="M1 2 L9 5 L1 8 Z" />
              </svg>
              <span class="text-[14px] text-slate-500 font-medium leading-[1.4]">
                疫苗效力降低。
                <component :is="HelpCircleIcon" class="w-3 h-3 text-slate-400 inline-block ml-1 mb-[2px]" />
              </span>
            </li>
          </ul>

          <button
            class="absolute bottom-5 right-5 w-[46px] h-[46px] rounded-full shadow-lg shadow-slate-900/10 group z-20 hover:scale-110 transition-transform duration-300">
            <div
              class="w-full h-full bg-[#0f172a] rounded-full flex items-center justify-center relative overflow-hidden border border-slate-700/50">
              <div class="absolute inset-0 bg-gradient-to-tr from-blue-500/30 to-purple-500/20 opacity-100"></div>
              <component :is="SparklesIcon" class="w-5 h-5 text-white relative z-10" />
            </div>
          </button>

        </div>
      </section>
      </div>

    </main>
  </div>
</template>

<style>
body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

.custom-scrollbar {
  -webkit-overflow-scrolling: touch;
  scrollbar-width: thin;
  scrollbar-color: #334155 transparent;
}

.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #334155;
  border-radius: 3px;
}

.scroll-indicator {
  bottom: 0;
}
</style>
