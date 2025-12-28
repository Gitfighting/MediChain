import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface Message {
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

export interface PatientInfo {
  name: string
  id: string
  status: 'STABLE' | 'WARNING' | 'CRITICAL'
  vitals: {
    heartRate: number
    bloodPressure: string
    temperature: number
    oxygen: number
  }
}

export const useChatStore = defineStore('chat', () => {
  const messages = ref<Message[]>([])
  const isLoading = ref(false)
  const patientInfo = ref<PatientInfo>({
    name: 'ALEX CHEN',
    id: 'P-2024-X99',
    status: 'STABLE',
    vitals: {
      heartRate: 72,
      bloodPressure: '120/80',
      temperature: 36.5,
      oxygen: 98
    }
  })

  // Load from local storage on init
  const savedMessages = localStorage.getItem('guest_chat_history')
  if (savedMessages) {
    try {
      messages.value = JSON.parse(savedMessages)
    } catch (e) {
      console.error('Failed to parse saved messages', e)
    }
  }

  const messageCount = computed(() => messages.value.length)
  const lastMessage = computed(() => messages.value[messages.value.length - 1])

  const saveToLocalStorage = () => {
    localStorage.setItem('guest_chat_history', JSON.stringify(messages.value))
  }

  const addMessage = (message: Message) => {
    messages.value.push(message)
    saveToLocalStorage()
  }

  const clearMessages = () => {
    messages.value = []
    saveToLocalStorage()
  }

  const setLoading = (loading: boolean) => {
    isLoading.value = loading
  }

  const updatePatientInfo = (info: Partial<PatientInfo>) => {
    patientInfo.value = { ...patientInfo.value, ...info }
  }

  return {
    messages,
    isLoading,
    patientInfo,
    messageCount,
    lastMessage,
    addMessage,
    clearMessages,
    setLoading,
    updatePatientInfo,
    saveToLocalStorage
  }
})
