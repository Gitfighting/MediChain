<script setup lang="ts">
import { ref, onMounted, nextTick, onActivated, watch } from 'vue'
import * as echarts from 'echarts'
import { useRouter } from 'vue-router'
import {
  Send,
  FileText,
  Clock,
  Search,
  MoreHorizontal,
  Cpu,
  ChevronRight,
  Sparkles,
  Paperclip,
  ThumbsUp,
  ThumbsDown,
  X,
  Sun,
  Moon,
  Bell,
  User,
  MessageSquare,
  ArrowUpRight
} from 'lucide-vue-next'

import { useAuthStore } from '../stores/auth'
import LoginModal from '../components/auth/LoginModal.vue'

// --- 状态 ---
const isDarkMode = ref(true) // 默认为深色模式
const authStore = useAuthStore()
const router = useRouter()
const showLoginModal = ref(false)
const API_BASE = 'http://localhost:8000/api'

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
}

const handleAvatarClick = () => {
  if (authStore.isAuthenticated) {
    router.push({ name: 'UserProfile' })
  } else {
    router.push({ name: 'Login' })
  }
}

// --- 数据 ---

interface Message {
  id: number
  role: 'user' | 'ai'
  content: string
  time: string
  sources?: number[]
}

// 1. 左侧：聊天历史记录 (暂保留静态，后续可接入后端)
const chatHistory = ref([
  { id: 1, title: 'DNA 甲基化与衰老', time: '10 mins ago', active: true },
  { id: 2, title: '免疫系统 T 细胞分析', time: '2 hours ago', active: false },
])

// 2. 中间：当前对话内容
const messages = ref<Message[]>([
  {
    id: 1,
    role: 'ai',
    content: '您好，我是您的智医链全息健康助手。请问您今天想了解哪方面的健康信息？',
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }
])

// 3. 右侧：RAG 检索到的文档片段
const retrievedDocs = ref<any[]>([])
const embeddingVis = ref<any>(null)
const activeVisTab = ref<'docs' | 'embedding'>('docs')

// ECharts refs
const pcaChartRef = ref<HTMLElement | null>(null)
const histChartRef = ref<HTMLElement | null>(null)
let pcaChart: any = null
let histChart: any = null

const userInput = ref('')
const chatContainer = ref<HTMLElement | null>(null)
const isLoading = ref(false)

// 辅助函数：滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

// 发送消息逻辑 (真实 RAG 实现)
const sendMessage = async () => {
  if (!userInput.value.trim() || isLoading.value) return

  if (!authStore.isAuthenticated) {
    showLoginModal.value = true
    return
  }

  // 1. 添加用户消息
  const userMsgText = userInput.value
  messages.value.push({
    id: Date.now(),
    role: 'user',
    content: userMsgText,
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  })

  userInput.value = ''
  scrollToBottom()

  // 2. 添加 AI 占位消息
  const aiMsgId = Date.now() + 1
  messages.value.push({
    id: aiMsgId,
    role: 'ai',
    content: '', // 稍后流式填充
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    sources: []
  })

  isLoading.value = true

  // 清空旧的检索文档
  retrievedDocs.value = []

  try {
    // 3. 发起流式请求
    const response = await fetch(`${API_BASE}/chat_stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(authStore.token ? { 'Authorization': `Bearer ${authStore.token}` } : {})
      },
      body: JSON.stringify({
        question: userMsgText,
        k: 3 // 检索 Top-3 文档
      })
    })

    if (!response.ok) throw new Error('Network response was not ok')
    if (!response.body) throw new Error('ReadableStream not supported')

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    let isAnswerStarted = false

    // 4. 处理流数据
    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      const chunk = decoder.decode(value, { stream: true })
      buffer += chunk

      // 尝试解析 EVIDENCE_JSON
      if (!isAnswerStarted && buffer.includes('EVIDENCE_JSON:')) {
        const evidenceStart = buffer.indexOf('EVIDENCE_JSON:') + 14
        // 查找 JSON 结束位置 (通常是 double newline 或者 ANSWER_START)
        // 后端发送格式: EVIDENCE_JSON:{...}\n\nANSWER_START:
        // 但由于 TCP 分包，可能分多次到达。我们寻找 ANSWER_START 作为边界

        if (buffer.includes('ANSWER_START:')) {
           const answerStartIndex = buffer.indexOf('ANSWER_START:')
           const jsonStr = buffer.substring(evidenceStart, answerStartIndex).trim()

           try {
            const evidenceData = JSON.parse(jsonStr)
            // 支持旧格式（数组）和新格式 ({ evidence: [...], visualization: {...} })
            let evidenceArray = Array.isArray(evidenceData) ? evidenceData : (evidenceData.evidence || [])
            const visPayload = !Array.isArray(evidenceData) ? evidenceData.visualization : null

            // 更新检索文档
            retrievedDocs.value = evidenceArray.map((item: any, index: number) => ({
              id: index + 1,
              title: item.source, // 暂时用文件名作标题
              source: item.source,
              similarity: item.score / 100, // 后端返回 0-100，转为 0-1
              content: item.content,
              expanded: index === 0 // 默认展开第一个
            }))

            // 存储嵌入可视化数据
            embeddingVis.value = visPayload

            // 更新 AI 消息的 sources 引用
            const aiMsg = messages.value.find(m => m.id === aiMsgId)
            if (aiMsg) {
               aiMsg.sources = retrievedDocs.value.map(d => d.id)
            }
           } catch (e) {
             console.error('Failed to parse evidence JSON:', e)
           }

           // 标记回答开始，并截断 buffer 保留 ANSWER_START 之后的内容
           buffer = buffer.substring(answerStartIndex + 'ANSWER_START:'.length)
           isAnswerStarted = true
        }
      }

      // 如果已经开始回答，处理正文
      if (isAnswerStarted) {
        // 移除可能的结束标记
        const endMarker = ':ANSWER_END'
        if (buffer.includes(endMarker)) {
          buffer = buffer.replace(endMarker, '')
        }

        const aiMsg = messages.value.find(m => m.id === aiMsgId)
        if (aiMsg) {
          aiMsg.content += buffer
          buffer = '' // 清空已消费的 buffer
          scrollToBottom()
        }
      }
    }

    // 处理非标准响应（如直接返回错误信息，未包含 EVIDENCE_JSON）
    if (!isAnswerStarted && buffer.trim()) {
       const aiMsg = messages.value.find(m => m.id === aiMsgId)
       if (aiMsg) {
         // 如果 buffer 看起来是错误信息
         if (buffer.startsWith('ERROR:')) {
            aiMsg.content = buffer.replace('ERROR:', '⚠️ 系统错误: ')
         } else {
            // 可能是纯文本响应（兼容性保留）
            aiMsg.content = buffer
         }
       }
    }

  } catch (error) {
    console.error('Chat error:', error)
    const aiMsg = messages.value.find(m => m.id === aiMsgId)
    if (aiMsg) {
      aiMsg.content += '\n[系统错误: 无法连接到智能问答服务]'
    }
  } finally {
    isLoading.value = false
  }
}

// 渲染 PCA 散点图
const renderPcaChart = () => {
  if (!embeddingVis.value || !pcaChartRef.value) return
  const vis = embeddingVis.value
  try {
    if (!pcaChart) pcaChart = echarts.init(pcaChartRef.value)

    // 强制将坐标转换为数字数组
    const docs = (vis.doc_coords_2d || []).map((c: any, i: number) => {
      const x = parseFloat(String(c?.[0] ?? 0)) || 0
      const y = parseFloat(String(c?.[1] ?? 0)) || 0
      return { value: [x, y], name: vis.doc_metadatas?.[i]?.source || `doc_${i}` }
    })
    const qp = vis.query_coord_2d || [0, 0]
    const queryPoint = [parseFloat(String(qp[0] ?? 0)) || 0, parseFloat(String(qp[1] ?? 0)) || 0]

    const option = {
      tooltip: { trigger: 'item' },
      xAxis: { type: 'value', show: false },
      yAxis: { type: 'value', show: false },
      series: [
        {
          name: 'docs',
          type: 'scatter',
          data: docs.map((d: { value: [number, number]; name?: string }) => d.value),
          symbolSize: 8,
          itemStyle: { color: '#60a5fa' }
        },
        {
          name: 'query',
          type: 'scatter',
          data: [queryPoint],
          symbolSize: 14,
          itemStyle: { color: '#34d399' }
        }
      ]
    }
    pcaChart.setOption(option)
  } catch (e) {
    console.error('PCA chart render error', e)
  }
}

// 渲染相似度直方图
const renderHistChart = () => {
  if (!embeddingVis.value || !histChartRef.value) return
  const vis = embeddingVis.value
  try {
    if (!histChart) histChart = echarts.init(histChartRef.value)
    const bins = (vis.similarity_hist?.bin_edges || []).map((b: any) => parseFloat(String(b)))
    const counts = (vis.similarity_hist?.hist || []).map((c: any) => Number(c) || 0)
    const labels = []
    for (let i = 0; i < counts.length; i++) {
      const lo = bins[i] ?? 0
      const hi = bins[i+1] ?? 0
      labels.push(((lo+hi)/2).toFixed(2))
    }
    const option = {
      xAxis: { type: 'category', data: labels, name: 'Similarity' },
      yAxis: { type: 'value', name: 'Count' },
      series: [{ type: 'bar', data: counts, itemStyle: { color: '#7c3aed' } }]
    }
    histChart.setOption(option)
  } catch (e) {
    console.error('Hist chart render error', e)
  }
}

// 监听 embeddingVis 变化，渲染图表
watch(embeddingVis, (nv) => {
  if (!nv) return
  // 延迟以确保 DOM 已就绪
  nextTick(() => {
    renderPcaChart()
    renderHistChart()
  })
})

const onLoginSuccess = () => {
  // Automatically send the message that was drafted
  if (userInput.value.trim()) {
    sendMessage()
  }
}

const toggleDocExpand = (doc: any) => {
  doc.expanded = !doc.expanded
}

// 颜色辅助函数：根据相似度返回颜色
const getSimilarityColor = (score: number) => {
  if (score >= 0.9) return 'bg-emerald-500 shadow-[0_0_10px_rgba(16,185,129,0.4)]'
  if (score >= 0.7) return 'bg-blue-500 shadow-[0_0_10px_rgba(59,130,246,0.4)]'
  return 'bg-slate-500'
}

const getSimilarityTextColor = (score: number) => {
  if (score >= 0.9) return 'text-emerald-400'
  if (score >= 0.7) return 'text-blue-400'
  return 'text-slate-400'
}

</script>

<template>
  <div class="h-screen font-sans flex flex-col overflow-hidden transition-colors duration-300"
       :class="isDarkMode ? 'bg-[#0b101b] text-slate-200 selection:bg-cyan-500/30 selection:text-cyan-100' : 'bg-slate-50 text-slate-800 selection:bg-blue-200 selection:text-blue-900'">

    <!-- 背景光效 (深色模式) -->
    <div v-if="isDarkMode">
      <div class="fixed top-[-20%] left-[-10%] w-[800px] h-[800px] bg-blue-900/10 rounded-full blur-[120px] pointer-events-none z-0"></div>
      <div class="fixed bottom-[-20%] right-[-10%] w-[600px] h-[600px] bg-cyan-900/10 rounded-full blur-[100px] pointer-events-none z-0"></div>
    </div>
    <!-- 背景光效 (浅色模式) -->
    <div v-else>
       <div class="fixed top-[-20%] left-[-10%] w-[800px] h-[800px] bg-blue-200/30 rounded-full blur-[120px] pointer-events-none z-0"></div>
    </div>

    <!-- 顶部导航栏 -->
    <header class="h-16 flex-none backdrop-blur-md border-b relative z-20 flex items-center justify-between px-6 transition-colors duration-300"
            :class="isDarkMode ? 'bg-[#0b101b]/80 border-white/5' : 'bg-white/80 border-slate-200'">
      <div class="flex items-center gap-4">
        <router-link to="/" class="flex items-center gap-3 group">
          <div class="w-8 h-8 rounded-full bg-gradient-to-tr from-cyan-400 to-purple-500 flex items-center justify-center shadow-lg shadow-cyan-500/20 group-hover:scale-105 transition-transform">
            <Cpu class="w-5 h-5 text-white" />
          </div>
          <span class="font-bold text-xl tracking-tight bg-clip-text text-transparent bg-gradient-to-r"
                :class="isDarkMode ? 'from-white to-slate-400' : 'from-slate-900 to-slate-600'">
            智医链 · 问答室
          </span>
        </router-link>
        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-500/10 text-blue-400 border border-blue-500/20">BETA</span>
      </div>

      <!-- Center Navigation -->
      <nav class="hidden xl:flex items-center gap-1 p-1 rounded-full border transition-colors duration-300"
           :class="isDarkMode ? 'bg-[#172033] border-white/5' : 'bg-slate-100 border-slate-200'">
        <router-link to="/"
          class="px-4 py-1.5 rounded-full text-xs font-medium transition-all"
          :class="isDarkMode ? 'text-slate-400 hover:text-white hover:bg-white/5' : 'text-slate-600 hover:text-slate-900 hover:bg-white'">
          仪表盘
        </router-link>
        <router-link to="/knowledge-base"
          class="px-4 py-1.5 rounded-full text-xs font-medium transition-all"
          :class="isDarkMode ? 'text-slate-400 hover:text-white hover:bg-white/5' : 'text-slate-600 hover:text-slate-900 hover:bg-white'">
          知识库
        </router-link>
        <router-link to="/wearable"
          class="px-4 py-1.5 rounded-full text-xs font-medium transition-all"
          :class="isDarkMode ? 'text-slate-400 hover:text-white hover:bg-white/5' : 'text-slate-600 hover:text-slate-900 hover:bg-white'">
          可穿戴
        </router-link>
        <div class="px-4 py-1.5 rounded-full text-xs font-bold shadow-sm"
             :class="isDarkMode ? 'bg-blue-600 text-white' : 'bg-white text-blue-600'">
          问答室
        </div>
      </nav>

      <div class="flex items-center gap-4">
        <!-- 切换主题按钮 -->
        <button @click="toggleTheme" class="w-9 h-9 rounded-full flex items-center justify-center transition-all duration-300 cursor-pointer shadow-sm"
            :class="isDarkMode ? 'bg-slate-800 border border-white/10 text-slate-400 hover:text-white hover:bg-slate-700' : 'bg-white border border-slate-200 text-slate-500 hover:text-blue-600 hover:bg-slate-50'">
            <Moon v-if="isDarkMode" class="w-4 h-4" />
            <Sun v-else class="w-4 h-4" />
        </button>

        <div class="hidden md:flex items-center gap-6 px-4 py-1.5 rounded-full border transition-colors duration-300"
             :class="isDarkMode ? 'bg-[#172033] border-white/5' : 'bg-white border-slate-200 shadow-sm'">
          <div class="flex items-center gap-2">
            <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span class="text-xs font-medium" :class="isDarkMode ? 'text-slate-400' : 'text-slate-500'">System Online</span>
          </div>
          <div class="w-[1px] h-3" :class="isDarkMode ? 'bg-slate-700' : 'bg-slate-200'"></div>
          <div class="text-xs text-slate-400">Model: <span class="font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-700'">Medi-LLM v4.2</span></div>
        </div>

        <div class="w-9 h-9 rounded-full flex items-center justify-center border transition-colors cursor-pointer"
             :class="isDarkMode ? 'bg-slate-800 border-white/10 text-slate-400 hover:text-white hover:bg-slate-700' : 'bg-white border-slate-200 text-slate-500 hover:text-blue-600 hover:bg-slate-50'">
          <Bell class="w-4 h-4" />
        </div>

        <!-- User Avatar -->
        <div @click="handleAvatarClick"
             class="w-9 h-9 rounded-full flex items-center justify-center border transition-colors cursor-pointer overflow-hidden"
             :class="isDarkMode ? 'bg-slate-800 border-white/10 text-slate-400 hover:text-white hover:bg-slate-700' : 'bg-white border-slate-200 text-slate-500 hover:text-blue-600 hover:bg-slate-50'">
          <User class="w-4 h-4" />
        </div>
      </div>
    </header>

    <!-- 主体布局 -->
    <div class="flex-1 flex overflow-hidden relative z-10">

      <LoginModal v-model="showLoginModal" @success="onLoginSuccess" />

      <!-- 1. 左侧栏：聊天历史 (Sidebar) -->
      <aside class="w-72 border-r flex flex-col backdrop-blur-sm hidden md:flex transition-colors duration-300"
             :class="isDarkMode ? 'bg-[#0f1623]/50 border-white/5' : 'bg-white/60 border-slate-200'">
        <div class="p-4">
          <button class="w-full bg-blue-600 hover:bg-blue-500 text-white py-2.5 rounded-lg flex items-center justify-center gap-2 transition-all shadow-lg shadow-blue-500/20 font-medium text-sm group">
            <Sparkles class="w-4 h-4 group-hover:scale-110 transition-transform" />
            <span>新建对话</span>
          </button>
        </div>

        <div class="px-4 pb-2">
          <div class="text-xs font-bold uppercase tracking-wider mb-3" :class="isDarkMode ? 'text-slate-500' : 'text-slate-400'">最近咨询</div>
        </div>

        <div class="flex-1 overflow-y-auto custom-scrollbar px-2 space-y-1">
          <div
            v-for="item in chatHistory"
            :key="item.id"
            class="group p-3 rounded-lg cursor-pointer transition-all duration-200 border border-transparent"
            :class="[
              item.active
                ? (isDarkMode ? 'bg-[#1e293b] border-blue-500/30' : 'bg-blue-50 border-blue-200')
                : (isDarkMode ? 'hover:bg-[#1e293b]/50 hover:border-white/5' : 'hover:bg-slate-100 hover:border-slate-200')
            ]"
          >
            <div class="flex items-start gap-3">
              <MessageSquare class="w-4 h-4 mt-0.5 flex-shrink-0" :class="item.active ? 'text-blue-500' : 'text-slate-500'" />
              <div class="flex-1 min-w-0">
                <h4 class="text-sm font-medium truncate" :class="item.active ? (isDarkMode ? 'text-white' : 'text-blue-900') : (isDarkMode ? 'text-slate-400 group-hover:text-slate-200' : 'text-slate-600 group-hover:text-slate-900')">{{ item.title }}</h4>
                <div class="flex items-center gap-1.5 mt-1.5">
                  <Clock class="w-3 h-3 text-slate-500" />
                  <span class="text-[11px] text-slate-500">{{ item.time }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="p-4 border-t" :class="isDarkMode ? 'border-white/5' : 'border-slate-200'">
          <div class="flex items-center gap-3 p-2 rounded-lg cursor-pointer transition-colors"
               :class="isDarkMode ? 'hover:bg-[#1e293b]' : 'hover:bg-slate-100'">
            <div class="w-8 h-8 rounded-full bg-gradient-to-br from-slate-600 to-slate-700 flex items-center justify-center text-xs font-bold text-white border border-white/10">
              JD
            </div>
            <div class="flex-1 min-w-0">
              <div class="text-sm font-medium truncate" :class="isDarkMode ? 'text-white' : 'text-slate-800'">John Doe</div>
              <div class="text-xs text-slate-500">Premium Plan</div>
            </div>
            <MoreHorizontal class="w-4 h-4 text-slate-500" />
          </div>
        </div>
      </aside>

      <!-- 2. 中间：对话区域 (Main Chat) -->
      <main class="flex-1 flex flex-col min-w-0 relative">

        <!-- 消息列表 -->
        <div ref="chatContainer" class="flex-1 overflow-y-auto p-4 md:p-6 space-y-6 custom-scrollbar">

          <div v-for="msg in messages" :key="msg.id" class="flex gap-4 max-w-3xl mx-auto" :class="msg.role === 'user' ? 'justify-end' : ''">

            <!-- AI Avatar -->
            <div v-if="msg.role === 'ai'" class="w-8 h-8 rounded-full bg-gradient-to-tr from-cyan-500 to-blue-600 flex-shrink-0 flex items-center justify-center shadow-lg shadow-cyan-500/20 mt-1">
              <Cpu class="w-4 h-4 text-white" />
            </div>

            <!-- Message Bubble -->
            <div class="flex flex-col gap-1 max-w-[85%] md:max-w-[75%]" :class="msg.role === 'user' ? 'items-end' : 'items-start'">
              <div class="flex items-baseline gap-2 mb-1">
                <span class="text-xs font-bold" :class="msg.role === 'user' ? 'text-blue-500' : 'text-cyan-500'">
                  {{ msg.role === 'user' ? 'You' : 'SerenIQ AI' }}
                </span>
                <span class="text-[10px] text-slate-500">{{ msg.time }}</span>
              </div>

              <div
                class="p-4 rounded-2xl shadow-sm border text-[15px] leading-relaxed whitespace-pre-wrap transition-colors duration-300"
                :class="msg.role === 'user'
                  ? 'bg-blue-600 text-white rounded-tr-sm border-blue-500 shadow-blue-900/20'
                  : (isDarkMode
                      ? 'bg-[#1e293b]/80 backdrop-blur-sm text-slate-200 rounded-tl-sm border-slate-700/50 shadow-slate-900/20'
                      : 'bg-white text-slate-800 rounded-tl-sm border-slate-200 shadow-sm')"
              >
                {{ msg.content }}
              </div>

              <!-- AI Sources (Optional Footer) -->
              <div v-if="msg.sources" class="flex gap-2 mt-1">
                <span class="text-[10px] text-slate-500 font-medium uppercase tracking-wider mt-0.5">Sources:</span>
                <div class="flex gap-1.5">
                  <div v-for="sourceId in msg.sources" :key="sourceId"
                       class="px-2 py-0.5 rounded border text-[10px] font-mono cursor-pointer transition-colors"
                       :class="isDarkMode
                         ? 'bg-[#172033] border-slate-700/50 text-cyan-400 hover:bg-slate-700'
                         : 'bg-blue-50 border-blue-200 text-blue-600 hover:bg-blue-100'">
                    Doc #{{ sourceId }}
                  </div>
                </div>
              </div>

              <!-- Actions -->
              <div v-if="msg.role === 'ai'" class="flex gap-3 mt-1 ml-1 opacity-0 group-hover:opacity-100 transition-opacity">
                <ThumbsUp class="w-3.5 h-3.5 text-slate-500 hover:text-green-400 cursor-pointer" />
                <ThumbsDown class="w-3.5 h-3.5 text-slate-500 hover:text-red-400 cursor-pointer" />
              </div>
            </div>

             <!-- User Avatar -->
             <div v-if="msg.role === 'user'" class="w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center border mt-1"
                  :class="isDarkMode ? 'bg-slate-700 border-slate-600' : 'bg-slate-200 border-slate-300'">
              <User class="w-4 h-4" :class="isDarkMode ? 'text-slate-300' : 'text-slate-600'" />
            </div>

          </div>
        </div>

        <!-- 输入区域 -->
        <div class="flex-none p-4 md:p-6 bg-gradient-to-t transition-colors duration-300 z-20"
             :class="isDarkMode ? 'from-[#0b101b] via-[#0b101b] to-transparent' : 'from-slate-50 via-slate-50 to-transparent'">
          <div class="max-w-3xl mx-auto relative">
            <div class="absolute inset-0 rounded-2xl blur-xl" :class="isDarkMode ? 'bg-blue-500/5' : 'bg-blue-500/10'"></div>
            <div class="relative border rounded-2xl shadow-2xl flex flex-col overflow-hidden focus-within:ring-2 focus-within:ring-blue-500/50 focus-within:border-blue-500 transition-all duration-300"
                 :class="isDarkMode ? 'bg-[#1e293b] border-slate-700' : 'bg-white border-slate-200'">
              <textarea
                v-model="userInput"
                @keydown.enter.prevent="sendMessage"
                placeholder="问问您的健康指标..."
                class="w-full bg-transparent p-4 min-h-[50px] max-h-[150px] resize-none focus:outline-none custom-scrollbar text-[15px] transition-colors"
                :class="isDarkMode ? 'text-slate-200 placeholder-slate-500' : 'text-slate-800 placeholder-slate-400'"
                rows="1"
              ></textarea>

              <div class="flex items-center justify-between px-2 pb-2 mt-1">
                <div class="flex items-center gap-1">
                  <button class="p-2 rounded-lg transition-colors"
                          :class="isDarkMode ? 'text-slate-400 hover:bg-slate-700 hover:text-white' : 'text-slate-500 hover:bg-slate-100 hover:text-blue-600'">
                    <Paperclip class="w-4 h-4" />
                  </button>
                  <button class="p-2 rounded-lg transition-colors"
                          :class="isDarkMode ? 'text-slate-400 hover:bg-slate-700 hover:text-white' : 'text-slate-500 hover:bg-slate-100 hover:text-blue-600'">
                    <Search class="w-4 h-4" />
                  </button>
                </div>
                <button
                  @click="sendMessage"
                  class="bg-blue-600 hover:bg-blue-500 text-white px-4 py-1.5 rounded-lg flex items-center gap-2 text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-blue-500/20"
                  :disabled="!userInput.trim()"
                >
                  <span>发送</span>
                  <Send class="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
            <div class="text-center mt-2">
               <span class="text-[10px] text-slate-500">AI 可能出错。请验证重要的医疗信息。</span>
            </div>
          </div>
        </div>
      </main>

      <!-- 3. 右侧栏：RAG 文档上下文 (RAG Context) -->
            <aside class="w-80 border-l flex flex-col backdrop-blur-md hidden xl:flex transition-colors duration-300 overflow-x-hidden"
              :class="isDarkMode ? 'bg-[#0f1623]/80 border-white/5' : 'bg-white/80 border-slate-200'">
        <div class="p-4 border-b flex items-center justify-between" :class="isDarkMode ? 'border-white/5' : 'border-slate-200'">
          <div class="flex items-center gap-2">
            <FileText class="w-4 h-4" :class="isDarkMode ? 'text-cyan-400' : 'text-blue-600'" />
            <span class="font-bold text-sm" :class="isDarkMode ? 'text-slate-200' : 'text-slate-800'">检索上下文</span>
          </div>
          <span class="px-2 py-0.5 rounded border text-[10px] font-mono"
                :class="isDarkMode ? 'bg-slate-800 border-slate-700 text-slate-400' : 'bg-slate-100 border-slate-200 text-slate-500'">
            3 Docs
          </span>
        </div>

        <div class="flex-1 overflow-y-auto custom-scrollbar p-4">
          <!-- Tabs -->
          <div class="flex items-center gap-2 mb-3">
                <button @click="activeVisTab = 'docs'" class="px-3 py-1 rounded-full text-xs font-medium"
                  :class="activeVisTab === 'docs' ? (isDarkMode ? 'bg-[#172033] text-slate-200' : 'bg-blue-50 text-blue-600') : (isDarkMode ? 'text-slate-400 hover:bg-[#0f1720]' : 'text-slate-500 hover:bg-slate-100')">
              检索上下文
            </button>
                <button @click="activeVisTab = 'embedding'" class="px-3 py-1 rounded-full text-xs font-medium"
                  :class="activeVisTab === 'embedding' ? (isDarkMode ? 'bg-[#172033] text-slate-200' : 'bg-blue-50 text-blue-600') : (isDarkMode ? 'text-slate-400 hover:bg-[#0f1720]' : 'text-slate-500 hover:bg-slate-100')">
              嵌入空间分析
            </button>
          </div>

          <!-- Docs Tab -->
          <div v-if="activeVisTab === 'docs'" class="space-y-4">

            <!-- 原有检索文档卡片列表可保留或合并 -->
            <div v-for="doc in retrievedDocs" :key="doc.id" class="group relative">
              <!-- 连接线 -->
              <div class="absolute top-4 -left-4 w-4 h-[1px]" :class="getSimilarityTextColor(doc.similarity).replace('text-', 'bg-') + '/20'"></div>
              <div class="absolute top-4 -left-[19px] w-1.5 h-1.5 rounded-full" :class="getSimilarityTextColor(doc.similarity).replace('text-', 'bg-')"></div>

              <div
                class="border rounded-xl overflow-hidden transition-all duration-300"
                :class="isDarkMode
                  ? 'bg-[#1e293b]/50 border-slate-700/50 hover:border-slate-600 hover:bg-[#1e293b]'
                  : 'bg-white border-slate-200 hover:border-blue-300 hover:shadow-md'"
              >
                <!-- Card Header -->
                <div
                  @click="toggleDocExpand(doc)"
                  class="p-3 cursor-pointer flex flex-col gap-2"
                >
                  <div class="flex items-start justify-between gap-2">
                    <h5 class="text-xs font-bold leading-tight transition-colors line-clamp-2"
                        :class="isDarkMode ? 'text-slate-300 group-hover:text-cyan-400' : 'text-slate-700 group-hover:text-blue-600'">
                      {{ doc.title }}
                    </h5>
                    <ChevronRight
                      class="w-3.5 h-3.5 transition-transform duration-300 flex-shrink-0"
                      :class="[doc.expanded ? 'rotate-90' : '', isDarkMode ? 'text-slate-500' : 'text-slate-400']"
                    />
                  </div>

                  <div class="flex items-center justify-between mt-1">
                    <span class="text-[10px] truncate max-w-[120px]" :class="isDarkMode ? 'text-slate-500' : 'text-slate-400'">{{ doc.source }}</span>
                    <div class="flex items-center gap-1.5">
                      <span class="text-[10px] font-mono font-bold" :class="getSimilarityTextColor(doc.similarity)">
                        {{ Math.round(doc.similarity * 100) }}% Match
                      </span>
                      <div class="w-12 h-1 rounded-full overflow-hidden" :class="isDarkMode ? 'bg-slate-700' : 'bg-slate-200'">
                        <div class="h-full rounded-full" :class="getSimilarityColor(doc.similarity)" :style="{ width: `${doc.similarity * 100}%` }"></div>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Card Body (Snippet) -->
                <div v-if="doc.expanded" class="px-3 pb-3 pt-0 border-t mt-1 animate-in fade-in slide-in-from-top-1 duration-200"
                     :class="isDarkMode ? 'border-white/5' : 'border-slate-100'">
                  <div class="text-[11px] leading-relaxed font-mono p-2 rounded mt-2 border"
                       :class="isDarkMode ? 'bg-[#0b101b]/50 text-slate-400 border-white/5' : 'bg-slate-50 text-slate-600 border-slate-100'">
                    {{ doc.content }}
                  </div>
                  <div class="flex justify-end mt-2">
                    <button class="text-[10px] flex items-center gap-1 hover:underline"
                            :class="isDarkMode ? 'text-blue-400 hover:text-blue-300' : 'text-blue-600 hover:text-blue-700'">
                      View Full Document
                      <ArrowUpRight class="w-2.5 h-2.5" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Embedding Visualization Tab -->
          <div v-else class="space-y-3">
            <div class="text-xs text-slate-400 mb-2">嵌入空间投影 (PCA) 与相似度分布</div>
            <div class="w-full h-40 mb-3 border rounded-lg overflow-hidden" ref="pcaChartRef"></div>
            <div class="w-full h-28 border rounded-lg overflow-hidden" ref="histChartRef"></div>
            <div class="text-[11px] text-slate-500 mt-2">点色显示文档，绿色点为当前问题位置。</div>
          </div>

        </div>

        <!-- 底部状态 -->
        <div class="p-3 border-t transition-colors duration-300"
             :class="isDarkMode ? 'border-white/5 bg-[#0f1623]/80' : 'border-slate-200 bg-white/80'">
          <div class="flex items-center gap-2">
            <div class="w-full rounded-full h-1.5 overflow-hidden" :class="isDarkMode ? 'bg-slate-800' : 'bg-slate-200'">
               <div class="bg-gradient-to-r from-blue-500 to-cyan-400 w-[70%] h-full rounded-full animate-pulse"></div>
            </div>
            <span class="text-[10px] whitespace-nowrap" :class="isDarkMode ? 'text-slate-400' : 'text-slate-500'">RAG Ready</span>
          </div>
        </div>
      </aside>

    </div>
  </div>
</template>

<style scoped>
/* 自定义滚动条，匹配原图风格 */
.custom-scrollbar::-webkit-scrollbar {
  width: 5px;
  height: 5px;
}

.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #334155;
  border-radius: 10px;
}

.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #475569;
}

/* 兼容 Firefox */
.custom-scrollbar {
  scrollbar-width: thin;
  scrollbar-color: #334155 transparent;
}
</style>