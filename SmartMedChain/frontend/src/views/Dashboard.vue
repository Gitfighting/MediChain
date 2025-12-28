<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import ThreeBody from '@/components/ThreeBody.vue'
import EcgCanvas from '@/components/EcgCanvas.vue'
import ChatWindow from '@/components/ChatWindow.vue'
import { useChatStore } from '@/stores/chat'

const chatStore = useChatStore()

const systemStatus = computed(() => {
  return chatStore.patientInfo.status === 'STABLE' ? 'SYSTEM NORMAL' : 'SYSTEM ALERT'
})

const statusColor = computed(() => {
  const statusColorMap = {
    STABLE: 'text-green-400 border-green-500/30 bg-green-500/20',
    WARNING: 'text-yellow-400 border-yellow-500/30 bg-yellow-500/20',
    CRITICAL: 'text-red-400 border-red-500/30 bg-red-500/20'
  }
  return statusColorMap[chatStore.patientInfo.status] || statusColorMap.STABLE
})

onMounted(() => {
  // 初始化时的一些设置
  console.log('Dashboard mounted')
})
</script>

<template>
  <div class="min-h-screen bg-slate-950 text-slate-200 p-6 font-sans overflow-hidden">
    <!-- 顶部导航栏 -->
    <header class="flex justify-between items-center mb-8 border-b border-slate-800 pb-4">
      <h1 class="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
        智医链 · 全息健康助手
      </h1>
      <div class="flex items-center gap-4">
        <span :class="`px-3 py-1 rounded text-xs border transition ${statusColor}`">
          {{ systemStatus }}
        </span>
        <div class="w-10 h-10 rounded-full bg-slate-700 border border-slate-500 flex items-center justify-center text-xs text-slate-400">
          👤
        </div>
      </div>
    </header>

    <!-- 主内容区 -->
    <div class="grid grid-cols-12 gap-6 h-[calc(100vh-140px)]">
      <!-- 左侧：3D模型和患者信息 -->
      <div class="col-span-12 lg:col-span-5 flex flex-col gap-6">
        <div class="flex-1 relative">
          <ThreeBody />
          <div class="absolute bottom-4 left-4 p-4 glass-card w-64">
            <h3 class="text-cyan-400 text-sm mb-3 font-bold">PATIENT DETAILS</h3>
            <div class="space-y-2 text-xs">
              <div class="flex justify-between">
                <span class="text-slate-400">ID:</span>
                <span class="font-mono">{{ chatStore.patientInfo.id }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">NAME:</span>
                <span>{{ chatStore.patientInfo.name }}</span>
              </div>
              <div class="flex justify-between">
                <span class="text-slate-400">STATUS:</span>
                <span :class="chatStore.patientInfo.status === 'STABLE' ? 'text-green-400' : 'text-red-400'">
                  {{ chatStore.patientInfo.status }}
                </span>
              </div>
              <div class="border-t border-slate-700 pt-2 mt-2">
                <div class="flex justify-between text-xs">
                  <span class="text-slate-400">HR:</span>
                  <span>{{ chatStore.patientInfo.vitals.heartRate }} bpm</span>
                </div>
                <div class="flex justify-between text-xs">
                  <span class="text-slate-400">BP:</span>
                  <span>{{ chatStore.patientInfo.vitals.bloodPressure }}</span>
                </div>
                <div class="flex justify-between text-xs">
                  <span class="text-slate-400">Temp:</span>
                  <span>{{ chatStore.patientInfo.vitals.temperature }}°C</span>
                </div>
                <div class="flex justify-between text-xs">
                  <span class="text-slate-400">SpO2:</span>
                  <span>{{ chatStore.patientInfo.vitals.oxygen }}%</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：心电图和聊天 -->
      <div class="col-span-12 lg:col-span-7 flex flex-col gap-6">
        <!-- 心电图 -->
        <div class="h-1/4 flex flex-col gap-2">
          <div class="flex justify-between items-center">
            <h2 class="text-lg font-semibold text-cyan-400">📊 实时生命体征流</h2>
            <span class="text-xs text-slate-500">Mock.js Simulation</span>
          </div>
          <EcgCanvas />
        </div>

        <!-- 聊天界面 -->
        <div class="flex-1 glass-card p-4 flex flex-col min-h-0">
          <div class="border-b border-slate-700 pb-3 mb-3 flex justify-between items-center">
            <span class="font-bold text-cyan-400">💬 AI 诊疗助手</span>
            <span class="text-xs px-2 py-1 bg-blue-500/20 border border-blue-500/30 text-blue-400 rounded">
              GPT-4 Turbo
            </span>
          </div>

          <ChatWindow />
        </div>
      </div>
    </div>

    <!-- 底部信息栏 -->
    <div class="absolute bottom-4 right-6 text-xs text-slate-500 font-mono">
      v0.1.0 | © 2024 SmartMedChain
    </div>
  </div>
</template>

<style scoped>
.glass-card {
  background: rgba(30, 41, 59, 0.6);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
}
</style>
