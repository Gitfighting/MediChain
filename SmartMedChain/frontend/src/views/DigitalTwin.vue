<script setup lang="ts">
import ThreeBody from '@/components/ThreeBody.vue'
</script>

<template>
  <div class="min-h-screen bg-slate-950 text-slate-200 p-6">
    <header class="flex justify-between items-center mb-6">
      <h1 class="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
        3D 数字孪生 · Digital Twin
      </h1>
      <router-link class="nav-pill" to="/health-cockpit">返回驾驶舱</router-link>
    </header>

    <div class="grid grid-cols-12 gap-6">
      <section class="col-span-12 lg:col-span-8">
        <div class="panel">
          <h3 class="panel-title">模型交互 · Hover/Click</h3>
          <ThreeBody />
        </div>
      </section>
      <aside class="col-span-12 lg:col-span-4">
        <div class="panel">
          <h3 class="panel-title">器官参数 · Organ Metrics</h3>
          <ul class="space-y-2 text-sm">
            <li class="flex justify-between"><span class="text-slate-400">左心室射血分数</span><span>55%</span></li>
            <li class="flex justify-between"><span class="text-slate-400">肺容量（估算）</span><span>3.8 L</span></li>
            <li class="flex justify-between"><span class="text-slate-400">肝功能（ALT）</span><span>正常</span></li>
          </ul>
          <p class="text-xs text-slate-500 mt-3">可在后续迭代中接入模型事件，联动高亮与数据滚动。</p>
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
