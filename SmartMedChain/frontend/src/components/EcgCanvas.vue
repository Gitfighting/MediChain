<script setup lang="ts">
import { onMounted, ref, onUnmounted } from 'vue'

const canvasRef = ref<HTMLCanvasElement | null>(null)
let ctx: CanvasRenderingContext2D | null = null
let animationId: number
let x = 0
let lastY = 100

// 生成模拟心电数据
const getNextData = (): number => {
  const time = Date.now()
  const base = Math.sin(time / 200) * 10
  const noise = Math.random() * 10 - 5
  const pulse = Math.random() > 0.98 ? Math.random() * 100 - 50 : 0
  return Math.max(20, Math.min(180, 100 + base + noise + pulse))
}

const draw = () => {
  if (!ctx || !canvasRef.value) return

  const width = canvasRef.value.width
  const height = canvasRef.value.height

  // 清除并绘制背景
  ctx.fillStyle = '#0f172a'
  ctx.fillRect(x, 0, 10, height)

  // 获取新数据点
  const y = getNextData()

  // 绘制ECG波形
  ctx.beginPath()
  ctx.strokeStyle = '#00f0ff'
  ctx.lineWidth = 2
  ctx.lineJoin = 'round'
  ctx.moveTo(x, lastY)
  ctx.lineTo(x + 2, y)
  ctx.stroke()

  // 绘制网格
  ctx.strokeStyle = 'rgba(100, 116, 139, 0.3)'
  ctx.lineWidth = 0.5
  if (x % 20 === 0) {
    ctx.beginPath()
    ctx.moveTo(x, 0)
    ctx.lineTo(x, height)
    ctx.stroke()
  }

  lastY = y
  x += 2

  if (x >= width) {
    x = 0
    lastY = y
  }

  animationId = requestAnimationFrame(draw)
}

onMounted(() => {
  if (canvasRef.value) {
    canvasRef.value.width = canvasRef.value.clientWidth
    canvasRef.value.height = canvasRef.value.clientHeight
    ctx = canvasRef.value.getContext('2d')
    if (ctx) {
      draw()
    }
  }
})

onUnmounted(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
})
</script>

<template>
  <div class="relative w-full h-48 border border-slate-700 rounded-lg bg-slate-900 overflow-hidden">
    <div class="absolute inset-0 grid-bg opacity-20 pointer-events-none"></div>
    <canvas ref="canvasRef" class="w-full h-full relative z-10"></canvas>
    <div class="absolute top-2 right-2 text-cyan-500 font-mono text-xs animate-pulse">
      ● LIVE ECG MONITORING
    </div>
    <div class="absolute bottom-2 left-2 text-slate-400 font-mono text-xs">
      BPM: 72 | RHYTHM: NORMAL
    </div>
  </div>
</template>

<style scoped>
.grid-bg {
  background-image: linear-gradient(to right, #334155 1px, transparent 1px),
    linear-gradient(to bottom, #334155 1px, transparent 1px);
  background-size: 20px 20px;
}
</style>
