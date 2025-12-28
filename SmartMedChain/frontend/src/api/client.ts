import axios, { AxiosInstance } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add request interceptor
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

export interface ChatQuery {
  question: string
  k?: number
}

export interface Evidence {
  content: string
  source: string
  page: number
  score: number
}

export interface ChatResponse {
  question: string
  answer: string
  evidence: Evidence[]
}

export const chatAPI = {
  // 非流式聊天
  async chat(query: ChatQuery): Promise<ChatResponse> {
    const response = await apiClient.post<ChatResponse>('/api/chat', query)
    return response.data
  },

  // 流式聊天（返回 ReadableStream）
  async chatStream(query: ChatQuery): Promise<Response> {
    const token = localStorage.getItem('token')
    const headers: HeadersInit = {
      'Content-Type': 'application/json'
    }
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    return fetch(`${API_BASE_URL}/api/chat_stream`, {
      method: 'POST',
      headers,
      body: JSON.stringify(query)
    })
  },

  // 健康检查
  async healthCheck() {
    const response = await apiClient.get('/api/health')
    return response.data
  }
}

export default apiClient
