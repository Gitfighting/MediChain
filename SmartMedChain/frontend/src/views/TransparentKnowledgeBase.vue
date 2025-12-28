<script setup lang="ts">
import { ref } from 'vue'
import ChatWindow from '@/components/ChatWindow.vue'

interface Result {
  id: string
  title: string
  source: string
  page: number
  relevance: number
  content: string
}

const query = ref('心率变异性')
const results = ref<Result[]>([])
const loading = ref(false)

const search = async () => {
  loading.value = true
  try {
    const resp = await fetch('/api/knowledge/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: query.value })
    })
    const data = await resp.json()
    results.value = data?.data || []
  } finally {
    loading.value = false
  }
}

search()
</script>

<template>
  <div class="min-h-screen bg-slate-950 text-slate-200 p-6">
    <header class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
        透明知识库 · Transparent Knowledge Base
      </h1>
      <router-link class="nav-pill" to="/health-cockpit">返回驾驶舱</router-link>
    </header>

    <div class="grid grid-cols-12 gap-6">
      <!-- 左侧：对话区 -->
      <section class="col-span-12 lg:col-span-7">
        <div class="panel h-full">
          <h3 class="panel-title">RAG 流式回答 · Sources 链接</h3>
          <ChatWindow />
        </div>
      </section>

      <!-- 右侧：溯源区 -->
      <aside class="col-span-12 lg:col-span-5">
        <div class="panel">
          <div class="flex items-center gap-2 mb-3">
            <input v-model="query" class="input" placeholder="检索知识库..." />
            <button class="btn-primary" @click="search" :disabled="loading">搜索</button>
          </div>
          <div class="space-y-3">
            <div v-for="r in results" :key="r.id" class="source-card">
              <div class="flex justify-between items-center">
                <h4 class="text-sm font-semibold text-slate-100">{{ r.title }}</h4>
                <span class="badge">{{ Math.round(r.relevance * 100) }}%</span>
              </div>
              <div class="text-xs text-slate-400">来源：{{ r.source }} · P{{ r.page }}</div>
              <p class="text-xs mt-2 text-slate-300">{{ r.content }}</p>
            </div>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.panel { @apply bg-slate-900/70 border border-slate-800 rounded-xl p-4 backdrop-blur; }
.panel-title { @apply text-cyan-400 font-bold mb-3 text-sm; }
.nav-pill { @apply px-3 py-1 rounded bg-slate-800 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500 transition; }
.input { @apply flex-1 bg-slate-800 border border-slate-700 rounded px-3 py-2 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500; }
.btn-primary { @apply px-3 py-2 rounded bg-gradient-to-r from-cyan-500 to-blue-500 text-white text-sm shadow hover:from-cyan-400 hover:to-blue-400 transition disabled:opacity-50; }
.source-card { @apply bg-slate-800/60 border border-slate-700 rounded p-3; }
.badge { @apply px-2 py-1 text-[10px] rounded bg-slate-800 border border-cyan-500/30 text-cyan-300; }
</style>
