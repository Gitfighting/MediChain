<script setup lang="ts">
import { ref, computed } from 'vue'
import type { Ref } from 'vue'
import { chatAPI } from '@/api/client'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  evidence?: Array<{
    source: string
    page: number
    score: number
    content: string
  }>
  timestamp: Date
}

interface Props {
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false
})

const emit = defineEmits<{
  send: [question: string]
}>()

const messages: Ref<Message[]> = ref([])
const input = ref('')
const chatContainer = ref<HTMLElement | null>(null)
const isLoading = ref(false)
const apiBase = computed(() => import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000')

const scrollToBottom = () => {
  requestAnimationFrame(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

const handleSend = async () => {
  if (!input.value.trim() || isLoading.value) return

  const question = input.value.trim()

  const userMessage: Message = {
    id: crypto.randomUUID(),
    role: 'user',
    content: question,
    timestamp: new Date()
  }

  messages.value.push(userMessage)
  input.value = ''
  isLoading.value = true
  emit('send', question)

  try {
    const response = await chatAPI.chatStream({ question, k: 3 })
    if (!response.ok) throw new Error('网络连接失败，请检查后端服务。')

    const reader = response.body?.getReader()
    if (!reader) throw new Error('后端未返回可读的流。')

    const assistantMessage: Message = {
      id: crypto.randomUUID(),
      role: 'assistant',
      content: '',
      timestamp: new Date(),
      evidence: []
    }
    messages.value.push(assistantMessage)

    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })

      // 解析证据块
      if (buffer.includes('EVIDENCE_JSON:')) {
        const start = buffer.indexOf('EVIDENCE_JSON:')
        const end = buffer.indexOf('\n\n', start)
        if (end !== -1) {
          const jsonStr = buffer.substring(start + 14, end)
          try {
            assistantMessage.evidence = JSON.parse(jsonStr)
          } catch (err) {
            console.error('证据解析失败', err)
          }
          buffer = buffer.substring(end + 2)
        } else {
          continue
        }
      }

      // 处理回答正文
      assistantMessage.content += buffer
      buffer = ''
      scrollToBottom()
    }
  } catch (error) {
    console.error('Error sending message:', error)
    const errorMessage: Message = {
      id: crypto.randomUUID(),
      role: 'assistant',
      content: '错误：无法连接到服务器。请确保后端已启动，地址为 ' + apiBase.value,
      timestamp: new Date()
    }
    messages.value.push(errorMessage)
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

const handleKeyPress = (e: KeyboardEvent) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSend()
  }
}
</script>

<template>
  <div class="flex flex-col h-full bg-slate-900/80 border border-cyan-500/10 rounded-xl overflow-hidden shadow-[0_10px_40px_-20px_rgba(6,182,212,0.6)]">
    <!-- 顶部状态栏 -->
    <div class="px-4 py-3 border-b border-slate-800 flex items-center justify-between bg-slate-900/60 backdrop-blur">
      <div class="flex items-center gap-2 text-cyan-300 font-mono text-xs">
        <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
        LIVE RAG STREAM
      </div>
      <div class="flex items-center gap-2 text-[11px] text-slate-400">
        <span class="px-2 py-1 rounded bg-slate-800/70 border border-slate-700">Model: GLM-4</span>
        <span class="px-2 py-1 rounded bg-slate-800/70 border border-slate-700">Emb: embedding-3</span>
        <span class="px-2 py-1 rounded bg-slate-800/70 border border-slate-700">API: {{ apiBase }}</span>
      </div>
    </div>

    <!-- 聊天消息区 -->
    <div ref="chatContainer" class="flex-1 overflow-y-auto p-4 space-y-4 message-area">
      <div v-if="messages.length === 0" class="flex items-center justify-center h-full text-slate-500">
        <div class="text-center space-y-2">
          <div class="text-3xl">🏥</div>
          <p class="text-sm">欢迎使用智医链 · 全息健康助手</p>
          <p class="text-xs text-slate-500">输入问题，系统将检索知识库并给出带证据的回答</p>
        </div>
      </div>

      <template v-for="msg in messages" :key="msg.id">
        <!-- 用户消息 -->
        <div v-if="msg.role === 'user'" class="flex justify-end">
          <div class="bg-gradient-to-r from-cyan-600 to-blue-600 text-white px-4 py-2 rounded-2xl rounded-br-sm shadow-lg max-w-[80%] text-sm">
            {{ msg.content }}
          </div>
        </div>

        <!-- 助手消息 -->
        <div v-else class="flex justify-start flex-col gap-2">
          <div class="bg-slate-800/80 text-slate-50 px-4 py-3 rounded-2xl rounded-bl-sm border border-slate-700 shadow-inner max-w-[90%] text-sm leading-relaxed">
            <span class="whitespace-pre-wrap">{{ msg.content }}</span>
          </div>

          <!-- 证据卡片 -->
          <div v-if="msg.evidence && msg.evidence.length > 0" class="flex flex-wrap gap-2 ml-0">
            <div
              v-for="(ev, idx) in msg.evidence"
              :key="idx"
              class="text-[11px] px-3 py-2 bg-cyan-900/30 border border-cyan-500/30 rounded-lg text-cyan-200 flex items-center gap-2 cursor-pointer hover:bg-cyan-900/60 transition shadow-[0_0_20px_-12px_rgba(6,182,212,0.8)]"
              :title="ev.content"
            >
              <span class="text-xs">📄</span>
              <span class="font-mono">{{ ev.source }} · P{{ ev.page }}</span>
              <span class="px-2 py-0.5 rounded bg-slate-800/80 border border-cyan-500/30 text-[10px]">{{ ev.score }}%</span>
            </div>
          </div>
        </div>
      </template>

      <!-- 加载指示器 -->
      <div v-if="isLoading" class="flex justify-start">
        <div class="bg-slate-800/80 px-4 py-2 rounded-xl border border-slate-700 shadow-inner flex items-center gap-2 text-cyan-300 text-xs">
          <div class="flex gap-1">
            <div class="w-2 h-2 bg-cyan-400 rounded-full animate-bounce"></div>
            <div class="w-2 h-2 bg-cyan-400 rounded-full animate-bounce delay-100"></div>
            <div class="w-2 h-2 bg-cyan-400 rounded-full animate-bounce delay-200"></div>
          </div>
          正在检索知识库并生成回答...
        </div>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="border-t border-slate-800 p-4 bg-slate-900/70 backdrop-blur">
      <div class="flex gap-2 items-center">
        <input
          v-model="input"
          type="text"
          placeholder="输入关于病历/检查/用药的问题，按 Enter 发送"
          :disabled="isLoading"
          @keypress="handleKeyPress"
          class="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500 shadow-inner"
        />
        <button
          @click="handleSend"
          :disabled="isLoading || !input.trim()"
          class="px-4 py-2 bg-gradient-to-r from-cyan-500 to-blue-500 hover:from-cyan-400 hover:to-blue-400 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg font-semibold shadow-[0_10px_30px_-12px_rgba(6,182,212,0.8)] transition"
        >
          发送
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.message-area {
  scrollbar-width: thin;
  scrollbar-color: #475569 #1e293b;
}

.message-area::-webkit-scrollbar {
  width: 6px;
}

.message-area::-webkit-scrollbar-track {
  background: #0f172a;
}

.message-area::-webkit-scrollbar-thumb {
  background: #475569;
  border-radius: 3px;
}

.delay-100 {
  animation-delay: 0.1s;
}

.delay-200 {
  animation-delay: 0.2s;
}
</style>
