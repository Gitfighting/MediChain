import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useAuthStore } from './auth'

export interface DocFile {
  id: string
  name: string
  size: number
  type: string
  uploadTime: string
  status: 'uploading' | 'pending' | 'slicing' | 'vectorizing' | 'completed' | 'error'
  progress: number
  category: 'Clinical' | 'Research' | 'Pharma' | 'General'
  vectorCount?: number
}

export interface DocChunk {
  id: string
  content: string
  metadata: any
}

export const useDocumentsStore = defineStore('documents', () => {
  const authStore = useAuthStore()

  // State
  const files = ref<DocFile[]>([])
  const isLoading = ref(false)
  const lastFetchTime = ref<number>(0)

  // 获取存储键（区分游客和登录用户）
  const getStorageKey = () => {
    return authStore.isAuthenticated
      ? `medical_documents_${authStore.user?.username}`
      : 'medical_documents_guest'
  }

  // Load from localStorage on init
  const loadFromStorage = () => {
    const saved = localStorage.getItem(getStorageKey())
    if (saved) {
      try {
        const data = JSON.parse(saved)
        files.value = data.files || []
        lastFetchTime.value = data.lastFetchTime || 0
      } catch (e) {
        console.error('Failed to parse saved documents', e)
      }
    }
  }

  // Save to localStorage
  const saveToStorage = () => {
    const data = {
      files: files.value,
      lastFetchTime: lastFetchTime.value,
      savedAt: new Date().toISOString()
    }
    localStorage.setItem(getStorageKey(), JSON.stringify(data))
  }

  // Computed
  const stats = computed(() => ({
    total: files.value.length,
    completed: files.value.filter(f => f.status === 'completed').length,
    processing: files.value.filter(f =>
      f.status !== 'completed' && f.status !== 'error'
    ).length,
    error: files.value.filter(f => f.status === 'error').length,
    vectorCount: files.value.reduce((acc, curr) => acc + (curr.vectorCount || 0), 0)
  }))

  const getFileById = computed(() => (id: string) => {
    return files.value.find(f => f.id === id)
  })

  const filteredFiles = computed(() => (searchQuery: string, filterStatus: string) => {
    return files.value.filter(f => {
      const matchesSearch = f.name.toLowerCase().includes(searchQuery.toLowerCase())
      const matchesStatus = filterStatus === 'all' ||
                           (filterStatus === 'completed' && f.status === 'completed') ||
                           (filterStatus === 'processing' && f.status !== 'completed' && f.status !== 'error')
      return matchesSearch && matchesStatus
    })
  })

  // Actions
  const addFile = (file: DocFile) => {
    files.value.unshift(file)
    saveToStorage()
  }

  const updateFile = (id: string, updates: Partial<DocFile>) => {
    const index = files.value.findIndex(f => f.id === id)
    if (index !== -1) {
      files.value[index] = { ...files.value[index], ...updates }
      saveToStorage()
    }
  }

  const removeFile = (id: string) => {
    files.value = files.value.filter(f => f.id !== id)
    saveToStorage()
  }

  const setFiles = (newFiles: DocFile[]) => {
    files.value = newFiles
    lastFetchTime.value = Date.now()
    saveToStorage()
  }

  const mergeFiles = (serverFiles: DocFile[]) => {
    // 保留正在上传的文件状态，合并服务器返回的文件
    const uploadingFiles = files.value.filter(f =>
      f.status === 'uploading' || f.status === 'pending'
    )

    // 创建一个 Map 来快速查找
    const uploadingMap = new Map(uploadingFiles.map(f => [f.name, f]))

    // 合并逻辑：优先保留上传中的状态
    const merged = serverFiles.map(sf => {
      const uploading = uploadingMap.get(sf.name)
      return uploading || sf
    })

    // 添加服务器上没有的上传中文件
    uploadingFiles.forEach(uf => {
      if (!serverFiles.find(sf => sf.name === uf.name)) {
        merged.unshift(uf)
      }
    })

    files.value = merged
    lastFetchTime.value = Date.now()
    saveToStorage()
  }

  const clearAll = () => {
    files.value = []
    lastFetchTime.value = 0
    saveToStorage()
  }

  const setLoading = (loading: boolean) => {
    isLoading.value = loading
  }

  // 同步游客数据到登录用户
  const syncGuestData = () => {
    const guestData = localStorage.getItem('medical_documents_guest')
    if (guestData && authStore.isAuthenticated) {
      try {
        const parsed = JSON.parse(guestData)
        // 合并游客数据到当前用户
        if (parsed.files && parsed.files.length > 0) {
          files.value = [...parsed.files, ...files.value]
          saveToStorage()
          // 清除游客数据
          localStorage.removeItem('medical_documents_guest')
        }
      } catch (e) {
        console.error('Failed to sync guest data', e)
      }
    }
  }

  // 初始化时加载
  loadFromStorage()

  return {
    // State
    files,
    isLoading,
    lastFetchTime,

    // Computed
    stats,
    getFileById,
    filteredFiles,

    // Actions
    addFile,
    updateFile,
    removeFile,
    setFiles,
    mergeFiles,
    clearAll,
    setLoading,
    loadFromStorage,
    saveToStorage,
    syncGuestData
  }
})
