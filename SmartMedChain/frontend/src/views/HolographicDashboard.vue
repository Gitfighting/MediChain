<template>
  <div class="holographic-dashboard h-screen bg-gradient-to-br from-black via-slate-900 to-black overflow-hidden">
    <!-- 霓虹标题栏 -->
    <div class="h-16 border-b border-cyan-400/30 bg-black/50 backdrop-blur-md flex items-center justify-between px-6">
      <div class="flex items-center space-x-4">
        <div class="h-10 w-1 bg-gradient-to-b from-cyan-400 to-pink-500 shadow-neon-blue"></div>
        <h1 class="text-2xl font-bold tracking-wider neon-text">
          健康驾驶舱 - HOLOGRAPHIC MEDICAL COCKPIT
        </h1>
      </div>

      <!-- 导航快速入口 -->
      <div class="flex gap-2">
        <router-link
          to="/digital-twin"
          class="px-3 py-1 text-xs border border-cyan-400/50 hover:bg-cyan-400/20 transition-colors rounded-sm"
        >
          数字孪生
        </router-link>
        <router-link
          to="/knowledge"
          class="px-3 py-1 text-xs border border-purple-400/50 hover:bg-purple-400/20 transition-colors rounded-sm"
        >
          知识库
        </router-link>
        <router-link
          to="/qa"
          class="px-3 py-1 text-xs border border-yellow-400/50 hover:bg-yellow-400/20 transition-colors rounded-sm"
        >
          智能问答
        </router-link>
      </div>
    </div>

    <!-- 主内容区域 -->
    <div class="h-[calc(100vh-4rem)] grid grid-cols-4 gap-4 p-4">

      <!-- 左侧：生命体征监测 -->
      <div class="col-span-1 space-y-4">
        <!-- 患者基本信息 -->
        <div class="glass-panel p-4 border border-cyan-400/30 shadow-neon-blue">
          <h3 class="text-sm font-semibold text-cyan-400 mb-3 flex items-center">
            <div class="w-2 h-2 bg-cyan-400 rounded-full mr-2 animate-pulse"></div>
            患者档案
          </h3>
          <div class="space-y-2 text-xs">
            <div class="flex justify-between">
              <span class="text-gray-400">ID</span>
              <span class="text-white">{{ chatStore.patientInfo.id }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-400">姓名</span>
              <span class="text-white">{{ chatStore.patientInfo.name }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-400">状态</span>
              <span class="text-white">{{ chatStore.patientInfo.status }}</span>
            </div>
          </div>
        </div>

        <!-- 实时生命体征 -->
        <div class="glass-panel p-4 border border-pink-400/30 shadow-neon-pink">
          <h3 class="text-sm font-semibold text-pink-400 mb-3 flex items-center">
            <div class="w-2 h-2 bg-pink-400 rounded-full mr-2 animate-pulse"></div>
            生命体征
          </h3>
          <div class="space-y-3 text-xs">
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-gray-400">心率 HR</span>
                <span class="text-pink-400 font-mono">{{ vitals.heartRate }} bpm</span>
              </div>
              <div class="h-1 bg-gray-800 rounded-full overflow-hidden">
                <div class="h-full bg-gradient-to-r from-pink-500 to-pink-400" :style="{ width: `${vitals.heartRate}%` }"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-gray-400">血氧 SpO2</span>
                <span class="text-cyan-400 font-mono">{{ vitals.spo2 }}%</span>
              </div>
              <div class="h-1 bg-gray-800 rounded-full overflow-hidden">
                <div class="h-full bg-gradient-to-r from-cyan-500 to-cyan-400" :style="{ width: `${vitals.spo2}%` }"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-gray-400">体温 Temp</span>
                <span class="text-yellow-400 font-mono">{{ vitals.temperature }}°C</span>
              </div>
              <div class="h-1 bg-gray-800 rounded-full overflow-hidden">
                <div class="h-full bg-gradient-to-r from-yellow-500 to-yellow-400" :style="{ width: `${(vitals.temperature - 35) * 20}%` }"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span class="text-gray-400">血压 BP</span>
                <span class="text-purple-400 font-mono">{{ vitals.bloodPressure }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 健康评分 -->
        <div class="glass-panel p-4 border border-green-400/30 shadow-lg shadow-green-400/20">
          <h3 class="text-sm font-semibold text-green-400 mb-3">AI 健康评分</h3>
          <div class="text-center">
            <div class="text-5xl font-bold text-green-400 mb-2">{{ healthScore }}</div>
            <div class="text-xs text-gray-400">综合健康指数</div>
            <div class="mt-3 h-2 bg-gray-800 rounded-full overflow-hidden">
              <div class="h-full bg-gradient-to-r from-green-500 via-yellow-400 to-red-500" :style="{ width: `${healthScore}%` }"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- 中央：全息投影区域 -->
      <div class="col-span-2 flex items-center justify-center">
        <div class="relative w-full h-full glass-panel border border-cyan-400/20 overflow-hidden">
          <!-- Three.js Canvas -->
          <canvas ref="canvasRef" class="w-full h-full"></canvas>

          <!-- 扫描线叠加效果 -->
          <div class="absolute inset-0 pointer-events-none scan-overlay"></div>

          <!-- 状态指示器 -->
          <div class="absolute top-4 left-4 flex items-center space-x-2">
            <div class="w-3 h-3 bg-cyan-400 rounded-full animate-pulse shadow-lg shadow-cyan-400"></div>
            <span class="text-xs text-cyan-400 font-mono">HOLOGRAM ACTIVE</span>
          </div>

          <!-- 健康状态标签 -->
          <div class="absolute top-4 right-4 glass-panel px-3 py-1 border border-yellow-400/50">
            <span class="text-xs font-mono" :class="statusColor">{{ healthStatus }}</span>
          </div>

          <!-- 底部统计信息 -->
          <div class="absolute bottom-4 left-0 right-0 flex justify-center gap-4 text-xs font-mono">
            <div class="glass-panel px-3 py-1 border border-cyan-400/30">
              <span class="text-gray-400">渲染帧率:</span>
              <span class="text-cyan-400 ml-1">{{ fps }} FPS</span>
            </div>
            <div class="glass-panel px-3 py-1 border border-pink-400/30">
              <span class="text-gray-400">活动网格:</span>
              <span class="text-pink-400 ml-1">{{ meshCount }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：实时警报和ECG -->
      <div class="col-span-1 space-y-4">
        <!-- 实时警报 -->
        <div class="glass-panel p-4 border border-yellow-400/30 shadow-lg shadow-yellow-400/20 max-h-48 overflow-y-auto">
          <h3 class="text-sm font-semibold text-yellow-400 mb-3 flex items-center">
            <div class="w-2 h-2 bg-yellow-400 rounded-full mr-2 animate-pulse"></div>
            实时警报
          </h3>
          <div class="space-y-2">
            <div
              v-for="(alert, idx) in alerts"
              :key="idx"
              class="text-xs p-2 rounded-sm border-l-2"
              :class="alertClass(alert.level)"
            >
              <div class="flex items-start justify-between">
                <span class="text-gray-300">{{ alert.message }}</span>
                <span class="text-gray-500 text-[10px]">{{ alert.time }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- ECG 实时波形 -->
        <div class="glass-panel p-4 border border-cyan-400/30 flex-1">
          <h3 class="text-sm font-semibold text-cyan-400 mb-3">ECG 实时波形</h3>
          <div class="h-48 bg-black/50 rounded-sm border border-cyan-400/20 p-2">
            <EcgCanvas />
          </div>
        </div>

        <!-- 快速操作 -->
        <div class="glass-panel p-4 border border-purple-400/30">
          <h3 class="text-sm font-semibold text-purple-400 mb-3">快速操作</h3>
          <div class="grid grid-cols-2 gap-2">
            <button
              @click="$router.push('/qa')"
              class="px-3 py-2 text-xs border border-cyan-400/50 hover:bg-cyan-400/20 transition-all rounded-sm"
            >
              AI 问诊
            </button>
            <button
              @click="$router.push('/knowledge')"
              class="px-3 py-2 text-xs border border-purple-400/50 hover:bg-purple-400/20 transition-all rounded-sm"
            >
              查询病历
            </button>
            <button
              @click="$router.push('/bio-stream')"
              class="px-3 py-2 text-xs border border-pink-400/50 hover:bg-pink-400/20 transition-all rounded-sm"
            >
              生物流
            </button>
            <button
              @click="$router.push('/digital-twin')"
              class="px-3 py-2 text-xs border border-yellow-400/50 hover:bg-yellow-400/20 transition-all rounded-sm"
            >
              数字孪生
            </button>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useChatStore } from '../stores/chat';
import { useThreeScene } from '../composables/useThreeScene';
import EcgCanvas from '../components/EcgCanvas.vue';
import * as THREE from 'three';
// @ts-ignore
import vertexShader from '../shaders/hologram/vertex.glsl?raw';
// @ts-ignore
import fragmentShader from '../shaders/hologram/fragment.glsl?raw';
import gsap from 'gsap';

const router = useRouter();
const chatStore = useChatStore();

// Canvas 引用
const canvasRef = ref<HTMLCanvasElement | null>(null);

// 生命体征数据 (模拟实时更新)
const vitals = ref({
  heartRate: 72,
  spo2: 98,
  temperature: 36.5,
  bloodPressure: '120/80'
});

// 健康评分
const healthScore = ref(85);

// 健康状态
const healthStatus = computed(() => {
  if (healthScore.value >= 80) return 'NORMAL';
  if (healthScore.value >= 60) return 'WARNING';
  return 'CRITICAL';
});

const statusColor = computed(() => {
  if (healthStatus.value === 'NORMAL') return 'text-green-400';
  if (healthStatus.value === 'WARNING') return 'text-yellow-400';
  return 'text-red-400';
});

// 实时警报
const alerts = ref([
  { level: 'info', message: '心率正常范围', time: '10:23' },
  { level: 'warning', message: '血压略高，建议监测', time: '10:20' },
  { level: 'info', message: '血氧饱和度良好', time: '10:18' }
]);

const alertClass = (level: string) => {
  if (level === 'critical') return 'border-red-400 bg-red-400/10';
  if (level === 'warning') return 'border-yellow-400 bg-yellow-400/10';
  return 'border-cyan-400 bg-cyan-400/10';
};

// 性能监控
const fps = ref(60);
const meshCount = ref(1);

// Three.js 场景设置
const { scene, camera, loop } = useThreeScene(canvasRef);

// 全息材质引用
let hologramMaterial: THREE.ShaderMaterial | null = null;

onMounted(() => {
  if (!scene.value || !camera.value) return;

  // 创建全息人体模型（使用简单的球体作为示例，实际应使用人体模型）
  const geometry = new THREE.SphereGeometry(1.5, 64, 64);

  // 创建自定义着色器材质
  hologramMaterial = new THREE.ShaderMaterial({
    vertexShader,
    fragmentShader,
    uniforms: {
      uTime: { value: 0 },
      uColor: { value: new THREE.Color(0x00f3ff) }, // 默认青色
      uGlitchIntensity: { value: 0.0 }
    },
    transparent: true,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });

  const mesh = new THREE.Mesh(geometry, hologramMaterial);
  scene.value.add(mesh);

  // 添加环境光和点光源
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.3);
  scene.value.add(ambientLight);

  const pointLight = new THREE.PointLight(0x00f3ff, 2, 100);
  pointLight.position.set(5, 5, 5);
  scene.value.add(pointLight);

  // 动画循环
  let lastTime = Date.now();
  let frameCount = 0;

  loop((time) => {
    // 更新时间 uniform
    if (hologramMaterial) {
      hologramMaterial.uniforms.uTime.value = time * 0.001;
    }

    // 旋转模型
    if (mesh) {
      mesh.rotation.y = time * 0.0002;
    }

    // 计算 FPS
    frameCount++;
    const currentTime = Date.now();
    if (currentTime - lastTime >= 1000) {
      fps.value = frameCount;
      frameCount = 0;
      lastTime = currentTime;
    }
  });

  // 模拟生命体征数据更新
  setInterval(() => {
    vitals.value.heartRate = 70 + Math.floor(Math.random() * 10);
    vitals.value.spo2 = 96 + Math.floor(Math.random() * 4);
    vitals.value.temperature = 36.3 + Math.random() * 0.5;
    healthScore.value = 80 + Math.floor(Math.random() * 15);
  }, 3000);
});

// 监听健康状态变化，动态更新全息颜色
watch(healthStatus, (newStatus) => {
  if (!hologramMaterial) return;

  let targetColor = new THREE.Color(0x00f3ff); // 青色 - 正常
  let glitchIntensity = 0;

  if (newStatus === 'WARNING') {
    targetColor = new THREE.Color(0xfcee0a); // 黄色 - 警告
    glitchIntensity = 0.3;
  } else if (newStatus === 'CRITICAL') {
    targetColor = new THREE.Color(0xff0055); // 粉红色 - 危急
    glitchIntensity = 1.0;
  }

  // 使用 GSAP 平滑过渡颜色和Glitch强度
  gsap.to(hologramMaterial.uniforms.uColor.value, {
    r: targetColor.r,
    g: targetColor.g,
    b: targetColor.b,
    duration: 1.5,
    ease: 'power2.inOut'
  });

  gsap.to(hologramMaterial.uniforms.uGlitchIntensity, {
    value: glitchIntensity,
    duration: 0.8,
    ease: 'power2.out'
  });
});
</script>

<style scoped>
.glass-panel {
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(10px);
  border-radius: 0; /* 赛博朋克零圆角 */
}

.neon-text {
  color: #00f3ff;
  text-shadow:
    0 0 5px #00f3ff,
    0 0 10px #00f3ff,
    0 0 20px #00f3ff;
}

.shadow-neon-blue {
  box-shadow:
    0 0 10px rgba(0, 243, 255, 0.5),
    0 0 20px rgba(0, 243, 255, 0.3),
    0 0 30px rgba(0, 243, 255, 0.2);
}

.shadow-neon-pink {
  box-shadow:
    0 0 10px rgba(255, 0, 85, 0.5),
    0 0 20px rgba(255, 0, 85, 0.3),
    0 0 30px rgba(255, 0, 85, 0.2);
}

.scan-overlay {
  background: linear-gradient(
    to bottom,
    transparent 0%,
    rgba(0, 243, 255, 0.05) 50%,
    transparent 100%
  );
  animation: scan 3s linear infinite;
}

@keyframes scan {
  0% {
    transform: translateY(-100%);
  }
  100% {
    transform: translateY(100%);
  }
}
</style>
