<script setup lang="ts">
import EcgCanvas from '@/components/EcgCanvas.vue'
</script>

<template>
  <div class="min-h-screen bg-slate-950 text-slate-200 p-6">
    <header class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
        实时流监控 · Real-time Bio-Stream
      </h1>
      <router-link class="nav-pill" to="/health-cockpit">返回驾驶舱</router-link>
    </header>

    <div class="grid grid-cols-12 gap-6">
      <section class="col-span-12 lg:col-span-8">
        <div class="panel">
          <h3 class="panel-title">ECG · 60–100Hz · Canvas</h3>
          <EcgCanvas />
        </div>
      </section>
      <aside class="col-span-12 lg:col-span-4">
        <div class="panel">
          <h3 class="panel-title">监控控制 · Controls</h3>
          <div class="space-y-2 text-sm">
            <div class="flex justify-between"><span class="text-slate-400">Lead</span><span>II</span></div>
            <div class="flex justify-between"><span class="text-slate-400">Sampling</span><span>80 Hz</span></div>
            <div class="flex justify-between"><span class="text-slate-400">Gain</span><span>x1.0</span></div>
          </div>
          <p class="text-xs text-slate-500 mt-3">后续可接入 WebSocket 与参数调节。</p>
        </div>
      </aside>
    </div>
  </div>
</template>

<style scoped>
.panel { @apply bg-slate-900/70 border border-slate-800 rounded-xl p-4 backdrop-blur; }
.panel-title { @apply text-cyan-400 font-bold mb-3 text-sm; }
.nav-pill { @apply px-3 py-1 rounded bg-slate-800 border border-slate-700 text-slate-300 hover:text-cyan-300 hover:border-cyan-500 transition; }
</style>
