<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick } from 'vue';
import { useRouter } from 'vue-router';
import * as echarts from 'echarts';
import {
  LayoutDashboard, FileText, Pill, Users, FileBarChart, Star,
  Share2, MoreVertical, Activity, Music, ShoppingCart, Bell,
  Settings, Mic, Video, Phone, Home
} from 'lucide-vue-next';

const router = useRouter();

const goHome = () => {
  router.push('/');
};

// --- Types ---
interface MenuItem {
  name: string;
  icon: any;
  active: boolean;
}

interface Contact {
  name: string;
  type: 'emergency' | 'person';
  image?: string;
}

interface AudioTherapy {
  name: string;
  val: number;
  color: string;
  time: string;
}

// --- Refs for Chart DOM elements ---
const barChartRef = ref<HTMLElement | null>(null);
const lineChartRef = ref<HTMLElement | null>(null);
const radarChartRef = ref<HTMLElement | null>(null);
const pieChartRef = ref<HTMLElement | null>(null);

// --- Chart Instances ---
let charts: echarts.ECharts[] = [];

// --- Data & Config ---
const menuItems: MenuItem[] = [
  { name: '仪表盘', icon: LayoutDashboard, active: true },
  { name: '护理计划', icon: FileText, active: false },
  { name: '药房', icon: Pill, active: false },
  { name: '社区', icon: Users, active: false },
];

const contacts: Contact[] = [
  { name: '911', type: 'emergency' },
  { name: 'Sarah', image: 'https://i.pravatar.cc/150?u=sarah', type: 'person' },
  { name: 'Dr. Johnes', image: 'https://i.pravatar.cc/150?u=john', type: 'person' },
];

const audioTherapy: AudioTherapy[] = [
  { name: 'Delta (0.5-4Hz)', val: 60, color: 'bg-emerald-400', time: '54m' },
  { name: 'Alpha (8-12 Hz)', val: 45, color: 'bg-blue-500', time: '43m' },
  { name: 'Beta (12-30 Hz)', val: 10, color: 'bg-purple-500', time: '8m' },
];

// --- ECharts Initialization Functions ---

// 1. Main Bar Chart (Relaxation)
const initBarChart = () => {
  if (!barChartRef.value) return;
  const chart = echarts.init(barChartRef.value);

  // 生成模拟数据
  const data = Array.from({ length: 30 }, () => Math.floor(Math.random() * 40) + 30);
  const activeIndex = 14; // 模拟高亮的那一根

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(30, 41, 59, 0.9)', // Tailwind slate-800
      borderColor: 'rgba(255,255,255,0.1)',
      borderRadius: 12,
      padding: 12,
      textStyle: { color: '#fff' },
      // 自定义 Tooltip 内容以完全还原设计稿的 "Glass Card"
      formatter: (params: any) => {
        const val = params[0].value;
        return `
          <div style="width: 140px; font-family: sans-serif;">
            <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
              <span style="color:#94a3b8; font-size:12px;">Relaxation Index</span>
              <span style="color:#4ade80; font-size:12px; font-weight:bold;">15% ▲</span>
            </div>
            <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
              <span style="color:#94a3b8; font-size:12px;">Date :</span>
              <span style="color:#fff; font-size:12px;">26 March</span>
            </div>
            <div style="display:flex; justify-content:space-between;">
              <span style="color:#94a3b8; font-size:12px;">Score :</span>
              <span style="color:#fff; font-size:12px; font-weight:bold;">${val}%</span>
            </div>
          </div>
        `;
      }
    },
    grid: { left: 0, right: 0, top: 10, bottom: 0, containLabel: false },
    xAxis: {
      type: 'category',
      data: data.map((_, i) => i),
      show: false, // 隐藏X轴
    },
    yAxis: {
      type: 'value',
      show: false, // 隐藏Y轴
      max: 100
    },
    series: [
      {
        type: 'bar',
        data: data.map((val, index) => ({
          value: val,
          // 单独设置高亮柱子的样式
          itemStyle: {
            color: index === activeIndex ? '#3b82f6' : 'rgba(255,255,255,0.1)',
            shadowBlur: index === activeIndex ? 20 : 0,
            shadowColor: index === activeIndex ? 'rgba(59, 130, 246, 0.5)' : 'transparent'
          }
        })),
        barWidth: '20%',
        itemStyle: {
          borderRadius: [50, 50, 50, 50] // 全圆角
        },
        emphasis: {
          itemStyle: { color: '#3b82f6' }
        }
      }
    ]
  };
  chart.setOption(option);
  charts.push(chart);

  // 默认显示 tooltip 在高亮柱子上 (模拟图中的效果)
  chart.dispatchAction({
    type: 'showTip',
    seriesIndex: 0,
    dataIndex: activeIndex
  });
};

// 2. Line Chart (Relaxation vs Mood)
const initLineChart = () => {
  if (!lineChartRef.value) return;
  const chart = echarts.init(lineChartRef.value);
  const option = {
    backgroundColor: 'transparent',
    grid: { left: -10, right: -10, top: 10, bottom: 20, containLabel: false },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: '#64748b', fontSize: 10, interval: 0 }
    },
    yAxis: { type: 'value', splitLine: { show: false } }, // 隐藏网格线
    series: [
      {
        name: 'Relaxation',
        data: [40, 60, 30, 70, 50, 65, 80],
        type: 'line',
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 3, color: '#3b82f6' } // Blue
      },
      {
        name: 'Mood',
        data: [20, 30, 25, 40, 35, 50, 55],
        type: 'line',
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 3, color: '#10b981' } // Green
      }
    ]
  };
  chart.setOption(option);
  charts.push(chart);
};

// 3. Radar Chart (Distribution)
const initRadarChart = () => {
  if (!radarChartRef.value) return;
  const chart = echarts.init(radarChartRef.value);
  const option = {
    backgroundColor: 'transparent',
    radar: {
      indicator: [
        { name: 'Napping', max: 100 },
        { name: 'Meditation', max: 100 },
        { name: 'Watch TV', max: 100 },
        { name: 'Walking', max: 100 },
        { name: 'Music', max: 100 },
        { name: 'Reading', max: 100 }
      ],
      radius: '65%',
      splitNumber: 2,
      axisName: { color: '#94a3b8', fontSize: 10 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
      splitArea: { show: false },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    series: [
      {
        type: 'radar',
        data: [
          {
            value: [80, 90, 30, 50, 85, 60],
            name: 'Distribution',
            itemStyle: { color: '#3b82f6' },
            areaStyle: { color: 'rgba(59, 130, 246, 0.3)' }, // 半透明填充
            symbol: 'none'
          }
        ]
      }
    ]
  };
  chart.setOption(option);
  charts.push(chart);
};

// 4. Pie Chart (Best Time)
const initPieChart = () => {
  if (!pieChartRef.value) return;
  const chart = echarts.init(pieChartRef.value);
  const option = {
    backgroundColor: 'transparent',
    series: [
      {
        type: 'pie',
        radius: ['60%', '85%'], // 环形
        avoidLabelOverlap: false,
        label: { show: false },
        emphasis: { scale: false },
        labelLine: { show: false },
        data: [
          { value: 58, itemStyle: { color: '#10b981' } }, // Afternoon (Green)
          { value: 42, itemStyle: { color: '#ec4899' } }, // Evening (Pink)
          { value: 29, itemStyle: { color: '#3b82f6' } }, // Morning (Blue)
        ]
      }
    ]
  };
  chart.setOption(option);
  charts.push(chart);
};

const handleResize = () => {
  charts.forEach(c => c.resize());
};

// --- Lifecycle ---
onMounted(async () => {
  await nextTick();
  initBarChart();
  initLineChart();
  initRadarChart();
  initPieChart();

  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  charts.forEach(c => c.dispose());
});

</script>

<template>
  <div class="min-h-screen bg-[#0f172a] text-white font-sans flex items-center justify-center p-4 sm:p-6 overflow-hidden relative">

    <div class="absolute top-0 left-0 w-[600px] h-[600px] bg-blue-600/20 rounded-full blur-[120px] pointer-events-none"></div>
    <div class="absolute bottom-0 right-0 w-[600px] h-[600px] bg-indigo-600/20 rounded-full blur-[120px] pointer-events-none"></div>

    <div class="w-full max-w-[1500px] h-[90vh] bg-white/5 backdrop-blur-2xl border border-white/10 rounded-[40px] shadow-2xl overflow-hidden flex relative z-10">

      <aside class="w-64 flex-shrink-0 flex flex-col border-r border-white/5 p-6">
        <div class="flex items-center gap-3 mb-10 px-2">
          <div class="w-8 h-8 rounded-full bg-gradient-to-br from-blue-400 to-cyan-300 flex items-center justify-center shadow-lg shadow-blue-500/30">
            <div class="w-2.5 h-2.5 bg-white rounded-full"></div>
          </div>
          <span class="text-xl font-semibold tracking-wide">SerenIQ</span>
        </div>

        <!-- 返回主页按钮 -->
        <button
          @click="goHome"
          class="mb-6 flex items-center gap-3 px-4 py-3 rounded-2xl transition-all duration-300 group bg-gradient-to-r from-cyan-500/10 to-blue-500/10 hover:from-cyan-500/20 hover:to-blue-500/20 border border-cyan-500/30 hover:border-cyan-400/50 text-cyan-400 hover:text-cyan-300 shadow-lg hover:shadow-cyan-500/20"
        >
          <Home class="w-5 h-5 transition-transform group-hover:scale-110" />
          <span class="text-sm font-medium">返回主页</span>
        </button>

        <nav class="flex-1 space-y-8 overflow-y-auto no-scrollbar">
          <div>
            <h3 class="text-[10px] font-bold text-gray-500 uppercase tracking-widest mb-4 px-2">主菜单</h3>
            <ul class="space-y-2">
              <li v-for="item in menuItems" :key="item.name">
                <a href="#" :class="['flex items-center gap-3 px-4 py-3 rounded-2xl transition-all duration-300 group', item.active ? 'bg-blue-600 shadow-lg shadow-blue-900/50 text-white' : 'text-gray-400 hover:bg-white/5 hover:text-white']">
                  <component :is="item.icon" class="w-5 h-5 transition-transform group-hover:scale-110" />
                  <span class="text-sm font-medium">{{ item.name }}</span>
                </a>
              </li>
            </ul>
          </div>

          <div class="bg-blue-600/10 border border-blue-500/20 rounded-2xl p-4 flex items-center justify-between cursor-pointer hover:bg-blue-600/20 transition">
             <div class="flex items-center gap-2 text-blue-400">
               <Users class="w-4 h-4" />
               <span class="text-xs font-medium">邀请成员</span>
             </div>
             <span class="bg-blue-500 text-white text-[10px] font-bold w-5 h-5 flex items-center justify-center rounded-full">2</span>
          </div>
        </nav>

        <div class="mt-6">
           <h3 class="text-[10px] font-bold text-gray-500 uppercase tracking-widest mb-3 px-2">紧急联系</h3>
           <div class="space-y-2">
             <div v-for="(c, i) in contacts" :key="i" class="flex items-center justify-between p-2 rounded-xl hover:bg-white/5 transition border border-transparent hover:border-white/5">
                <div class="flex items-center gap-3">
                   <div class="w-8 h-8 rounded-full overflow-hidden bg-gray-700 flex items-center justify-center ring-2 ring-white/10">
                      <span v-if="c.type === 'emergency'" class="text-[10px] font-bold text-red-400">SOS</span>
                      <img v-else :src="c.image" class="w-full h-full object-cover" />
                   </div>
                   <span class="text-xs text-gray-300">{{ c.name }}</span>
                </div>
                <button class="w-7 h-7 flex items-center justify-center rounded-lg bg-white/5 text-blue-400 hover:bg-blue-600 hover:text-white transition">
                  <Phone class="w-3 h-3" />
                </button>
             </div>
           </div>
        </div>
      </aside>

      <main class="flex-1 flex flex-col relative overflow-hidden bg-gradient-to-b from-white/5 to-transparent">
        <header class="flex items-center justify-between px-8 py-6 border-b border-white/5">
           <div>
             <h1 class="text-2xl font-light text-white">你好，<span class="font-normal">William</span></h1>
           </div>
           <div class="flex items-center gap-4">
             <div class="text-xs text-gray-400 bg-black/20 border border-white/5 px-4 py-2 rounded-full flex items-center gap-2">
               <span class="relative flex h-2 w-2">
                  <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                  <span class="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                </span>
               5:30 PM
             </div>
           </div>
        </header>

        <div class="p-8 overflow-y-auto no-scrollbar flex-1">
          <div class="bg-black/20 backdrop-blur-md rounded-[32px] p-6 border border-white/5 shadow-inner">

             <div class="flex justify-between items-start mb-2">
               <div>
                 <h2 class="text-lg font-medium">放松度</h2>
                 <p class="text-xs text-gray-500 mt-1">您的平均放松百分比</p>
               </div>
               <div class="flex gap-2">
                  <button class="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition"><Share2 class="w-4 h-4 text-gray-400" /></button>
                  <button class="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center hover:bg-white/10 transition"><MoreVertical class="w-4 h-4 text-gray-400" /></button>
               </div>
             </div>

             <div class="relative w-full h-56 mb-6">
                <div class="absolute left-0 top-0 bottom-0 flex flex-col justify-between text-[10px] text-gray-600 py-2 z-0">
                  <span>100%</span><span>50%</span><span>0%</span>
                </div>
                <div ref="barChartRef" class="w-full h-full pl-8 z-10"></div>
             </div>

             <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">

                <div class="bg-white/5 rounded-2xl p-4 border border-white/5 flex flex-col">
                   <div class="flex items-center gap-2 mb-2 text-xs text-gray-300">
                      <span class="w-2 h-2 rounded-full bg-blue-500"></span> 放松度 vs 心情
                   </div>
                   <div ref="lineChartRef" class="flex-1 w-full min-h-[100px]"></div>
                </div>

                <div class="bg-white/5 rounded-2xl p-4 border border-white/5 flex flex-col relative">
                   <div class="text-xs font-medium text-gray-300 mb-1">分布图</div>
                   <div ref="radarChartRef" class="flex-1 w-full min-h-[120px]"></div>
                </div>

                <div class="bg-white/5 rounded-2xl p-4 border border-white/5 flex flex-col">
                   <div class="flex items-center gap-2 mb-2 text-xs text-gray-300">
                      <Activity class="w-3 h-3" /> 最佳时段
                   </div>
                   <div class="flex items-center gap-2 h-full">
                      <div ref="pieChartRef" class="w-24 h-24 flex-shrink-0"></div>
                      <div class="flex flex-col gap-1.5 text-[10px] text-gray-400">
                         <div class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span> 早晨 29分</div>
                         <div class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> 下午 58分</div>
                         <div class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 rounded-full bg-pink-500"></span> 晚上 42分</div>
                      </div>
                   </div>
                </div>

                <div class="bg-white/5 rounded-2xl p-4 border border-white/5 flex flex-col justify-between">
                   <div class="flex items-center gap-2 mb-2 text-xs text-gray-300">
                      <Music class="w-3 h-3" /> 音频疗法
                   </div>
                   <div class="space-y-3 mt-2">
                      <div v-for="audio in audioTherapy" :key="audio.name">
                         <div class="flex justify-between text-[10px] text-gray-400 mb-1">
                            <span>{{ audio.name.split(' ')[0] }}</span>
                            <span class="text-white">{{ audio.time }}</span>
                         </div>
                         <div class="h-1.5 w-full bg-white/10 rounded-full overflow-hidden">
                            <div :class="['h-full rounded-full', audio.color]" :style="{ width: audio.val + '%' }"></div>
                         </div>
                      </div>
                   </div>
                </div>

             </div>
          </div>
        </div>
      </main>

      <aside class="w-80 flex-shrink-0 bg-black/20 backdrop-blur-xl border-l border-white/5 flex flex-col">
         <div class="p-6 flex items-center justify-between">
            <div class="flex items-center gap-2 px-3 py-1 bg-blue-500/10 border border-blue-500/20 rounded-lg">
               <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-pulse"></span>
               <span class="text-xs text-blue-300 font-medium">已登录 12小时</span>
            </div>
            <div class="flex gap-4 text-gray-400">
               <ShoppingCart class="w-5 h-5 cursor-pointer hover:text-white" />
               <Bell class="w-5 h-5 cursor-pointer hover:text-white" />
            </div>
         </div>

         <div class="flex-1 flex flex-col items-center px-6 relative">

            <div class="flex items-center gap-1 h-8 mb-4 opacity-70">
               <div class="w-1 bg-blue-500 rounded-full animate-wave h-4"></div>
               <div class="w-1 bg-blue-400 rounded-full animate-wave h-8 delay-75"></div>
               <div class="w-1 bg-cyan-300 rounded-full animate-wave h-6 delay-150"></div>
               <div class="w-1 bg-blue-500 rounded-full animate-wave h-5 delay-100"></div>
            </div>

            <div class="text-center mb-6 relative z-10">
               <h2 class="text-2xl font-light text-white">认识 Gia</h2>
               <p class="text-xs text-gray-400">您的 AI 陪伴助手</p>
            </div>

            <div class="relative w-full h-64 mt-auto">
               <div class="absolute inset-x-0 bottom-0 h-full">
                 <img src="https://images.unsplash.com/photo-1494790108377-be9c29b29330?ixlib=rb-1.2.1&auto=format&fit=crop&w=634&q=80"
                      class="w-full h-full object-cover object-top opacity-90 mix-blend-luminosity hover:mix-blend-normal transition-all duration-700"
                      style="mask-image: linear-gradient(to bottom, black 40%, transparent 100%); -webkit-mask-image: linear-gradient(to bottom, black 40%, transparent 100%);"
                      alt="Gia AI" />
               </div>

               <div class="absolute top-10 left-1/2 -translate-x-1/2 w-32 h-32 bg-blue-500/30 rounded-full blur-[40px] -z-10"></div>
            </div>

            <div class="w-full mb-6 z-20">
              <p class="text-[10px] text-gray-500 mb-2 uppercase tracking-wider">建议</p>
              <div class="flex flex-wrap gap-2">
                 <button class="px-3 py-1.5 bg-white/5 hover:bg-white/10 border border-white/5 rounded-xl text-[10px] transition text-gray-300">申请团队会议</button>
                 <button class="px-3 py-1.5 bg-white/5 hover:bg-white/10 border border-white/5 rounded-xl text-[10px] transition text-gray-300">查找群组</button>
                 <button class="px-3 py-1.5 bg-white/5 hover:bg-white/10 border border-white/5 rounded-xl text-[10px] transition text-gray-300">紧急求助</button>
              </div>
            </div>

            <div class="w-full bg-black/40 backdrop-blur-md rounded-full p-1.5 flex items-center gap-2 border border-white/10 mb-6">
               <button class="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center hover:bg-white/20 transition"><Settings class="w-4 h-4" /></button>
               <input type="text" placeholder="向 Gia 提问..." class="flex-1 bg-transparent border-none outline-none text-xs text-white placeholder-gray-500 min-w-0" />
               <div class="flex items-center gap-1 pr-1">
                  <button class="p-2 text-gray-400 hover:text-white"><Mic class="w-4 h-4" /></button>
                  <button class="p-2 text-gray-400 hover:text-white"><Video class="w-4 h-4" /></button>
               </div>
            </div>
         </div>
      </aside>

    </div>
  </div>
</template>

<style scoped>
/* 隐藏滚动条但保留功能 */
.no-scrollbar::-webkit-scrollbar {
  display: none;
}
.no-scrollbar {
  -ms-overflow-style: none;
  scrollbar-width: none;
}

/* 简单的声波动画 */
@keyframes wave {
  0%, 100% { height: 10px; }
  50% { height: 25px; }
}
.animate-wave {
  animation: wave 1.2s ease-in-out infinite;
}
</style>