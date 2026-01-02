<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed, watch, nextTick, onActivated } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import {
  Upload, FileText, Trash2, CheckCircle2,
  Database, Search, User, Bell, FileType,
  Sun, Moon, MoreVertical, Filter, ArrowUpRight,
  Activity, MessageSquare, Sparkles,
  LayoutList, LayoutGrid, X, AlertTriangle, Loader2
} from 'lucide-vue-next'
import { useDocumentsStore, type DocFile, type DocChunk } from '../stores/documents'
import { useAuthStore } from '../stores/auth'
import LoginModal from '../components/auth/LoginModal.vue'

// --- 1. 图标组件 (复用首页风格) ---
const DatabaseIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"></ellipse><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path></svg>` }
const MessageCircleIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path></svg>` }
const ActivityIcon = { template: `<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>` }

// --- 2. 数据与类型 ---
// 使用 Pinia Store 管理文档状态
const documentsStore = useDocumentsStore()
const authStore = useAuthStore()
const router = useRouter()

const isDarkMode = ref(true) // 默认深色模式
const searchQuery = ref('')
const filterStatus = ref('all')
const viewMode = ref<'list' | 'grid'>('list')
const isDragging = ref(false)
const vectorChartRef = ref<HTMLElement | null>(null)
let vectorChart: echarts.ECharts | null = null

// UI 状态
const selectedFileChunks = ref<DocChunk[]>([])
const showChunksModal = ref(false)
const currentFile = ref<DocFile | null>(null)
const showLoginModal = ref(false)
const showDeleteModal = ref(false)
const fileToDelete = ref<DocFile | null>(null)
const deletingFileId = ref<string | null>(null)
// 使用 state 保存未登录时的文件列表，因为 FileList 无法直接持久化，KeepAlive 可以保持组件状态
const pendingUploadFiles = ref<FileList | null>(null)

// 通知消息
interface Notification {
  id: number
  type: 'success' | 'error' | 'info'
  message: string
}
const notifications = ref<Notification[]>([])
let notificationId = 0

const showNotification = (type: 'success' | 'error' | 'info', message: string) => {
  const id = ++notificationId
  notifications.value.push({ id, type, message })
  setTimeout(() => {
    notifications.value = notifications.value.filter(n => n.id !== id)
  }, 4000)
}

// --- 3. 逻辑处理 ---
// 使用 store 的计算属性
const filteredFiles = computed(() => {
  return documentsStore.filteredFiles(searchQuery.value, filterStatus.value)
})

const stats = computed(() => documentsStore.stats)

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  nextTick(() => updateChartTheme()) // 确保 DOM 更新后刷新图表
}

const formatSize = (bytes: number) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// API Base URL
const API_BASE = 'http://localhost:8000/api'

// 获取文档列表
const fetchDocuments = async () => {
  documentsStore.setLoading(true)
  try {
    const headers: HeadersInit = {}
    if (authStore.token) {
      headers['Authorization'] = `Bearer ${authStore.token}`
    }

    const res = await fetch(`${API_BASE}/documents`, { headers })
    if (res.ok) {
      const docs = await res.json()
      const serverFiles = docs.map((d: any) => ({
        id: d.source,
        name: d.source,
        size: d.file_size || 0,
        type: d.file_type || d.source.split('.').pop()?.toLowerCase() || 'unknown',
        uploadTime: d.upload_time ? new Date(d.upload_time).toLocaleString() : new Date().toLocaleString(),
        status: d.status || 'completed' as const,
        progress: 100,
        category: d.category || 'General' as const,
        vectorCount: d.chunks
      }))

      // 合并服务器数据和本地上传中的数据
      documentsStore.mergeFiles(serverFiles)
    } else if (res.status === 401) {
      showNotification('error', '请先登录后查看文档')
    }
  } catch (e) {
    console.error("Failed to fetch documents", e)
  } finally {
    documentsStore.setLoading(false)
  }
}

// 恢复状态逻辑
const handleAvatarClick = () => {
  if (authStore.isAuthenticated) {
    router.push({ name: 'UserProfile' })
  } else {
    router.push({ name: 'Login' })
  }
}

onActivated(() => {
  if (authStore.isAuthenticated && pendingUploadFiles.value) {
    handleFiles(pendingUploadFiles.value)
    pendingUploadFiles.value = null
    showNotification('success', '登录成功，正在继续上传...')
  }
})

// 上传文件
const handleFiles = async (fileList: FileList) => {
  if (!authStore.isAuthenticated) {
    pendingUploadFiles.value = fileList
    showLoginModal.value = true
    return
  }

  Array.from(fileList).forEach(async (file) => {
    const newFile: DocFile = {
      id: `${Date.now()}_${file.name}`, // 使用时间戳确保唯一性
      name: file.name,
      size: file.size,
      type: file.name.split('.').pop()?.toLowerCase() || 'unknown',
      uploadTime: new Date().toLocaleString(),
      status: 'uploading',
      progress: 0,
      category: 'General'
    }

    // 立即添加到 store 并持久化
    documentsStore.addFile(newFile)

    const formData = new FormData()
    formData.append('file', file)

    try {
      // 模拟进度
      const progressInterval = setInterval(() => {
        if (newFile.progress < 90) {
          newFile.progress += 10
          documentsStore.updateFile(newFile.id, { progress: newFile.progress })
        }
      }, 200)

      const res = await fetch(`${API_BASE}/documents/upload`, {
        method: 'POST',
        body: formData,
        headers: {
          'Authorization': `Bearer ${authStore.token}`
        }
      })

      clearInterval(progressInterval)

      if (res.ok) {
        const result = await res.json()
        // 更新文件状态
        documentsStore.updateFile(newFile.id, {
          progress: 100,
          status: 'completed',
          vectorCount: result.details.chunks
        })
        showNotification('success', `✅ 文档 "${file.name}" 上传成功！已生成 ${result.details.chunks} 个向量切片`)
      } else {
        const errorData = await res.json().catch(() => ({ detail: '未知错误' }))
        documentsStore.updateFile(newFile.id, {
          status: 'error',
          progress: 0
        })
        showNotification('error', `❌ 上传失败: ${errorData.detail || res.statusText}`)
      }
    } catch (e) {
      documentsStore.updateFile(newFile.id, {
        status: 'error',
        progress: 0
      })
      console.error(e)
      showNotification('error', `❌ 上传失败: ${e instanceof Error ? e.message : '网络错误'}`)
    }
  })
}

// 删除文件预处理
const deleteFile = (file: DocFile) => {
  fileToDelete.value = file
  showDeleteModal.value = true
}

// 确认删除逻辑
  const confirmDelete = async () => {
  if (!fileToDelete.value) return

  const file = fileToDelete.value
  deletingFileId.value = file.id

  // 记录操作日志
  console.log('[Audit Log]', {
    action: 'DELETE_DOCUMENT',
    fileId: file.id,
    fileName: file.name,
    operator: authStore.user?.username || 'unknown',
    timestamp: new Date().toISOString()
  })

    try {
      // If the file is still a local uploading/pending item, just remove it locally without calling backend
      if (file.status === 'uploading' || file.status === 'pending') {
        documentsStore.removeFile(file.id)
        showNotification('success', `本地文件 "${file.name}" 已移除`)
        showDeleteModal.value = false
        fileToDelete.value = null
        return
      }

      // For server-side files, use `file.id` which is mapped to backend `source`
      const source = encodeURIComponent(file.id)
      const res = await fetch(`${API_BASE}/documents/${source}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${authStore.token}`
        }
      })

      if (res.ok) {
      const result = await res.json()

      // 1. 立即更新本地状态
      documentsStore.removeFile(file.id)

      // 2. 显示成功提示（含详细信息）
      const details = result.details
      let message = `✅ 文档 "${file.name}" 已删除\n`
      message += `📊 数据库: ${details.database ? '已清除' : '未找到'}\n`
      message += `📁 物理文件: ${details.physical_file ? '已删除' : '未找到'}\n`
      message += `🔍 向量索引: ${result.note || '已更新'}`

      showNotification('success', message)

      // 3. 关闭模态框
      showDeleteModal.value = false
      fileToDelete.value = null

      // 4. 如果向量库在后台处理，3秒后刷新列表
      if (result.note && result.note.includes('后台')) {
        setTimeout(() => {
          fetchDocuments()
        }, 3000)
      }
      } else {
      const errorData = await res.json().catch(() => ({ detail: '未知错误' }))
      throw new Error(errorData.detail || 'Server returned ' + res.status)
    }
  } catch (e) {
    console.error('Delete failed:', e)
    showNotification('error', `❌ 删除失败: ${e instanceof Error ? e.message : '网络错误'}`)
  } finally {
    deletingFileId.value = null
  }
}

// 查看向量切片
  const viewVectors = async (file: DocFile) => {
    currentFile.value = file
    showChunksModal.value = true
    selectedFileChunks.value = []

    try {
      // Use file.id (backend `source`) for chunk retrieval; local files won't have server chunks
      if (file.status === 'uploading' || file.status === 'pending') return
      const source = encodeURIComponent(file.id)
      const res = await fetch(`${API_BASE}/documents/${source}/chunks`)
      if (res.ok) {
        selectedFileChunks.value = await res.json()
      }
    } catch (e) {
      console.error(e)
    }
  }

// --- 4. ECharts 向量可视化 ---
const initVectorChart = () => {
  if (!vectorChartRef.value) return
  vectorChart = echarts.init(vectorChartRef.value)
  updateChartTheme()
}

const updateChartTheme = () => {
  if (!vectorChart) return
  const data = []
  const colors = ['#3b82f6', '#10b981', '#f59e0b', '#ec4899']
  // Mock visualization data based on real count if possible, but random is fine for UI effect
  for (let i = 0; i < 60; i++) {
    const category = Math.floor(Math.random() * 4)
    data.push([Math.random() * 100, Math.random() * 100, category, Math.random() * 20 + 5])
  }

  const option = {
    backgroundColor: 'transparent',
    grid: { top: 0, bottom: 0, left: 0, right: 0 },
    xAxis: { show: false, min: 0, max: 100 },
    yAxis: { show: false, min: 0, max: 100 },
    series: [{
      type: 'scatter',
      symbolSize: (data: any) => data[3],
      data: data,
      itemStyle: {
        color: (params: any) => colors[params.data[2]],
        shadowBlur: 15,
        shadowColor: isDarkMode.value ? 'rgba(59,130,246,0.6)' : 'rgba(59,130,246,0.2)',
        opacity: isDarkMode.value ? 0.8 : 0.6
      },
      animationDelay: (idx: number) => idx * 10
    }]
  }
  vectorChart.setOption(option)
}

const handleResize = () => vectorChart?.resize()
watch(isDarkMode, updateChartTheme)

onMounted(() => {
  initVectorChart()
  window.addEventListener('resize', handleResize)
  fetchDocuments()
})
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  vectorChart?.dispose()
})
</script>

<template>
  <div
    class="h-screen w-full transition-colors duration-500 ease-in-out font-sans flex flex-col overflow-hidden relative selection:bg-cyan-500/30"
    :class="isDarkMode ? 'bg-[#0b101b] text-slate-200' : 'bg-[#f8fafc] text-slate-800'">

    <!-- 动态背景光效 -->
    <div class="fixed inset-0 pointer-events-none overflow-hidden z-0">
      <div
        class="absolute top-[-20%] left-[0%] w-[1000px] h-[800px] rounded-full blur-[140px] opacity-30 transition-colors duration-700"
        :class="isDarkMode ? 'bg-blue-700/20' : 'bg-blue-300/40'"></div>
      <div
        class="absolute bottom-[-20%] right-[0%] w-[800px] h-[800px] rounded-full blur-[120px] opacity-30 transition-colors duration-700"
        :class="isDarkMode ? 'bg-cyan-800/20' : 'bg-cyan-300/40'"></div>
    </div>

    <!-- 顶部导航栏 -->
    <header class="h-[64px] w-full flex-none relative z-50 backdrop-blur-xl border-b transition-colors duration-300"
      :class="isDarkMode ? 'bg-[#0b101b]/80 border-white/5' : 'bg-white/80 border-slate-200'">
      <div class="h-full w-full max-w-[1920px] mx-auto px-6 flex items-center justify-between gap-4">

        <!-- 左侧 Logo -->
        <div class="flex items-center gap-4">
          <div class="flex items-center gap-3">
            <div class="w-8 h-8 rounded-full flex items-center justify-center shadow-lg transition-all" :class="isDarkMode
              ? 'bg-gradient-to-tr from-cyan-400 to-purple-500 shadow-cyan-500/20'
              : 'bg-gradient-to-tr from-blue-500 to-cyan-400 shadow-blue-500/20'">
              <svg width="18" height="18" viewBox="0 0 24 24" stroke="white" stroke-width="2.5" fill="none">
                <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"></path>
              </svg>
            </div>
            <div class="flex flex-col">
              <span class="text-[18px] font-bold tracking-tight leading-none whitespace-nowrap"
                :class="isDarkMode ? 'bg-clip-text text-transparent bg-gradient-to-r from-white to-slate-400' : 'text-slate-900'">
                智医链·全息健康助手
              </span>
              <span class="text-[10px] font-bold tracking-widest uppercase opacity-50 mt-0.5">医学知识库</span>
            </div>
          </div>
        </div>

        <!-- 中间留空 -->
        <div class="flex-1"></div>

        <!-- 右侧按钮组 -->
        <div class="flex items-center gap-3 flex-shrink-0">
          <router-link to="/knowledge-base"
            class="hidden md:flex items-center justify-center gap-2 px-4 py-2 rounded-full transition-all border group"
            :class="isDarkMode
              ? 'bg-slate-800 text-white border-white/10 shadow-lg shadow-black/20'
              : 'bg-white text-blue-600 border-blue-100 shadow-sm'">
            <component :is="DatabaseIcon" class="w-4 h-4" />
            <span class="text-sm font-bold">知识库</span>
          </router-link>

          <router-link to="/wearable"
            class="flex items-center justify-center gap-2 px-3 py-2 rounded-full transition-all group" :class="isDarkMode
              ? 'hover:bg-slate-800 text-slate-400 hover:text-white'
              : 'hover:bg-slate-100 text-slate-500 hover:text-slate-900'">
            <component :is="ActivityIcon" class="w-4 h-4" />
            <span class="text-sm font-bold hidden md:inline">可穿戴</span>
          </router-link>

          <router-link to="/personal-health-record"
            class="flex items-center justify-center gap-2 px-3 py-2 rounded-full transition-all group" :class="isDarkMode
              ? 'hover:bg-slate-800 text-slate-400 hover:text-white'
              : 'hover:bg-slate-100 text-slate-500 hover:text-slate-900'">
            <component :is="ActivityIcon" class="w-4 h-4" />
            <span class="text-sm font-bold hidden md:inline">健康档案</span>
          </router-link>

          <router-link to="/qa"
            class="flex items-center justify-center gap-2 px-3 py-2 rounded-full transition-all group" :class="isDarkMode
              ? 'hover:bg-slate-800 text-slate-400 hover:text-white'
              : 'hover:bg-slate-100 text-slate-500 hover:text-slate-900'">
            <component :is="MessageCircleIcon" class="w-4 h-4" />
            <span class="text-sm font-bold hidden md:inline">问答室</span>
          </router-link>

          <router-link to="/sereniq"
            class="flex items-center justify-center gap-2 px-3 py-2 rounded-full transition-all group" :class="isDarkMode
              ? 'hover:bg-slate-800 text-slate-400 hover:text-white'
              : 'hover:bg-slate-100 text-slate-500 hover:text-slate-900'">
            <component :is="ActivityIcon" class="w-4 h-4" />
            <span class="text-sm font-bold hidden md:inline">SerenIQ</span>
          </router-link>

          <div class="h-6 w-[1px] mx-1 opacity-20" :class="isDarkMode ? 'bg-white' : 'bg-black'"></div>

          <!-- 主题切换 -->
          <button @click="toggleTheme"
            class="w-9 h-9 rounded-full flex items-center justify-center transition-all border" :class="isDarkMode
              ? 'bg-white/5 border-white/10 hover:bg-white/10 text-slate-300'
              : 'bg-white border-slate-200 hover:bg-slate-50 text-slate-600 shadow-sm'">
            <Sun v-if="!isDarkMode" class="w-4 h-4" />
            <Moon v-else class="w-4 h-4" />
          </button>

          <!-- 用户头像 -->
          <button @click="handleAvatarClick"
            class="w-9 h-9 rounded-full flex items-center justify-center transition-all border overflow-hidden" :class="isDarkMode
              ? 'bg-white/5 border-white/10 hover:bg-white/10 text-slate-300'
              : 'bg-white border-slate-200 hover:bg-slate-50 text-slate-600 shadow-sm'">
             <User class="w-4 h-4" />
          </button>
        </div>
      </div>
    </header>

    <!-- 主内容区域: 左右布局 -->
    <main class="flex-1 w-full max-w-[1920px] mx-auto px-6 md:px-8 py-8 relative z-10 flex gap-8 min-h-0">

      <!-- Login Modal -->
      <LoginModal v-model="showLoginModal" />

      <!-- 左侧边栏: 数据 & 上传 (固定宽度) -->
      <aside class="w-[320px] flex-shrink-0 flex flex-col gap-6 h-full min-h-0">

        <!-- 向量空间可视化卡片 -->
        <div
          class="h-[300px] rounded-[24px] border backdrop-blur-xl relative overflow-hidden group shadow-lg transition-all duration-300"
          :class="isDarkMode
            ? 'bg-[#1e293b]/40 border-white/10 hover:border-blue-500/30'
            : 'bg-white/60 border-slate-200 hover:border-blue-300 shadow-blue-100'">
          <!-- 统计文本 -->
          <div class="absolute top-6 left-6 z-20 pointer-events-none">
            <h2 class="text-xs font-bold uppercase tracking-widest opacity-60">向量空间</h2>
            <div class="text-3xl font-bold mt-2 tracking-tight font-mono flex items-baseline gap-1">
              {{ stats.vectorCount.toLocaleString() }}
              <span class="text-xs font-normal opacity-50">pts</span>
            </div>
            <div class="mt-2 flex items-center gap-2">
              <span
                class="text-[10px] px-2 py-0.5 rounded-full font-bold bg-emerald-500/10 text-emerald-500 border border-emerald-500/20">
                {{ stats.completed }} 已索引
              </span>
            </div>
          </div>

          <!-- ECharts 容器 -->
          <div class="absolute inset-0 pt-10 pl-6 z-10">
            <div ref="vectorChartRef"
              class="w-full h-full opacity-80 transition-transform duration-700 ease-out group-hover:scale-105"></div>
          </div>

          <div class="absolute bottom-0 inset-x-0 h-16 bg-gradient-to-t pointer-events-none"
            :class="isDarkMode ? 'from-[#0b101b]/50' : 'from-white/50'"></div>
        </div>

        <!-- 上传区域 -->
        <div
          class="flex-1 rounded-[24px] border border-dashed backdrop-blur-sm transition-all duration-300 flex flex-col items-center justify-center text-center p-6 cursor-pointer relative overflow-hidden group"
          :class="[
            isDragging
              ? (isDarkMode ? 'bg-blue-500/10 border-blue-400' : 'bg-blue-50 border-blue-500')
              : (isDarkMode ? 'bg-[#1e293b]/20 border-white/10 hover:bg-[#1e293b]/40 hover:border-white/20' : 'bg-white/50 border-slate-300 hover:bg-white hover:border-blue-400')
          ]" @dragover.prevent="isDragging = true" @dragleave.prevent="isDragging = false"
          @drop.prevent="handleFiles($event.dataTransfer!.files); isDragging = false">
          <!-- 光晕背景 -->
          <div
            class="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
            :class="isDarkMode ? 'bg-gradient-to-br from-blue-500/5 to-transparent' : 'bg-gradient-to-br from-blue-100/30 to-transparent'">
          </div>

          <div
            class="w-14 h-14 rounded-2xl flex items-center justify-center mb-4 transition-transform duration-300 group-hover:scale-110 shadow-lg relative z-10"
            :class="isDarkMode ? 'bg-gradient-to-br from-slate-700 to-slate-800 border border-white/5' : 'bg-white border border-slate-100'">
            <Upload class="w-6 h-6" :class="isDarkMode ? 'text-blue-400' : 'text-blue-600'" />
          </div>
          <h3 class="text-sm font-bold mb-1 relative z-10">上传文档</h3>
          <p class="text-xs opacity-50 leading-relaxed max-w-[180px] relative z-10">
            支持 PDF, MD, TXT, JSONL<br>最大 100MB
          </p>
          <input type="file" class="absolute inset-0 opacity-0 cursor-pointer z-20" multiple
            @change="handleFiles(($event.target as HTMLInputElement).files!)" />
        </div>
      </aside>

      <!-- 右侧内容: 文档列表 (Item 模式) -->
      <section class="flex-1 flex flex-col min-w-0 h-full relative">

        <!-- 工具栏 -->
        <div class="flex items-center justify-between mb-6 flex-shrink-0 gap-4">
          <!-- 搜索框 -->
          <div class="flex-1 max-w-2xl relative group">
            <Search
              class="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 opacity-40 transition-opacity group-focus-within:opacity-100 group-focus-within:text-blue-500" />
            <input v-model="searchQuery" type="text" placeholder="按名称、内容或标签搜索文档..."
              class="w-full h-11 pl-11 pr-4 rounded-xl text-sm font-medium transition-all outline-none border" :class="isDarkMode
                ? 'bg-[#151b28]/60 border-white/10 focus:bg-[#1e293b] focus:border-blue-500/50 text-white placeholder-white/20'
                : 'bg-white border-slate-200 focus:border-blue-400 text-slate-900 placeholder-slate-400 shadow-sm'" />
          </div>

          <!-- 筛选与视图 -->
          <div class="flex items-center gap-3">
            <div class="flex p-1 rounded-xl border"
              :class="isDarkMode ? 'bg-[#151b28]/60 border-white/5' : 'bg-white border-slate-200'">
              <button v-for="s in ['all', 'completed', 'processing']" :key="s" @click="filterStatus = s"
                class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all capitalize" :class="filterStatus === s
                  ? (isDarkMode ? 'bg-slate-700 text-white shadow-sm' : 'bg-slate-100 text-blue-600')
                  : 'opacity-50 hover:opacity-100'">
                {{ s === 'all' ? '全部' : s === 'completed' ? '已完成' : '处理中' }}
              </button>
            </div>

            <div class="w-[1px] h-6 bg-current opacity-10 mx-1"></div>

            <div class="flex p-1 rounded-xl border"
              :class="isDarkMode ? 'bg-[#151b28]/60 border-white/5' : 'bg-white border-slate-200'">
              <button @click="viewMode = 'list'" class="p-1.5 rounded-lg transition-colors"
                :class="viewMode === 'list' ? (isDarkMode ? 'bg-slate-700 text-white' : 'bg-slate-100 text-blue-600') : 'opacity-40 hover:opacity-100'">
                <LayoutList class="w-4 h-4" />
              </button>
              <button @click="viewMode = 'grid'" class="p-1.5 rounded-lg transition-colors"
                :class="viewMode === 'grid' ? (isDarkMode ? 'bg-slate-700 text-white' : 'bg-slate-100 text-blue-600') : 'opacity-40 hover:opacity-100'">
                <LayoutGrid class="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>

        <!-- 列表容器 -->
        <div class="flex-1 overflow-y-auto custom-scrollbar pr-2 -mr-2 pb-4">

          <!-- 列表视图 (List Item Style) -->
          <div v-if="viewMode === 'list'" class="flex flex-col gap-3">
            <div v-for="file in filteredFiles" :key="file.id"
              class="group relative flex items-center gap-5 px-5 py-4 rounded-2xl border transition-all duration-300 backdrop-blur-sm"
              :class="isDarkMode
                ? 'bg-[#1e293b]/40 border-white/5 hover:border-blue-500/30 hover:bg-[#1e293b]/60'
                : 'bg-white/90 border-slate-100 hover:border-blue-300 hover:shadow-lg hover:shadow-blue-500/5'">
              <!-- 图标 -->
              <div
                class="w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 transition-transform group-hover:scale-105 shadow-sm"
                :class="[
                  file.type === 'pdf' ? (isDarkMode ? 'bg-red-500/10 text-red-400' : 'bg-red-50 text-red-500') :
                    file.type === 'doc' ? (isDarkMode ? 'bg-blue-500/10 text-blue-400' : 'bg-blue-50 text-blue-600') :
                      (isDarkMode ? 'bg-slate-700 text-slate-300' : 'bg-slate-100 text-slate-500')
                ]">
                <FileType v-if="['pdf', 'doc', 'docx'].includes(file.type)" class="w-6 h-6" />
                <FileText v-else class="w-6 h-6" />
              </div>

              <!-- 信息主体 -->
              <div class="flex-1 min-w-0 grid grid-cols-12 gap-4 items-center">
                <div class="col-span-5 min-w-0">
                  <h3 class="text-sm font-bold truncate mb-1" :class="isDarkMode ? 'text-slate-200' : 'text-slate-800'">
                    {{ file.name }}
                  </h3>
                  <div class="flex items-center gap-2">
                    <span class="text-[10px] px-1.5 py-0.5 rounded border font-bold uppercase tracking-wider opacity-60"
                      :class="isDarkMode ? 'border-white/10 bg-white/5' : 'border-slate-200 bg-slate-50'">
                      {{ file.category }}
                    </span>
                  </div>
                </div>

                <div class="col-span-3 text-xs opacity-50 font-medium flex flex-col gap-0.5">
                  <span>{{ formatSize(file.size) }}</span>
                  <span>{{ file.uploadTime }}</span>
                </div>

                <!-- 状态 -->
                <div class="col-span-4 flex flex-col items-end gap-1">
                  <div class="flex items-center gap-1.5">
                    <div class="w-2 h-2 rounded-full" :class="[
                      file.status === 'completed' ? 'bg-emerald-500 shadow-[0_0_6px_rgba(16,185,129,0.5)]' :
                        file.status === 'error' ? 'bg-red-500' : 'bg-blue-500 animate-pulse'
                    ]"></div>
                    <span class="text-xs font-bold"
                      :class="file.status === 'completed' ? 'text-emerald-500' : (file.status === 'error' ? 'text-red-500' : 'text-blue-400')">
                      {{ file.status === 'completed' ? '已索引' : file.status === 'error' ? '失败' : '处理中' }}
                    </span>
                  </div>
                  <div v-if="file.status !== 'completed' && file.status !== 'error'"
                    class="w-24 h-1 bg-slate-700/50 rounded-full mt-1 overflow-hidden">
                    <div class="h-full bg-blue-500 rounded-full" :style="{ width: file.progress + '%' }"></div>
                  </div>
                </div>
              </div>

              <!-- 操作按钮 (悬停显示) -->
              <div
                class="flex items-center gap-2 pl-4 border-l opacity-0 group-hover:opacity-100 transition-all duration-300 transform translate-x-2 group-hover:translate-x-0"
                :class="isDarkMode ? 'border-white/10' : 'border-slate-200'">
                <button class="p-2 rounded-lg transition-colors hover:scale-105"
                  :class="isDarkMode ? 'hover:bg-blue-500/20 text-blue-400' : 'hover:bg-blue-50 text-blue-600'"
                  title="View Vectors"
                  @click="viewVectors(file)">
                  <Database class="w-4 h-4" />
                </button>
                <button class="p-2 rounded-lg transition-colors hover:scale-105"
                  :class="isDarkMode ? 'hover:bg-red-500/20 text-red-400' : 'hover:bg-red-50 text-red-500'"
                  title="Delete"
                  @click="deleteFile(file)"
                  :disabled="deletingFileId === file.id">
                  <Loader2 v-if="deletingFileId === file.id" class="w-4 h-4 animate-spin" />
                  <Trash2 v-else class="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>

          <!-- 网格视图 -->
          <div v-else class="grid grid-cols-1 md:grid-cols-2 2xl:grid-cols-3 gap-5">
            <div v-for="file in filteredFiles" :key="file.id"
              class="group relative rounded-2xl border p-5 transition-all duration-300 hover:shadow-xl flex flex-col h-[200px]"
              :class="isDarkMode
                ? 'bg-[#1e293b]/40 border-white/5 hover:border-blue-500/40 hover:bg-[#1e293b]/60'
                : 'bg-white border-slate-200 hover:border-blue-300 hover:shadow-blue-500/5'">
              <div class="flex justify-between items-start mb-4">
                <div class="p-3 rounded-xl" :class="[
                  file.type === 'pdf' ? (isDarkMode ? 'bg-red-500/10 text-red-400' : 'bg-red-50 text-red-500') :
                    (isDarkMode ? 'bg-slate-700 text-slate-300' : 'bg-slate-100 text-slate-500')
                ]">
                  <FileType class="w-6 h-6" />
                </div>
                <button class="p-1 rounded hover:bg-white/10 text-slate-400" @click="viewVectors(file)">
                  <MoreVertical class="w-5 h-5" />
                </button>
              </div>

              <h3 class="text-base font-bold mb-2 line-clamp-2 leading-tight"
                :class="isDarkMode ? 'text-slate-100' : 'text-slate-900'">
                {{ file.name }}
              </h3>

              <div class="mt-auto pt-4 flex items-center justify-between border-t"
                :class="isDarkMode ? 'border-white/5' : 'border-slate-100'">
                <span class="text-xs opacity-50">{{ formatSize(file.size) }}</span>
                <div v-if="file.status === 'completed'"
                  class="flex items-center gap-1.5 text-xs font-bold text-emerald-500">
                  <CheckCircle2 class="w-3.5 h-3.5" /> 已索引
                </div>
              </div>
            </div>
          </div>

        </div>
      </section>

    </main>

    <!-- 向量切片查看模态框 -->
    <div v-if="showChunksModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div class="w-full max-w-4xl h-[80vh] rounded-2xl flex flex-col border shadow-2xl overflow-hidden"
        :class="isDarkMode ? 'bg-[#0f172a] border-white/10' : 'bg-white border-slate-200'">

        <div class="flex items-center justify-between p-6 border-b"
          :class="isDarkMode ? 'border-white/10' : 'border-slate-200'">
          <h2 class="text-xl font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">
            向量切片：{{ currentFile?.name }}
          </h2>
          <button @click="showChunksModal = false"
            class="p-2 rounded-lg transition-colors hover:bg-slate-500/20">
            <X class="w-6 h-6" />
          </button>
        </div>

        <div class="flex-1 overflow-y-auto p-6 custom-scrollbar space-y-4">
          <div v-if="selectedFileChunks.length === 0" class="text-center py-10 opacity-50">
            加载中...
          </div>
          <div v-for="(chunk, index) in selectedFileChunks" :key="chunk.id"
            class="p-4 rounded-xl border transition-all"
            :class="isDarkMode ? 'bg-[#1e293b]/50 border-white/5 hover:border-blue-500/30' : 'bg-slate-50 border-slate-200'">
            <div class="flex items-center justify-between mb-2">
              <span class="text-xs font-mono opacity-50">Chunk #{{ index + 1 }}</span>
              <span class="text-xs font-bold px-2 py-0.5 rounded bg-blue-500/10 text-blue-500">
                Page {{ chunk.metadata.page }}
              </span>
            </div>
            <p class="text-sm leading-relaxed whitespace-pre-wrap font-serif"
              :class="isDarkMode ? 'text-slate-300' : 'text-slate-700'">
              {{ chunk.content }}
            </p>
          </div>
        </div>

      </div>
    </div>

    <!-- 删除确认模态框 -->
    <div v-if="showDeleteModal" class="fixed inset-0 z-[150] flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in duration-200">
      <div class="w-full max-w-md rounded-2xl p-6 border shadow-2xl scale-100 transition-all"
           :class="isDarkMode ? 'bg-[#0f172a] border-white/10' : 'bg-white border-slate-200'">

        <div class="flex flex-col items-center text-center gap-4">
          <div class="w-12 h-12 rounded-full flex items-center justify-center"
               :class="isDarkMode ? 'bg-red-500/10 text-red-400' : 'bg-red-50 text-red-500'">
            <AlertTriangle class="w-6 h-6" />
          </div>

          <div class="space-y-2">
            <h3 class="text-lg font-bold" :class="isDarkMode ? 'text-white' : 'text-slate-900'">
              确认删除
            </h3>
            <p class="text-sm opacity-70 leading-relaxed max-w-[280px] mx-auto"
               :class="isDarkMode ? 'text-slate-300' : 'text-slate-600'">
              确定要删除 <span class="font-bold text-red-500">{{ fileToDelete?.name }}</span> 吗？此操作无法撤销，将删除所有相关的向量数据。
            </p>
          </div>

          <div class="flex items-center gap-3 w-full mt-2">
            <button @click="showDeleteModal = false"
                    class="flex-1 px-4 py-2.5 rounded-xl text-sm font-bold transition-colors"
                    :class="isDarkMode ? 'bg-slate-800 hover:bg-slate-700 text-slate-300' : 'bg-slate-100 hover:bg-slate-200 text-slate-600'"
                    :disabled="deletingFileId !== null">
              取消
            </button>
            <button @click="confirmDelete"
                    class="flex-1 px-4 py-2.5 rounded-xl text-sm font-bold bg-red-500 hover:bg-red-600 text-white shadow-lg shadow-red-500/20 transition-all flex items-center justify-center gap-2"
                    :disabled="deletingFileId !== null">
              <Loader2 v-if="deletingFileId !== null" class="w-4 h-4 animate-spin" />
              <span>{{ deletingFileId !== null ? '删除中...' : '删除文档' }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 通知消息容器 -->
    <div class="fixed top-20 right-6 z-[200] flex flex-col gap-3 pointer-events-none">
      <transition-group name="notification">
        <div v-for="notification in notifications" :key="notification.id"
          class="pointer-events-auto min-w-[320px] max-w-md px-5 py-4 rounded-xl shadow-2xl backdrop-blur-xl border flex items-start gap-3 animate-slide-in"
          :class="[
            notification.type === 'success'
              ? (isDarkMode ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400' : 'bg-emerald-50 border-emerald-200 text-emerald-700')
              : notification.type === 'error'
              ? (isDarkMode ? 'bg-red-500/10 border-red-500/30 text-red-400' : 'bg-red-50 border-red-200 text-red-700')
              : (isDarkMode ? 'bg-blue-500/10 border-blue-500/30 text-blue-400' : 'bg-blue-50 border-blue-200 text-blue-700')
          ]">
          <!-- 图标 -->
          <div class="flex-shrink-0 mt-0.5">
            <svg v-if="notification.type === 'success'" class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
            </svg>
            <svg v-else-if="notification.type === 'error'" class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
            </svg>
            <svg v-else class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
              <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/>
            </svg>
          </div>
          <!-- 消息 -->
          <p class="text-sm font-medium leading-relaxed flex-1">{{ notification.message }}</p>
        </div>
      </transition-group>
    </div>

  </div>
</template>

<style scoped>
/* 通知动画 */
.notification-enter-active {
  animation: slide-in 0.3s ease-out;
}

.notification-leave-active {
  animation: slide-out 0.3s ease-in;
}

@keyframes slide-in {
  from {
    transform: translateX(400px);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

@keyframes slide-out {
  from {
    transform: translateX(0);
    opacity: 1;
  }
  to {
    transform: translateX(400px);
    opacity: 0;
  }
}

.custom-scrollbar::-webkit-scrollbar {
  width: 5px;
}

.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(156, 163, 175, 0.2);
  border-radius: 10px;
}

.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgba(156, 163, 175, 0.4);
}
</style>
