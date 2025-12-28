import { ref, onMounted, onUnmounted, shallowRef } from 'vue';
import * as THREE from 'three';

export function useThreeScene(canvasRef: any) {
  // 使用 shallowRef 避免 Vue 深度代理 Three.js 对象（性能优化）
  const scene = shallowRef<THREE.Scene | null>(null);
  const camera = shallowRef<THREE.PerspectiveCamera | null>(null);
  const renderer = shallowRef<THREE.WebGLRenderer | null>(null);
  let animationId: number | null = null;

  // 初始化场景
  const init = () => {
    if (!canvasRef.value) return;

    // 创建场景
    scene.value = new THREE.Scene();

    // 创建相机
    const width = canvasRef.value.clientWidth;
    const height = canvasRef.value.clientHeight;
    camera.value = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
    camera.value.position.z = 5;

    // 创建渲染器 - 启用 alpha 通道以支持透明背景
    renderer.value = new THREE.WebGLRenderer({
      canvas: canvasRef.value,
      alpha: true,
      antialias: true,
    });
    renderer.value.setSize(width, height);
    renderer.value.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.value.setClearColor(0x000000, 0); // 透明背景
  };

  // 动画循环
  const loop = (updateCallback?: (time: number) => void) => {
    const animate = (time: number) => {
      animationId = requestAnimationFrame(animate);

      if (updateCallback) {
        updateCallback(time);
      }

      if (renderer.value && scene.value && camera.value) {
        renderer.value.render(scene.value, camera.value);
      }
    };
    animate(0);
  };

  // 窗口大小调整处理
  const handleResize = () => {
    if (!canvasRef.value || !camera.value || !renderer.value) return;

    const width = canvasRef.value.clientWidth;
    const height = canvasRef.value.clientHeight;

    camera.value.aspect = width / height;
    camera.value.updateProjectionMatrix();

    renderer.value.setSize(width, height);
    renderer.value.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  };

  // 清理资源
  const cleanup = () => {
    if (animationId !== null) {
      cancelAnimationFrame(animationId);
    }

    // 销毁 Three.js 对象，释放 GPU 内存
    if (scene.value) {
      scene.value.traverse((object: any) => {
        if (object.geometry) {
          object.geometry.dispose();
        }
        if (object.material) {
          if (Array.isArray(object.material)) {
            object.material.forEach((material: any) => material.dispose());
          } else {
            object.material.dispose();
          }
        }
      });
    }

    if (renderer.value) {
      renderer.value.dispose();
    }

    window.removeEventListener('resize', handleResize);
  };

  onMounted(() => {
    init();
    window.addEventListener('resize', handleResize);
  });

  onUnmounted(() => {
    cleanup();
  });

  return {
    scene,
    camera,
    renderer,
    loop,
  };
}
