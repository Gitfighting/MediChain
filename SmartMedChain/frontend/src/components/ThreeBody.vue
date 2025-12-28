<script setup lang="ts">
import { onMounted, onUnmounted, ref, shallowRef } from 'vue'
import * as THREE from 'three'

const container = ref<HTMLElement | null>(null)
const scene = shallowRef<THREE.Scene>()
const camera = shallowRef<THREE.PerspectiveCamera>()
const renderer = shallowRef<THREE.WebGLRenderer>()
const raycaster = new THREE.Raycaster()
const mouse = new THREE.Vector2()

const organMeshes = new Map<string, THREE.Mesh>()
let animationId: number

const initThree = () => {
  if (!container.value) return

  const _scene = new THREE.Scene()
  _scene.background = new THREE.Color(0x0f172a)

  const _renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true })
  _renderer.setSize(container.value.clientWidth, container.value.clientHeight)
  _renderer.setPixelRatio(window.devicePixelRatio)
  container.value.appendChild(_renderer.domElement)

  // 灯光配置
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.5)
  const cyanLight = new THREE.PointLight(0x06b6d4, 2, 100)
  cyanLight.position.set(5, 5, 5)
  const purpleLight = new THREE.PointLight(0xa855f7, 2, 100)
  purpleLight.position.set(-5, 3, -5)

  _scene.add(ambientLight, cyanLight, purpleLight)

  // 创建示例几何体（简化版人体模型）
  const geometry = new THREE.IcosahedronGeometry(1.5, 4)
  const material = new THREE.MeshPhysicalMaterial({
    color: 0x64748b,
    metalness: 0.8,
    roughness: 0.2,
    transparent: true,
    opacity: 0.7,
    transmission: 0.3,
    emissive: 0x06b6d4,
    emissiveIntensity: 0.2
  })

  const body = new THREE.Mesh(geometry, material)
  body.name = 'Body'
  body.position.y = 0

  // 创建器官（示意）
  const heartGeometry = new THREE.SphereGeometry(0.3, 32, 32)
  const heartMaterial = new THREE.MeshStandardMaterial({
    color: 0xff4444,
    emissive: 0xff0000,
    emissiveIntensity: 0.3
  })
  const heart = new THREE.Mesh(heartGeometry, heartMaterial)
  heart.name = 'Heart'
  heart.position.set(0, 0.2, 0)
  organMeshes.set('Heart', heart)

  const lungGeometry = new THREE.BoxGeometry(0.4, 0.6, 0.3)
  const lungMaterial = new THREE.MeshStandardMaterial({
    color: 0xff9999,
    emissive: 0xff6666,
    emissiveIntensity: 0.2
  })
  const lungs = new THREE.Mesh(lungGeometry, lungMaterial)
  lungs.name = 'Lungs'
  lungs.position.set(0, 0.5, 0)
  organMeshes.set('Lungs', lungs)

  body.add(heart, lungs)
  _scene.add(body)

  const _camera = new THREE.PerspectiveCamera(
    45,
    container.value.clientWidth / container.value.clientHeight,
    0.1,
    1000
  )
  _camera.position.set(0, 0, 4)

  scene.value = _scene
  camera.value = _camera
  renderer.value = _renderer

  animate()
}

const onMouseMove = (event: MouseEvent) => {
  if (!container.value || !camera.value || !scene.value) return

  const rect = container.value.getBoundingClientRect()
  mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
  mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1

  raycaster.setFromCamera(mouse, camera.value)
  const intersects = raycaster.intersectObjects(scene.value.children, true)

  // 重置所有器官
  organMeshes.forEach((mesh) => {
    (mesh.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.3
  })

  if (intersects.length > 0) {
    const hitObject = intersects[0].object as THREE.Mesh
    if (hitObject.name === 'Heart' || hitObject.name === 'Lungs') {
      ;(hitObject.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.8
    }
  }
}

const animate = () => {
  requestAnimationFrame(animate)

  // 旋转动画
  if (scene.value) {
    scene.value.children[0].rotation.y += 0.005
  }

  if (renderer.value && scene.value && camera.value) {
    renderer.value.render(scene.value, camera.value)
  }
}

const handleWindowResize = () => {
  if (!container.value || !renderer.value || !camera.value) return

  const width = container.value.clientWidth
  const height = container.value.clientHeight

  camera.value.aspect = width / height
  camera.value.updateProjectionMatrix()
  renderer.value.setSize(width, height)
}

onMounted(() => {
  initThree()
  window.addEventListener('mousemove', onMouseMove)
  window.addEventListener('resize', handleWindowResize)
})

onUnmounted(() => {
  window.removeEventListener('mousemove', onMouseMove)
  window.removeEventListener('resize', handleWindowResize)
  cancelAnimationFrame(animationId)
})
</script>

<template>
  <div ref="container" class="w-full h-[600px] glass-panel rounded-xl overflow-hidden relative">
    <div class="absolute top-4 left-4 text-cyan-400 font-mono text-sm pointer-events-none">
      > SYSTEM STATUS: ONLINE<br />
      > MODEL: HUMAN_V3 LOADED
    </div>
    <div class="absolute bottom-4 right-4 text-cyan-400 font-mono text-xs pointer-events-none">
      HOVER FOR DETAILS
    </div>
  </div>
</template>

<style scoped>
.glass-panel {
  background: rgba(30, 41, 59, 0.4);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
}
</style>
