<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  Upload, FileText, Activity, Heart,
  Calendar, Search, User, Bell,
  Sun, Moon, Plus, ScanLine,
  FileImage, History, TrendingUp,
  AlertTriangle, Dna, Stethoscope,
  ChevronRight, ArrowUpRight, CheckCircle2
} from 'lucide-vue-next'

// --- 图标组件定义 ---
const DatabaseIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path></svg>` }
const MessageCircleIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path></svg>` }
const ActivityIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>` }

// --- 状态数据 ---
const isDarkMode = ref(true)
const trendChartRef = ref<HTMLElement | null>(null)
let trendChart: echarts.ECharts | null = null
const activeTab = ref<'bp' | 'glucose' | 'hr'>('bp') // blood pressure, glucose, heart rate
const timeRange = ref<'week' | 'month' | 'year'>('month')
const timeRanges = ['week', 'month', 'year'] as const

// 模拟 OCR 上传状态
const isDragging = ref(false)
const uploadStatus = ref<'idle' | 'scanning' | 'success'>('idle')
const lastUploadedFile = ref<string>('')

// 模拟健康数据
const healthMetrics = {
  bp: { current: '128/82', status: 'Normal', trend: 'stable' },
  glucose: { current: '5.6', unit: 'mmol/L', status: 'Normal', trend: 'down' },
  hr: { current: '72', unit: 'bpm', status: 'Optimal', trend: 'stable' }
}

// 模拟病历记录
const medicalRecords = ref([
  { id: 1, title: 'Annual Physical Exam', date: '2024-03-15', type: 'Report', tags: ['Blood Panel', 'Liver Function'], doctor: 'Dr. Wang' },
  { id: 2, title: 'Chest CT Scan', date: '2023-11-20', type: 'Imaging', tags: ['Radiology', 'Lungs'], doctor: 'Dr. Li' },
  { id: 3, title: 'Outpatient Prescription', date: '2023-09-05', type: 'Prescription', tags: ['Hypertension'], doctor: 'Dr. Zhang' },
])

// 模拟家族病史
const familyHistory = ref([
  { relation: 'Father', condition: 'Hypertension', risk: 'High', ageOnset: '55' },
  { relation: 'Mother', condition: 'Type 2 Diabetes', risk: 'Medium', ageOnset: '60' },
  { relation: 'Paternal GF', condition: 'Coronary Heart Disease', risk: 'High', ageOnset: '65' },
])

// --- ECharts 趋势图 ---
const initTrendChart = () => {
  if (!trendChartRef.value) return
  trendChart = echarts.init(trendChartRef.value)
  updateChartOption()
}

const updateChartOption = () => {
  if (!trendChart) return

  // 模拟不同维度的数据
  let xData = []
  let s1Data = []
  let s2Data = []
  const days = timeRange.value === 'week' ? 7 : (timeRange.value === 'month' ? 30 : 12)

  for(let i=1; i<=days; i++) {
    xData.push(timeRange.value === 'year' ? `${i}月` : `${i}日`)
    if (activeTab.value === 'bp') {
      s1Data.push(110 + Math.random() * 30) // 收缩压
      s2Data.push(70 + Math.random() * 15)  // 舒张压
    } else if (activeTab.value === 'glucose') {
      s1Data.push(4.5 + Math.random() * 2.5)
    } else {
      s1Data.push(60 + Math.random() * 40)
    }
  }

  const color = activeTab.value === 'bp' ? '#3b82f6' : (activeTab.value === 'glucose' ? '#10b981' : '#f43f5e')

  const option = {
    backgroundColor: 'transparent',
    grid: { top: 40, right: 20, bottom: 20, left: 40, containLabel: true },
    tooltip: {
      trigger: 'axis',
      backgroundColor: isDarkMode.value ? 'rgba(30, 41, 59, 0.9)' : 'rgba(255, 255, 255, 0.9)',
      borderColor: isDarkMode.value ? '#475569' : '#e2e8f0',
      textStyle: { color: isDarkMode.value ? '#f1f5f9' : '#1e293b' }
    },
    xAxis: {
      type: 'category',
      data: xData,
      axisLine: { lineStyle: { color: isDarkMode.value ? '#475569' : '#cbd5e1' } },
      axisLabel: { color: isDarkMode.value ? '#94a3b8' : '#64748b' }
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: isDarkMode.value ? '#334155' : '#e2e8f0', type: 'dashed' } },
      axisLabel: { color: isDarkMode.value ? '#94a3b8' : '#64748b' }
    },
    series: [
      {
        name: activeTab.value === 'bp' ? 'Systolic' : 'Value',
        type: 'line',
        smooth: true,
        symbol: 'none',
        lineStyle: { width: 3, color: color },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: color + '50' }, // hex + opacity
            { offset: 1, color: color + '00' }
          ])
        },
        data: s1Data
      },
      // 血压需要第二条线
      activeTab.value === 'bp' ? {
        name: 'Diastolic',
        type: 'line',
        smooth: true,
        symbol: 'none',
        lineStyle: { width: 3, color: '#8b5cf6' }, // 紫色
        data: s2Data
      } : null
    ].filter(Boolean)
  }
  trendChart.setOption(option)
}

const handleResize = () => trendChart?.resize()

// 模拟文件上传与 OCR
const handleDrop = (e: DragEvent) => {
  e.preventDefault()
  isDragging.value = false
  const files = e.dataTransfer?.files
  if (files && files[0]) {
    processFile(files[0])
  }
}

const processFile = (file: File) => {
  uploadStatus.value = 'scanning'
  lastUploadedFile.value = file.name

  // 模拟 PaddleOCR 解析过程
  setTimeout(() => {
    uploadStatus.value = 'success'
    // 模拟添加一条新记录
    medicalRecords.value.unshift({
      id: Date.now(),
      title: 'OCR: ' + file.name.split('.')[0],
      date: new Date().toISOString().split('T')[0],
      type: 'Lab Report',
      tags: ['Pending Review'],
      doctor: 'Auto-Extracted'
    })

    // 3秒后重置状态
    setTimeout(() => {
      uploadStatus.value = 'idle'
    }, 3000)
  }, 2000)
}

watch([isDarkMode, activeTab, timeRange], () => {
  nextTick(updateChartOption)
})

onMounted(() => {
  initTrendChart()
  window.addEventListener('resize', handleResize)
})
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
})
</script>

<template>
  <div
    class="min-h-screen w-full transition-colors duration-500 ease-in-out font-sans selection:bg-cyan-500/30 overflow-x-hidden flex flex-col"
    :class="isDarkMode ? 'bg-[#0b101b] text-slate-200' : 'bg-[#f0f4f8] text-slate-800'"
  >

    <!-- 背景光效 -->
    <div class="fixed inset-0 pointer-events-none overflow-hidden z-0">
      <div
        class="absolute top-[-20%] right-[10%] w-[800px] h-[600px] rounded-full blur-[140px] opacity-30 transition-colors duration-700"
        :class="isDarkMode ? 'bg-cyan-700/20' : 'bg-cyan-300/40'"
      ></div>
      <div
        class="absolute bottom-[-20%] left-[0%] w-[800px] h-[800px] rounded-full blur-[120px] opacity-30 transition-colors duration-700"
        :class="isDarkMode ? 'bg-blue-800/20' : 'bg-blue-300/40'"
      ></div>
    </div>

    <!-- 顶部导航栏 (复用) -->
    <header
      class="h-[64px] w-full flex-none relative z-50 backdrop-blur-xl border-b transition-colors duration-300"
      :class="isDarkMode ? 'bg-[#0b101b]/80 border-white/5' : 'bg-white/80 border-slate-200'"
    >
      <div class="h-full w-full max-w-[1920px] mx-auto px-6 flex items-center justify-between gap-4">
        <div class="flex items-center gap-4">
          <div class="flex items-center gap-3">
            <div
              class="w-8 h-8 rounded-full flex items-center justify-center shadow-lg transition-all"
              :class="isDarkMode ? 'bg-gradient-to-tr from-cyan-400 to-purple-500' : 'bg-gradient-to-tr from-blue-500 to-cyan-400'"
            >
              <Activity class="w-4 h-4 text-white" />
            </div>
            <div class="flex flex-col">
              <span class="text-[18px] font-bold tracking-tight leading-none whitespace-nowrap">智医链·全息健康助手</span>
              <span class="text-[10px] font-bold tracking-widest uppercase opacity-50 mt-0.5">个人健康档案</span>
            </div>
          </div>
        </div>
        <div class="flex-1"></div>
        <div class="flex items-center gap-3">
          <router-link to="/knowledge-base" class="text-sm font-medium opacity-70 hover:opacity-100 transition-opacity">知识库</router-link>
          <div class="h-6 w-[1px] bg-current opacity-20 mx-1"></div>
          <button @click="isDarkMode = !isDarkMode" class="w-9 h-9 rounded-full flex items-center justify-center border transition-all" :class="isDarkMode ? 'border-white/10 hover:bg-white/10' : 'border-slate-200 hover:bg-slate-100'">
            <Sun v-if="!isDarkMode" class="w-4 h-4" />
            <Moon v-else class="w-4 h-4" />
          </button>
          <button class="w-9 h-9 rounded-full flex items-center justify-center border overflow-hidden" :class="isDarkMode ? 'border-white/10 bg-slate-800' : 'border-slate-200 bg-white'">
            <User class="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>

    <!-- 主内容 -->
    <main class="flex-1 w-full max-w-[1920px] mx-auto px-6 md:px-8 py-8 relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-6 min-h-0">

      <!-- 左侧：家族病史 & 快捷指标 (3列) -->
      <div class="lg:col-span-3 flex flex-col gap-6">

        <!-- 家族病史卡片 -->
        <div
          class="flex-1 rounded-[24px] border backdrop-blur-xl p-6 flex flex-col relative overflow-hidden group transition-all duration-300"
          :class="isDarkMode ? 'bg-[#1e293b]/40 border-white/10 hover:border-blue-500/30' : 'bg-white/60 border-slate-200 shadow-lg shadow-blue-500/5'"
        >
          <div class="flex items-center gap-2 mb-6">
            <div class="p-2 rounded-lg" :class="isDarkMode ? 'bg-purple-500/20 text-purple-400' : 'bg-purple-100 text-purple-600'">
              <Dna class="w-5 h-5" />
            </div>
            <h2 class="text-lg font-bold">家族遗传图谱</h2>
          </div>

          <div class="flex-1 overflow-y-auto space-y-4">
            <div v-for="(item, idx) in familyHistory" :key="idx"
              class="p-4 rounded-xl border transition-colors relative"
              :class="isDarkMode ? 'bg-slate-800/50 border-white/5 hover:bg-slate-800' : 'bg-white border-slate-100 hover:border-blue-200'"
            >
              <div class="flex justify-between items-start mb-2">
                <span class="text-xs font-bold uppercase tracking-wider opacity-60">{{ item.relation }}</span>
                <span
                  class="px-2 py-0.5 text-[10px] font-bold rounded-full border"
                  :class="item.risk === 'High'
                    ? (isDarkMode ? 'bg-red-500/10 text-red-400 border-red-500/20' : 'bg-red-50 text-red-600 border-red-100')
                    : (isDarkMode ? 'bg-amber-500/10 text-amber-400 border-amber-500/20' : 'bg-amber-50 text-amber-600 border-amber-100')"
                >
                  {{ item.risk }} Risk
                </span>
              </div>
              <div class="font-bold text-sm mb-1">{{ item.condition }}</div>
              <div class="text-xs opacity-50">发病年龄: {{ item.ageOnset }}岁</div>
            </div>

            <button class="w-full py-3 rounded-xl border border-dashed flex items-center justify-center gap-2 text-sm opacity-60 hover:opacity-100 hover:bg-white/5 transition-all"
              :class="isDarkMode ? 'border-white/20' : 'border-slate-300'">
              <Plus class="w-4 h-4" /> 添加记录
            </button>
          </div>
        </div>

      </div>

      <!-- 中间：健康趋势分析 (6列) -->
      <div class="lg:col-span-6 flex flex-col gap-6">

        <!-- 核心指标卡片 -->
        <div class="grid grid-cols-3 gap-4">
          <!-- 血压 -->
          <div
            class="rounded-2xl p-5 border cursor-pointer transition-all relative overflow-hidden"
            :class="[
              activeTab === 'bp'
                ? (isDarkMode ? 'bg-blue-600 text-white border-blue-500 shadow-lg shadow-blue-500/20' : 'bg-blue-500 text-white border-blue-400 shadow-lg shadow-blue-500/30')
                : (isDarkMode ? 'bg-[#1e293b]/40 border-white/10 hover:bg-[#1e293b]/60' : 'bg-white border-slate-200 hover:bg-slate-50')
            ]"
            @click="activeTab = 'bp'"
          >
            <div class="flex justify-between items-start mb-2">
              <span class="text-xs font-bold uppercase opacity-70">血压</span>
              <Activity class="w-4 h-4 opacity-70" />
            </div>
            <div class="text-2xl font-bold font-mono tracking-tight">{{ healthMetrics.bp.current }}</div>
            <div class="text-xs mt-1 opacity-70">mmHg</div>
          </div>

          <!-- 血糖 -->
          <div
            class="rounded-2xl p-5 border cursor-pointer transition-all relative overflow-hidden"
            :class="[
              activeTab === 'glucose'
                ? (isDarkMode ? 'bg-emerald-600 text-white border-emerald-500 shadow-lg shadow-emerald-500/20' : 'bg-emerald-500 text-white border-emerald-400 shadow-lg shadow-emerald-500/30')
                : (isDarkMode ? 'bg-[#1e293b]/40 border-white/10 hover:bg-[#1e293b]/60' : 'bg-white border-slate-200 hover:bg-slate-50')
            ]"
            @click="activeTab = 'glucose'"
          >
            <div class="flex justify-between items-start mb-2">
              <span class="text-xs font-bold uppercase opacity-70">血糖</span>
              <TrendingUp class="w-4 h-4 opacity-70" />
            </div>
            <div class="text-2xl font-bold font-mono tracking-tight">{{ healthMetrics.glucose.current }}</div>
            <div class="text-xs mt-1 opacity-70">{{ healthMetrics.glucose.unit }}</div>
          </div>

          <!-- 心率 -->
          <div
            class="rounded-2xl p-5 border cursor-pointer transition-all relative overflow-hidden"
            :class="[
              activeTab === 'hr'
                ? (isDarkMode ? 'bg-rose-600 text-white border-rose-500 shadow-lg shadow-rose-500/20' : 'bg-rose-500 text-white border-rose-400 shadow-lg shadow-rose-500/30')
                : (isDarkMode ? 'bg-[#1e293b]/40 border-white/10 hover:bg-[#1e293b]/60' : 'bg-white border-slate-200 hover:bg-slate-50')
            ]"
            @click="activeTab = 'hr'"
          >
            <div class="flex justify-between items-start mb-2">
              <span class="text-xs font-bold uppercase opacity-70">心率</span>
              <Heart class="w-4 h-4 opacity-70" />
            </div>
            <div class="text-2xl font-bold font-mono tracking-tight">{{ healthMetrics.hr.current }}</div>
            <div class="text-xs mt-1 opacity-70">{{ healthMetrics.hr.unit }}</div>
          </div>
        </div>

        <!-- 趋势图表区 -->
        <div
          class="flex-1 rounded-[24px] border backdrop-blur-xl p-6 relative flex flex-col"
          :class="isDarkMode ? 'bg-[#1e293b]/40 border-white/10' : 'bg-white/60 border-slate-200 shadow-lg'"
        >
          <div class="flex justify-between items-center mb-6">
            <h2 class="text-lg font-bold flex items-center gap-2">
              <History class="w-5 h-5 text-blue-500" />
              趋势分析
            </h2>
            <div class="flex p-1 rounded-lg border" :class="isDarkMode ? 'bg-black/20 border-white/5' : 'bg-slate-100 border-slate-200'">
              <button
                v-for="range in timeRanges" :key="range"
                @click="timeRange = range"
                class="px-3 py-1 rounded-md text-xs font-bold capitalize transition-all"
                :class="timeRange === range
                  ? (isDarkMode ? 'bg-slate-700 text-white shadow' : 'bg-white text-blue-600 shadow')
                  : 'opacity-50 hover:opacity-100'"
              >
                {{ range === 'week' ? '周' : range === 'month' ? '月' : '年' }}
              </button>
            </div>
          </div>

          <div class="flex-1 relative min-h-[300px]">
            <div ref="trendChartRef" class="absolute inset-0 w-full h-full"></div>
          </div>
        </div>

      </div>

      <!-- 右侧：病历归档 & OCR (3列) -->
      <div class="lg:col-span-3 flex flex-col gap-6">

        <!-- OCR 上传区 (重点功能) -->
        <div
          class="h-[240px] rounded-[24px] border border-dashed relative flex flex-col items-center justify-center text-center p-6 transition-all duration-300 group overflow-hidden"
          :class="[
            isDragging
              ? (isDarkMode ? 'bg-blue-500/10 border-blue-400' : 'bg-blue-50 border-blue-500')
              : (isDarkMode ? 'bg-[#1e293b]/30 border-white/10 hover:bg-[#1e293b]/50 hover:border-blue-500/30' : 'bg-white/50 border-slate-300 hover:border-blue-400 hover:shadow-lg')
          ]"
          @dragover.prevent="isDragging = true"
          @dragleave.prevent="isDragging = false"
          @drop="handleDrop"
        >
          <!-- 背景扫描动画 -->
          <div v-if="uploadStatus === 'scanning'" class="absolute inset-0 bg-black/50 z-10 flex flex-col items-center justify-center backdrop-blur-sm">
             <div class="w-full h-1 bg-cyan-400 shadow-[0_0_15px_rgba(34,211,238,0.8)] absolute top-0 animate-scan"></div>
             <ScanLine class="w-10 h-10 text-cyan-400 animate-pulse mb-2" />
             <div class="text-cyan-400 font-bold text-sm tracking-widest">PADDLE OCR PROCESSING...</div>
          </div>

          <!-- 成功状态 -->
          <div v-if="uploadStatus === 'success'" class="absolute inset-0 bg-emerald-500/10 z-10 flex flex-col items-center justify-center backdrop-blur-sm">
             <CheckCircle2 class="w-12 h-12 text-emerald-500 mb-2 scale-110" />
             <div class="text-emerald-500 font-bold">归档完成</div>
             <div class="text-xs opacity-70 mt-1">已自动提取关键指标</div>
          </div>

          <div
            class="w-16 h-16 rounded-2xl flex items-center justify-center mb-4 transition-transform duration-300 group-hover:scale-110 shadow-lg relative z-0"
            :class="isDarkMode ? 'bg-gradient-to-br from-slate-700 to-slate-800 border border-white/5' : 'bg-white border border-slate-100'"
          >
            <Upload class="w-8 h-8" :class="isDarkMode ? 'text-blue-400' : 'text-blue-600'" />
          </div>
          <h3 class="text-base font-bold mb-1">电子病历归档</h3>
          <p class="text-xs opacity-50 leading-relaxed max-w-[200px]">
            拖拽上传检查报告/病历照片<br>
            <span class="text-blue-400">AI 自动识别文字归档</span>
          </p>
          <input type="file" class="absolute inset-0 opacity-0 cursor-pointer" @change="(e) => processFile((e.target as HTMLInputElement).files![0])" />
        </div>

        <!-- 历史病历列表 -->
        <div
          class="flex-1 rounded-[24px] border backdrop-blur-xl p-6 flex flex-col"
          :class="isDarkMode ? 'bg-[#1e293b]/40 border-white/10' : 'bg-white/60 border-slate-200'"
        >
          <h2 class="text-lg font-bold mb-4 flex items-center gap-2">
            <Stethoscope class="w-5 h-5 text-emerald-500" />
            最近归档
          </h2>

          <div class="flex-1 overflow-y-auto space-y-4 custom-scrollbar -mr-2 pr-2">
            <div v-for="record in medicalRecords" :key="record.id"
              class="relative pl-4 border-l-2 py-1 transition-all group hover:pl-5"
              :class="isDarkMode ? 'border-slate-700 hover:border-blue-500' : 'border-slate-200 hover:border-blue-400'"
            >
              <div class="absolute left-[-5px] top-1.5 w-2 h-2 rounded-full ring-4"
                :class="isDarkMode ? 'bg-slate-600 ring-[#0b101b] group-hover:bg-blue-500' : 'bg-slate-300 ring-[#f0f4f8] group-hover:bg-blue-400'"
              ></div>
              <div class="text-xs font-mono opacity-50 mb-0.5">{{ record.date }}</div>
              <div class="font-bold text-sm mb-1 truncate">{{ record.title }}</div>
              <div class="flex flex-wrap gap-1.5">
                <span v-for="tag in record.tags" :key="tag"
                  class="text-[10px] px-1.5 py-0.5 rounded border opacity-70"
                  :class="isDarkMode ? 'bg-slate-800 border-white/10' : 'bg-slate-100 border-slate-200'"
                >
                  {{ tag }}
                </span>
              </div>
              <button class="absolute right-0 top-1 p-1 opacity-0 group-hover:opacity-100 transition-opacity">
                <ArrowUpRight class="w-4 h-4 text-blue-500" />
              </button>
            </div>
          </div>
        </div>

      </div>

    </main>

  </div>
</template>

<style scoped>
@keyframes scan {
  0% { top: 0; opacity: 0; }
  10% { opacity: 1; }
  90% { opacity: 1; }
  100% { top: 100%; opacity: 0; }
}
.animate-scan {
  animation: scan 2s linear infinite;
}

.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(156, 163, 175, 0.2);
  border-radius: 4px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgba(156, 163, 175, 0.4);
}
</style>
