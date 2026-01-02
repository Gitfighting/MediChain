<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useWearableStore } from '../stores/wearableStore'
import * as echarts from 'echarts'
import {
  Activity, Heart, Moon, Droplets,
  Watch, Bluetooth, Battery, RefreshCw,
  TrendingUp, AlertTriangle, Download,
  Settings, ChevronRight, Smartphone,
  Loader2, Bell, User, Sun, Moon as MoonIcon,
  LayoutDashboard, LineChart, Cpu, Info
} from 'lucide-vue-next'

// --- Store & State ---
const store = useWearableStore()
const showDeviceModal = ref(false)
const chartRef = ref<HTMLElement | null>(null)
let myChart: echarts.ECharts | null = null
let dataInterval: any = null

// View State
const activeTab = ref<'dashboard' | 'monitor' | 'analysis' | 'device'>('dashboard')
const isDarkMode = ref(true)

// --- ECharts 配置 ---
const initChart = () => {
  if (!chartRef.value) return
  myChart = echarts.init(chartRef.value)

  const option = {
    backgroundColor: 'transparent',
    grid: { top: 30, right: 20, bottom: 20, left: 40 },
    tooltip: {
      trigger: 'axis',
      backgroundColor: isDarkMode.value ? 'rgba(15, 23, 42, 0.9)' : 'rgba(255, 255, 255, 0.9)',
      borderColor: isDarkMode.value ? '#334155' : '#e2e8f0',
      textStyle: { color: isDarkMode.value ? '#f1f5f9' : '#1e293b' }
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: [],
      axisLine: { lineStyle: { color: isDarkMode.value ? '#475569' : '#cbd5e1' } },
      axisLabel: { color: isDarkMode.value ? '#94a3b8' : '#64748b', fontSize: 10 }
    },
    yAxis: {
      type: 'value',
      min: 40,
      max: 140,
      splitLine: { lineStyle: { color: isDarkMode.value ? '#334155' : '#e2e8f0', type: 'dashed' } },
      axisLabel: { color: isDarkMode.value ? '#94a3b8' : '#64748b' }
    },
    series: [
      {
        name: 'Heart Rate',
        type: 'line',
        smooth: true,
        symbol: 'none',
        lineStyle: { width: 3, color: '#ef4444' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(239, 68, 68, 0.5)' },
            { offset: 1, color: 'rgba(239, 68, 68, 0.0)' }
          ])
        },
        data: [],
        markLine: {
          symbol: ['none', 'none'],
          data: [{ yAxis: 100, label: { formatter: 'Warning' }, lineStyle: { color: '#fbbf24' } }]
        }
      }
    ]
  }
  myChart.setOption(option)
}

// 实时更新图表
watch(() => store.heartRateHistory, (newVal) => {
  if (myChart && (activeTab.value === 'dashboard' || activeTab.value === 'monitor')) {
    myChart.setOption({
      xAxis: { data: newVal.map(i => i.time) },
      series: [{ data: newVal.map(i => i.value) }]
    })
  }
}, { deep: true })

// 切换 Tab 时重绘图表
watch(activeTab, async (newTab) => {
  if (newTab === 'dashboard' || newTab === 'monitor') {
    await nextTick()
    if (myChart) {
      myChart.resize()
    } else {
      initChart()
    }
  }
})

// 响应式
const handleResize = () => myChart?.resize()

// --- 交互逻辑 ---
const handleConnect = async (type: 'Apple' | 'Xiaomi' | 'Huawei') => {
  try {
    // 尝试 Web Bluetooth API (如果浏览器支持)
    if (navigator.bluetooth && type !== 'Apple') { // Apple Watch 通常不直接通过 Web Bluetooth 连接
      try {
        const device = await navigator.bluetooth.requestDevice({
          acceptAllDevices: true,
          optionalServices: ['heart_rate']
        })
        console.log('Bluetooth device selected:', device.name)
        // 这里仅作演示，实际连接流程较复杂
      } catch (e) {
        console.warn('Web Bluetooth connection failed or cancelled:', e)
      }
    }
  } catch (e) {
    console.log('Web Bluetooth not supported')
  }

  // 回退到 Store 模拟连接
  await store.connectDevice(type)
  showDeviceModal.value = false

  // 开始模拟数据流
  if (dataInterval) clearInterval(dataInterval)
  dataInterval = setInterval(() => {
    store.updateMetrics()
  }, 1000)
}

const handleDisconnect = () => {
  store.disconnectDevice()
  if (dataInterval) clearInterval(dataInterval)
  if (myChart) {
    myChart.setOption({ xAxis: { data: [] }, series: [{ data: [] }] })
  }
}

const exportData = () => {
  const csvContent = "data:text/csv;charset=utf-8,"
    + "Time,Heart Rate\n"
    + store.heartRateHistory.map(e => `${e.time},${e.value}`).join("\n")
  const encodedUri = encodeURI(csvContent)
  const link = document.createElement("a")
  link.setAttribute("href", encodedUri)
  link.setAttribute("download", "health_data.csv")
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  // 更新图表主题
  if (myChart) {
    myChart.dispose()
    myChart = null
    nextTick(() => initChart())
  }
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
  // 默认启动一个模拟流以便演示
  if (!store.device) {
    // handleConnect('Apple')
  }
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (dataInterval) clearInterval(dataInterval)
  myChart?.dispose()
})
</script>

<template>
  <div class="min-h-screen font-sans flex flex-col overflow-hidden transition-colors duration-300"
       :class="isDarkMode ? 'bg-[#0b101b] text-slate-200' : 'bg-slate-50 text-slate-800'">

    <!-- 背景光效 -->
    <div class="fixed top-0 left-0 w-[500px] h-[500px] rounded-full blur-[120px] pointer-events-none transition-colors duration-500"
         :class="isDarkMode ? 'bg-blue-600/10' : 'bg-blue-400/20'"></div>
    <div class="fixed bottom-0 right-0 w-[500px] h-[500px] rounded-full blur-[120px] pointer-events-none transition-colors duration-500"
         :class="isDarkMode ? 'bg-cyan-600/10' : 'bg-cyan-400/20'"></div>

    <!-- 顶部栏 -->
    <header class="h-16 flex-none backdrop-blur-md border-b relative z-20 flex items-center justify-between px-6 transition-colors duration-300"
            :class="isDarkMode ? 'bg-[#0b101b]/80 border-white/5' : 'bg-white/80 border-slate-200'">
      <div class="flex items-center gap-4">
        <router-link to="/" class="flex items-center gap-2 group">
           <div class="p-2 rounded-lg bg-gradient-to-tr from-cyan-400 to-blue-500 text-white shadow-lg shadow-blue-500/20">
             <Activity class="w-5 h-5" />
           </div>
           <div class="flex flex-col">
             <h1 class="font-bold text-lg leading-tight">Wearable Hub</h1>
             <span class="text-[10px] opacity-60 font-mono tracking-wider">SMART MED CHAIN</span>
           </div>
        </router-link>
        <router-link to="/" class="text-xs font-bold px-3 py-1.5 rounded-full border transition-colors"
          :class="isDarkMode ? 'text-slate-200 border-white/10 hover:bg-slate-800' : 'text-slate-700 border-slate-200 hover:bg-slate-100'">
          ← Back Home
        </router-link>
      </div>

      <!-- 中间 Tabs -->
      <nav class="hidden md:flex items-center p-1 rounded-xl border transition-colors"
           :class="isDarkMode ? 'bg-[#151b28] border-white/5' : 'bg-slate-100 border-slate-200'">
        <button
          v-for="tab in ['dashboard', 'monitor', 'analysis', 'device']"
          :key="tab"
          @click="activeTab = tab as any"
          class="px-4 py-1.5 rounded-lg text-xs font-bold transition-all capitalize flex items-center gap-2"
          :class="activeTab === tab
            ? (isDarkMode ? 'bg-slate-700 text-white shadow-sm' : 'bg-white text-blue-600 shadow-sm')
            : 'opacity-60 hover:opacity-100'"
        >
          <LayoutDashboard v-if="tab === 'dashboard'" class="w-3.5 h-3.5" />
          <Activity v-if="tab === 'monitor'" class="w-3.5 h-3.5" />
          <LineChart v-if="tab === 'analysis'" class="w-3.5 h-3.5" />
          <Watch v-if="tab === 'device'" class="w-3.5 h-3.5" />
          {{ tab }}
        </button>
      </nav>

      <div class="flex items-center gap-3">
        <button @click="toggleTheme" class="w-9 h-9 rounded-full flex items-center justify-center border transition-colors"
          :class="isDarkMode ? 'bg-slate-800 border-white/10 hover:bg-slate-700' : 'bg-white border-slate-200 hover:bg-slate-50'">
          <Sun v-if="!isDarkMode" class="w-4 h-4 text-orange-500" />
          <MoonIcon v-else class="w-4 h-4 text-blue-400" />
        </button>
        <button @click="exportData" class="flex items-center gap-2 px-3 py-1.5 rounded-full border transition-all text-xs font-bold"
          :class="isDarkMode ? 'bg-slate-800 border-white/10 hover:bg-slate-700' : 'bg-white border-slate-200 hover:bg-slate-50'">
          <Download class="w-3.5 h-3.5" /> Export
        </button>
        <button @click="showDeviceModal = true" class="flex items-center gap-2 px-3 py-1.5 bg-blue-600 hover:bg-blue-500 rounded-full text-white shadow-lg shadow-blue-500/30 transition-all text-xs font-bold">
          <Watch class="w-3.5 h-3.5" />
          {{ store.device ? 'Connected' : 'Connect' }}
        </button>
      </div>
    </header>

    <main class="flex-1 overflow-y-auto p-6 relative z-10 custom-scrollbar">
      <div class="max-w-7xl mx-auto">

        <!-- 异常预警横幅 -->
        <transition name="slide-fade">
          <div v-if="store.alerts.length > 0" class="mb-6 flex gap-4 overflow-x-auto">
            <div v-for="(alert, idx) in store.alerts" :key="idx"
              class="flex items-center gap-2 px-4 py-3 rounded-xl border animate-pulse shadow-lg"
              :class="alert.type === 'danger'
                ? 'bg-red-500/10 border-red-500/30 text-red-500'
                : 'bg-amber-500/10 border-amber-500/30 text-amber-500'"
            >
              <AlertTriangle class="w-5 h-5" />
              <span class="font-bold text-sm">{{ alert.msg }} - Please check immediately</span>
            </div>
          </div>
        </transition>

        <!-- DASHBOARD TAB -->
        <div v-if="activeTab === 'dashboard'" class="grid grid-cols-1 lg:grid-cols-12 gap-6">

          <!-- 左侧：核心指标 -->
          <div class="lg:col-span-3 flex flex-col gap-6">
            <!-- 设备卡片 -->
            <div class="backdrop-blur-xl border rounded-3xl p-6 relative overflow-hidden transition-all"
                 :class="isDarkMode ? 'bg-slate-800/50 border-white/5' : 'bg-white/60 border-slate-200 shadow-sm'">
              <div class="flex justify-between items-start mb-4">
                <div class="p-3 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl shadow-lg">
                  <Watch class="w-6 h-6 text-white" />
                </div>
                <div v-if="store.device" class="flex items-center gap-1.5 text-xs font-mono text-emerald-500 bg-emerald-500/10 px-2 py-1 rounded-full border border-emerald-500/20">
                  <Bluetooth class="w-3 h-3" /> Connected
                </div>
                <div v-else class="flex items-center gap-1.5 text-xs font-mono text-slate-400 bg-slate-500/10 px-2 py-1 rounded-full border border-slate-500/20">
                  Disconnected
                </div>
              </div>

              <div v-if="store.device">
                <h3 class="text-lg font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">{{ store.device.name }}</h3>
                <p class="text-xs text-slate-400 mb-4">ID: {{ store.device.id }}</p>
                <div class="flex items-center gap-2 text-sm text-slate-400">
                  <Battery class="w-4 h-4 text-emerald-500" />
                  <span>Battery {{ store.device.batteryLevel }}%</span>
                </div>
              </div>
              <div v-else class="text-center py-4">
                <p class="text-sm text-slate-400">No device connected</p>
                <button @click="showDeviceModal = true" class="mt-2 text-xs text-blue-500 hover:underline">Connect Now</button>
              </div>
            </div>

            <!-- 水分 & 久坐 -->
            <div class="grid grid-cols-2 gap-4">
              <div class="backdrop-blur-xl border rounded-3xl p-5 flex flex-col items-center justify-center text-center transition-all hover:scale-[1.02]"
                   :class="isDarkMode ? 'bg-slate-800/50 border-white/5 hover:bg-slate-800/70' : 'bg-white/60 border-slate-200 shadow-sm hover:shadow-md'">
                <Droplets class="w-6 h-6 text-cyan-400 mb-2" />
                <div class="text-xl font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">{{ store.metrics.waterIntake }}</div>
                <div class="text-xs text-slate-500">ml Water</div>
              </div>
              <div class="backdrop-blur-xl border rounded-3xl p-5 flex flex-col items-center justify-center text-center transition-all hover:scale-[1.02]"
                   :class="isDarkMode ? 'bg-slate-800/50 border-white/5 hover:bg-slate-800/70' : 'bg-white/60 border-slate-200 shadow-sm hover:shadow-md'">
                <Activity class="w-6 h-6 text-orange-400 mb-2" />
                <div class="text-xl font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">{{ store.metrics.standHours }}</div>
                <div class="text-xs text-slate-500">hr Stand</div>
              </div>
            </div>

            <!-- 睡眠 -->
            <div class="backdrop-blur-xl border rounded-3xl p-6 transition-all"
                 :class="isDarkMode ? 'bg-slate-800/50 border-white/5' : 'bg-white/60 border-slate-200 shadow-sm'">
              <div class="flex items-center gap-2 mb-4">
                <Moon class="w-5 h-5 text-indigo-500" />
                <span class="font-bold" :class="isDarkMode ? 'text-slate-200' : 'text-slate-800'">Sleep Analysis</span>
              </div>
              <div class="flex items-end gap-2 mb-2">
                <span class="text-3xl font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">{{ store.metrics.sleepDuration }}</span>
                <span class="text-sm text-slate-400 mb-1">hours</span>
              </div>
              <div class="w-full h-2 bg-slate-200/20 rounded-full overflow-hidden flex">
                <div class="h-full bg-indigo-500 w-[40%]" title="Deep"></div>
                <div class="h-full bg-indigo-300 w-[30%]" title="Light"></div>
                <div class="h-full bg-slate-400 w-[30%]" title="REM"></div>
              </div>
              <div class="flex justify-between mt-2 text-[10px] text-slate-500">
                <span class="flex items-center gap-1"><div class="w-1.5 h-1.5 rounded-full bg-indigo-500"></div> Deep 40%</span>
                <span class="flex items-center gap-1"><div class="w-1.5 h-1.5 rounded-full bg-indigo-300"></div> Light 30%</span>
              </div>
            </div>
          </div>

          <!-- 中间：实时图表 -->
          <div class="lg:col-span-6 flex flex-col gap-6">
            <div class="backdrop-blur-xl border rounded-3xl p-6 h-[400px] flex flex-col relative transition-all"
                 :class="isDarkMode ? 'bg-slate-800/50 border-white/5' : 'bg-white/60 border-slate-200 shadow-sm'">
              <div class="flex justify-between items-center mb-4">
                <div class="flex items-center gap-3">
                  <div class="p-2 bg-red-500/10 rounded-lg text-red-500 animate-pulse">
                    <Heart class="w-5 h-5 fill-current" />
                  </div>
                  <div>
                    <h2 class="font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">Live Heart Rate</h2>
                    <div class="flex items-center gap-2">
                      <span class="text-xs text-slate-400">Real-time Data</span>
                      <span class="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse"></span>
                    </div>
                  </div>
                </div>
                <div class="text-right">
                  <div class="text-3xl font-bold font-mono" :class="isDarkMode ? 'text-white' : 'text-slate-900'">{{ store.metrics.heartRate }}</div>
                  <div class="text-xs text-slate-400">BPM</div>
                </div>
              </div>
              <div ref="chartRef" class="flex-1 w-full min-h-0"></div>
            </div>

            <div class="grid grid-cols-2 gap-6 h-full">
              <!-- 血压 -->
              <div class="backdrop-blur-xl border rounded-3xl p-6 relative overflow-hidden group transition-all"
                   :class="isDarkMode ? 'bg-slate-800/50 border-white/5' : 'bg-white/60 border-slate-200 shadow-sm'">
                <div class="absolute right-0 top-0 p-3 opacity-10 group-hover:opacity-20 transition-opacity">
                  <Activity class="w-24 h-24 text-blue-400" />
                </div>
                <h3 class="text-slate-400 text-sm font-bold uppercase tracking-wider mb-4">Blood Pressure</h3>
                <div class="flex items-baseline gap-1 mb-2">
                  <span class="text-3xl font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">{{ store.metrics.bpSystolic }}</span>
                  <span class="text-xl text-slate-400">/{{ store.metrics.bpDiastolic }}</span>
                  <span class="text-xs text-slate-500 ml-1">mmHg</span>
                </div>
                <div class="w-full bg-slate-200/20 h-1.5 rounded-full mt-2 overflow-hidden">
                  <div class="h-full bg-gradient-to-r from-green-400 to-yellow-400 w-[70%]"></div>
                </div>
                <p class="text-xs text-slate-400 mt-2">Normal: 90-120 / 60-80</p>
              </div>

              <!-- 血氧 -->
              <div class="backdrop-blur-xl border rounded-3xl p-6 relative overflow-hidden group transition-all"
                   :class="isDarkMode ? 'bg-slate-800/50 border-white/5' : 'bg-white/60 border-slate-200 shadow-sm'">
                <div class="absolute right-0 top-0 p-3 opacity-10 group-hover:opacity-20 transition-opacity">
                  <TrendingUp class="w-24 h-24 text-emerald-400" />
                </div>
                <h3 class="text-slate-400 text-sm font-bold uppercase tracking-wider mb-4">SpO2</h3>
                <div class="flex items-baseline gap-1 mb-2">
                  <span class="text-3xl font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">{{ store.metrics.spO2 }}</span>
                  <span class="text-xs text-slate-500 ml-1">%</span>
                </div>
                 <div class="w-full bg-slate-200/20 h-1.5 rounded-full mt-2 overflow-hidden">
                  <div class="h-full bg-emerald-500" :style="`width: ${store.metrics.spO2}%`"></div>
                </div>
                <p class="text-xs text-slate-400 mt-2">Healthy: > 95%</p>
              </div>
            </div>
          </div>

          <!-- 右侧：活动 -->
          <div class="lg:col-span-3 flex flex-col gap-6">
            <div class="bg-gradient-to-br from-orange-500 to-pink-600 rounded-3xl p-6 text-white shadow-lg shadow-orange-500/20 relative overflow-hidden">
              <div class="relative z-10">
                 <div class="flex items-center justify-between mb-4">
                   <span class="font-bold opacity-80">Daily Steps</span>
                   <div class="p-1 bg-white/20 rounded-lg">
                     <RefreshCw class="w-4 h-4" />
                   </div>
                 </div>
                 <div class="text-4xl font-bold mb-1">{{ store.metrics.steps.toLocaleString() }}</div>
                 <div class="text-sm opacity-80 mb-6">Goal: 10,000</div>

                 <div class="flex items-center gap-4">
                   <div>
                     <div class="text-xs opacity-70">Calories</div>
                     <div class="font-bold">{{ store.metrics.calories }} kcal</div>
                   </div>
                   <div class="h-8 w-[1px] bg-white/30"></div>
                   <div>
                     <div class="text-xs opacity-70">Distance</div>
                     <div class="font-bold">5.2 km</div>
                   </div>
                 </div>
              </div>
              <div class="absolute -right-10 -bottom-10 w-40 h-40 border-[20px] border-white/10 rounded-full"></div>
            </div>

            <div class="backdrop-blur-xl border rounded-3xl p-6 flex-1"
                 :class="isDarkMode ? 'bg-slate-800/50 border-white/5' : 'bg-white/60 border-slate-200 shadow-sm'">
              <h3 class="font-bold mb-4" :class="isDarkMode ? 'text-white' : 'text-slate-900'">Recent Activity</h3>
              <div class="space-y-4">
                <div v-for="i in 4" :key="i" class="flex items-center gap-3 p-3 rounded-xl transition-colors cursor-pointer group"
                     :class="isDarkMode ? 'hover:bg-slate-700/50' : 'hover:bg-slate-100'">
                  <div class="w-10 h-10 rounded-full flex items-center justify-center transition-colors"
                       :class="isDarkMode ? 'bg-slate-700 text-slate-300 group-hover:bg-blue-600 group-hover:text-white' : 'bg-slate-100 text-slate-500 group-hover:bg-blue-500 group-hover:text-white'">
                    <Activity class="w-5 h-5" />
                  </div>
                  <div class="flex-1">
                    <div class="text-sm font-bold" :class="isDarkMode ? 'text-slate-200' : 'text-slate-800'">Running</div>
                    <div class="text-xs text-slate-500">Yesterday 18:30</div>
                  </div>
                  <div class="text-xs font-bold text-emerald-500">+320 kcal</div>
                  <ChevronRight class="w-4 h-4 text-slate-500" />
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- OTHER TABS PLACEHOLDER -->
        <div v-else class="flex flex-col items-center justify-center h-[600px] text-slate-500">
           <div v-if="activeTab === 'monitor'" class="w-full h-full">
             <!-- 复用 Monitor 视图 -->
              <div class="bg-slate-800/50 backdrop-blur-xl border border-white/5 rounded-3xl p-6 h-full flex flex-col relative">
                 <h2 class="text-xl font-bold text-white mb-4">Detailed Health Monitor</h2>
                 <div ref="chartRef" class="flex-1 w-full min-h-0"></div>
              </div>
           </div>
           <div v-else class="text-center">
             <Info class="w-12 h-12 mx-auto mb-4 opacity-50" />
             <h3 class="text-xl font-bold mb-2">Module Under Development</h3>
             <p>The {{ activeTab }} module is coming soon in the next update.</p>
           </div>
        </div>

      </div>
    </main>

    <!-- 设备连接弹窗 -->
    <div v-if="showDeviceModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div class="w-full max-w-md rounded-3xl border shadow-2xl p-6"
           :class="isDarkMode ? 'bg-[#1e293b] border-slate-700' : 'bg-white border-slate-200'">
        <h2 class="text-xl font-bold mb-4" :class="isDarkMode ? 'text-white' : 'text-slate-900'">Select Device</h2>
        <div class="space-y-3">
          <button @click="handleConnect('Apple')" class="w-full flex items-center gap-4 p-4 rounded-xl border transition-all group"
                  :class="isDarkMode ? 'bg-slate-800 hover:bg-slate-700 border-slate-700 hover:border-blue-500' : 'bg-slate-50 hover:bg-white border-slate-200 hover:border-blue-500 hover:shadow-md'">
            <div class="w-10 h-10 bg-white text-black rounded-full flex items-center justify-center border">
              <Watch class="w-6 h-6" />
            </div>
            <div class="text-left flex-1">
              <div class="font-bold group-hover:text-blue-500" :class="isDarkMode ? 'text-slate-200' : 'text-slate-800'">Apple Watch</div>
              <div class="text-xs text-slate-500">Series 6/7/8/Ultra</div>
            </div>
            <div v-if="store.isScanning" class="text-blue-500">
               <Loader2 class="w-5 h-5 animate-spin" />
            </div>
            <ChevronRight v-else class="w-5 h-5 text-slate-500" />
          </button>

          <button @click="handleConnect('Xiaomi')" class="w-full flex items-center gap-4 p-4 rounded-xl border transition-all group"
                  :class="isDarkMode ? 'bg-slate-800 hover:bg-slate-700 border-slate-700 hover:border-orange-500' : 'bg-slate-50 hover:bg-white border-slate-200 hover:border-orange-500 hover:shadow-md'">
            <div class="w-10 h-10 bg-orange-500 text-white rounded-full flex items-center justify-center">
              <Smartphone class="w-6 h-6" />
            </div>
            <div class="text-left flex-1">
              <div class="font-bold group-hover:text-orange-500" :class="isDarkMode ? 'text-slate-200' : 'text-slate-800'">Xiaomi Band</div>
              <div class="text-xs text-slate-500">Mi Band 7/8/Pro</div>
            </div>
            <ChevronRight class="w-5 h-5 text-slate-500" />
          </button>

           <button @click="handleConnect('Huawei')" class="w-full flex items-center gap-4 p-4 rounded-xl border transition-all group"
                  :class="isDarkMode ? 'bg-slate-800 hover:bg-slate-700 border-slate-700 hover:border-red-500' : 'bg-slate-50 hover:bg-white border-slate-200 hover:border-red-500 hover:shadow-md'">
            <div class="w-10 h-10 bg-red-600 text-white rounded-full flex items-center justify-center">
              <Activity class="w-6 h-6" />
            </div>
            <div class="text-left flex-1">
              <div class="font-bold group-hover:text-red-500" :class="isDarkMode ? 'text-slate-200' : 'text-slate-800'">Huawei GT</div>
              <div class="text-xs text-slate-500">Watch GT 3/4/Pro</div>
            </div>
            <ChevronRight class="w-5 h-5 text-slate-500" />
          </button>
        </div>
        <button @click="showDeviceModal = false" class="mt-6 w-full py-3 rounded-xl transition-colors font-bold"
                :class="isDarkMode ? 'text-slate-400 hover:bg-slate-800' : 'text-slate-500 hover:bg-slate-100'">Cancel</button>
      </div>
    </div>

  </div>
</template>

<style scoped>
.slide-fade-enter-active {
  transition: all 0.3s ease-out;
}
.slide-fade-leave-active {
  transition: all 0.3s cubic-bezier(1, 0.5, 0.8, 1);
}
.slide-fade-enter-from,
.slide-fade-leave-to {
  transform: translateY(-20px);
  opacity: 0;
}

/* Custom Scrollbar */
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(148, 163, 184, 0.2);
  border-radius: 10px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgba(148, 163, 184, 0.4);
}
</style>
