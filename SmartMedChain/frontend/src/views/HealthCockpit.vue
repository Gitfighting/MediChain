<script setup lang="ts">
import ThreeBody from '@/components/ThreeBody.vue'
import EcgCanvas from '@/components/EcgCanvas.vue'
import { useChatStore } from '@/stores/chat'
import { onMounted } from 'vue'

const chatStore = useChatStore()

onMounted(() => {
  // 可接入 /api/patient/vitals mock，定时刷新 vitals
})
</script>

<template>
  <div class="min-h-screen bg-slate-950 text-slate-200 p-6 overflow-hidden">
    <header class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
        健康驾驶舱 · Health Cockpit
      </h1>
      <nav class="flex gap-2 text-xs">
        <router-link class="nav-pill" to="/digital-twin">Digital Twin</router-link>
        <router-link class="nav-pill" to="/knowledge">Knowledge Base</router-link>
        <router-link class="nav-pill" to="/qa">Smart QA</router-link>
        <router-link class="nav-pill" to="/bio-stream">Bio-Stream</router-link>
      </nav>
    </header>

    <div class="grid grid-cols-12 gap-6">
      <!-- 左侧 25%：生命体征卡片 + ECG -->
      <aside class="col-span-12 lg:col-span-3 space-y-4">
        <div class="panel">
          <h3 class="panel-title">生命体征 · Vitals</h3>
          <div class="space-y-2 text-sm">
            <div class="flex justify-between"><span class="text-slate-400">HR</span><span>{{ chatStore.patientInfo.vitals.heartRate }} bpm</span></div>
            <div class="flex justify-between"><span class="text-slate-400">BP</span><span>{{ chatStore.patientInfo.vitals.bloodPressure }}</span></div>
            <div class="flex justify-between"><span class="text-slate-400">Temp</span><span>{{ chatStore.patientInfo.vitals.temperature }}°C</span></div>
            <div class="flex justify-between"><span class="text-slate-400">SpO2</span><span>{{ chatStore.patientInfo.vitals.oxygen }}%</span></div>
          </div>
        </div>
        <div class="panel">
          <h3 class="panel-title">ECG · 心电图</h3>
          <EcgCanvas />
        </div>
      </aside>

      <!-- 中间 50%：3D 人体模型与 HUD -->
      <section class="col-span-12 lg:col-span-6">
        <div class="panel h-full">
          <h3 class="panel-title">全息投影 · Digital Twin</h3>
          <ThreeBody />
        </div>
      </section>

      <!-- 右侧 25%：AI 评分与异常记录 -->
      <aside class="col-span-12 lg:col-span-3 space-y-4">
        <div class="panel">
          <h3 class="panel-title">AI 健康评分 · Radar</h3>
          <div class="text-xs text-slate-400">暂未接入图表库，可后续补充</div>
        </div>
        <div class="panel">
          <h3 class="panel-title">近期异常记录 · Alerts</h3>
          <ul class="text-sm space-y-2">
            <li class="flex justify-between"><span class="text-slate-400">2024-12-15 · BP</span><span class="text-yellow-400">轻度升高</span></li>
            <li class="flex justify-between"><span class="text-slate-400">2024-12-10 · ECG</span><span class="text-green-400">规则心律</span></li>
          </ul>
        </div>
        <div class="panel">
          <h3 class="panel-title">智能问答 · 入口</h3>
          <router-link to="/qa" class="btn-primary">进入 AI 诊疗助手</router-link>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.panel {
  @apply bg-slate-900/70 border border-slate-800 rounded-xl p-4 backdrop-blur;
}
.panel-title {
  @apply text-cyan-400 font-bold mb-3 text-sm;
}
.nav-pill {
  @apply px-3 py-1 rounded bg-slate-800 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500 transition;
}
.btn-primary {
  @apply inline-block px-3 py-2 rounded bg-gradient-to-r from-cyan-500 to-blue-500 text-white text-sm shadow hover:from-cyan-400 hover:to-blue-400 transition;
}
</style>
