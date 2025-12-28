<template>
  <div class="min-h-screen bg-gray-900 text-gray-100 p-8">
    <div class="max-w-4xl mx-auto">
      <div class="bg-gray-800 rounded-lg shadow-lg p-6 mb-8 border border-cyan-500/20">
        <div class="flex items-center justify-between mb-6">
          <h1 class="text-2xl font-bold text-cyan-400">个人中心</h1>
          <button @click="authStore.logout" class="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700">
            退出登录
          </button>
        </div>
        <div v-if="authStore.user" class="space-y-2">
          <p><span class="text-gray-400">用户名：</span>{{ authStore.user.username }}</p>
          <p><span class="text-gray-400">邮箱：</span>{{ authStore.user.email || '未设置' }}</p>
          <p><span class="text-gray-400">注册时间：</span>{{ formatDate(authStore.user.created_at) }}</p>
        </div>
        <div v-else class="space-y-4">
           <p class="text-gray-300">当前为游客模式，数据仅保存在本地。</p>
           <p class="text-sm text-gray-500">点击下方按钮保存账号，将永久保存您的聊天记录。</p>
           <button @click="$router.push('/login')" class="px-4 py-2 bg-cyan-600 text-white rounded hover:bg-cyan-700">
             保存账号 / 登录同步
           </button>
        </div>
      </div>

      <div class="bg-gray-800 rounded-lg shadow-lg p-6 border border-cyan-500/20">
        <h2 class="text-xl font-bold text-cyan-400 mb-4">历史聊天记录</h2>
        <div v-if="isLoadingHistory" class="text-center py-4">加载中...</div>
        <div v-else-if="history.length === 0" class="text-center py-4 text-gray-400">暂无历史记录</div>
        <div v-else class="space-y-4">
          <div v-for="msg in history" :key="msg.id" class="p-4 rounded bg-gray-700/50">
            <div class="flex justify-between items-start mb-2">
              <span :class="msg.sender === 'user' ? 'text-green-400' : 'text-cyan-400'" class="font-bold">
                {{ msg.sender === 'user' ? '我' : '助手' }}
              </span>
              <span class="text-xs text-gray-500">{{ formatDate(msg.timestamp) }}</span>
            </div>
            <p class="text-gray-200 whitespace-pre-wrap">{{ msg.message }}</p>
            <div class="mt-2 flex justify-end">
              <button 
                @click="toggleFlag(msg)" 
                class="text-sm px-2 py-1 rounded"
                :class="msg.is_flagged ? 'text-yellow-400 bg-yellow-400/10' : 'text-gray-500 hover:text-gray-300'"
              >
                {{ msg.is_flagged ? '★ 已标记' : '☆ 标记' }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import axios from 'axios'

const authStore = useAuthStore()
const history = ref<any[]>([])
const isLoadingHistory = ref(false)
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const formatDate = (dateStr: string) => {
  return new Date(dateStr).toLocaleString()
}

const fetchHistory = async () => {
  isLoadingHistory.value = true
  try {
    if (authStore.isAuthenticated) {
      const response = await axios.get(`${API_BASE_URL}/api/chat/history`, {
        headers: { Authorization: `Bearer ${authStore.token}` }
      })
      history.value = response.data
    } else {
      // Load from local storage
      const savedMessages = localStorage.getItem('guest_chat_history')
      if (savedMessages) {
        const messages = JSON.parse(savedMessages)
        // Transform to display format if needed, but current storage format matches
        history.value = messages.map((m: any) => ({
          id: m.id || Date.now(),
          sender: m.role === 'assistant' ? 'ai' : 'user',
          message: m.content,
          timestamp: m.timestamp,
          is_flagged: false
        }))
      }
    }
  } catch (error) {
    console.error('Failed to fetch history', error)
  } finally {
    isLoadingHistory.value = false
  }
}

const toggleFlag = async (msg: any) => {
  if (!authStore.isAuthenticated) return // Flagging only supported for logged in users for now
  try {
    const newFlag = !msg.is_flagged
    await axios.put(`${API_BASE_URL}/api/chat/history/${msg.id}/flag`, null, {
      params: { is_flagged: newFlag },
      headers: { Authorization: `Bearer ${authStore.token}` }
    })
    msg.is_flagged = newFlag
  } catch (error) {
    console.error('Failed to toggle flag', error)
  }
}

onMounted(() => {
  if (authStore.isAuthenticated) {
    authStore.fetchUser()
  }
  fetchHistory()
})
</script>
