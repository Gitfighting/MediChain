import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface HealthMetrics {
  heartRate: number
  bpSystolic: number
  bpDiastolic: number
  spO2: number
  steps: number
  calories: number
  sleepDuration: number // in hours
  waterIntake: number // in ml
  standHours: number
  lastUpdated: number
}

export interface DeviceInfo {
  id: string
  name: string
  type: 'Apple' | 'Xiaomi' | 'Huawei' | 'Other'
  batteryLevel: number
  status: 'connected' | 'disconnected' | 'syncing'
}

export const useWearableStore = defineStore('wearable', () => {
  // 状态
  const device = ref<DeviceInfo | null>(null)
  const isScanning = ref(false)
  
  // 实时指标
  const metrics = ref<HealthMetrics>({
    heartRate: 75,
    bpSystolic: 120,
    bpDiastolic: 80,
    spO2: 98,
    steps: 8432,
    calories: 420,
    sleepDuration: 7.2,
    waterIntake: 1200,
    standHours: 8,
    lastUpdated: Date.now()
  })

  // 历史数据队列 (用于图表)
  const heartRateHistory = ref<{time: string, value: number}[]>([])
  
  // 异常报警计算
  const alerts = computed(() => {
    const list = []
    if (metrics.value.heartRate > 100) list.push({ type: 'danger', msg: '心率过高' })
    if (metrics.value.spO2 < 95) list.push({ type: 'warning', msg: '血氧偏低' })
    if (metrics.value.bpSystolic > 140) list.push({ type: 'danger', msg: '血压异常' })
    return list
  })

  // 模拟蓝牙连接
  const connectDevice = async (type: DeviceInfo['type']) => {
    isScanning.value = true
    return new Promise((resolve) => {
      setTimeout(() => {
        device.value = {
          id: 'DEV-' + Math.floor(Math.random() * 10000),
          name: `${type} Watch Series`,
          type,
          batteryLevel: 85,
          status: 'connected'
        }
        isScanning.value = false
        resolve(true)
      }, 2000)
    })
  }

  const disconnectDevice = () => {
    device.value = null
    heartRateHistory.value = []
  }

  // 模拟接收实时数据流
  const updateMetrics = () => {
    if (!device.value) return

    // 模拟心率波动
    const randomFluctuation = Math.floor(Math.random() * 5) - 2
    metrics.value.heartRate = Math.max(60, Math.min(130, metrics.value.heartRate + randomFluctuation))
    metrics.value.lastUpdated = Date.now()

    // 存入历史
    const now = new Date()
    const timeStr = `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`
    heartRateHistory.value.push({ time: timeStr, value: metrics.value.heartRate })
    
    // 保持队列长度
    if (heartRateHistory.value.length > 50) {
      heartRateHistory.value.shift()
    }
  }

  return {
    device,
    isScanning,
    metrics,
    heartRateHistory,
    alerts,
    connectDevice,
    disconnectDevice,
    updateMetrics
  }
})