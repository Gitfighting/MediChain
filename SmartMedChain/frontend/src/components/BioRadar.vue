<script setup lang="ts">
import { computed, ref, onMounted } from 'vue';

interface RadarData {
  label: string;
  value: number; // 0-100
  fullMark?: number;
}

const props = withDefaults(defineProps<{
  data?: RadarData[];
  sides?: number; // 默认6边形
  size?: number; // 半径
  color?: string; // 主题色
  offsetX?: number;
  scale?: number; // 缩放比例
}>(), {
  data: () => [
    { label: 'Biological', value: 80 },
    { label: 'Metabolic', value: 65 },
    { label: 'Lipid', value: 45 },
    { label: 'Heme-Immune', value: 70 },
    { label: 'Kidney', value: 85 },
    { label: 'Liver', value: 60 },
  ],
  sides: 6,
  size: 100, // viewBox大小的一半
  color: '#22d3ee',
  offsetX: 0,
  scale: 1
});

const isLoaded = ref(false);

onMounted(() => {
  setTimeout(() => {
    isLoaded.value = true;
  }, 100);
});

const viewBoxSize = 230;
const centerOffset = 5; // 向右偏移5px
const center = viewBoxSize / 2 + centerOffset;
const radius = 80; // 雷达图实际半径
// 计算多边形顶点
const getPolygonPoints = (r: number) => {
  const points = [];
  for (let i = 0; i < props.sides; i++) {
    const angle = (Math.PI * 2 * i) / props.sides - Math.PI / 2;
    const x = center + r * Math.cos(angle);
    const y = center + r * Math.sin(angle);
    points.push(`${x},${y}`);
  }
  return points.join(' ');
};

// 计算数据点路径
const dataPath = computed(() => {
  if (!isLoaded.value) return 'M' + getPolygonPoints(0).split(' ').map((_, i) => {
      const angle = (Math.PI * 2 * i) / props.sides - Math.PI / 2;
      return `${center},${center}`;
  }).join(' L ') + ' Z';

  const points = props.data.map((item, i) => {
    const angle = (Math.PI * 2 * i) / props.sides - Math.PI / 2;
    const valueRadius = (item.value / 100) * radius;
    const x = center + valueRadius * Math.cos(angle);
    const y = center + valueRadius * Math.sin(angle);
    return `${x},${y}`;
  });
  return 'M' + points.join(' L ') + ' Z';
});

// 计算数据点位置（用于绘制圆点）
const dataPoints = computed(() => {
  if (!isLoaded.value) return props.data.map(() => ({ x: center, y: center, value: 0, label: '' }));

  return props.data.map((item, i) => {
    const angle = (Math.PI * 2 * i) / props.sides - Math.PI / 2;
    const valueRadius = (item.value / 100) * radius;
    const x = center + valueRadius * Math.cos(angle);
    const y = center + valueRadius * Math.sin(angle);
    return { x, y, value: item.value, label: item.label };
  });
});

// 计算标签位置
const labelPoints = computed(() => {
  const labelRadius = radius + 18; // 标签离顶点更远
  return props.data.map((item, i) => {
    const angle = (Math.PI * 2 * i) / props.sides - Math.PI / 2;
    const x = center + labelRadius * Math.cos(angle);
    const y = center + labelRadius * Math.sin(angle);

    // 简单的文本对齐逻辑
    let anchor = 'middle';
    let baseline = 'middle';

    if (Math.abs(x - center) < 10) anchor = 'middle';
    else if (x > center) anchor = 'start';
    else anchor = 'end';

    if (Math.abs(y - center) < 10) baseline = 'middle';
    else if (y > center) baseline = 'hanging';
    else baseline = 'auto'; // SVG text alignment is tricky, usually handled by dy

    return { x, y, label: item.label, anchor, baseline };
  });
});

// 背景网格层级
const grids = [1, 0.8, 0.6, 0.4, 0.2];

// 计算最大圆的顶点坐标（用于添加发光效果）
const outerVertices = computed(() => {
  const vertices = [];
  for (let i = 0; i < props.sides; i++) {
    const angle = (Math.PI * 2 * i) / props.sides - Math.PI / 2;
    const x = center + radius * Math.cos(angle);
    const y = center + radius * Math.sin(angle);
    vertices.push({ x, y });
  }
  return vertices;
});

</script>

<template>
  <div class="w-full aspect-square relative flex items-center justify-center">
    <svg :viewBox="`0 0 ${viewBoxSize} ${viewBoxSize}`" class="w-full h-full overflow-visible select-none" :style="{ transform: `translateX(${props.offsetX}px) scale(${props.scale})`, transformOrigin: 'center' }">
      <defs>
        <!-- 顶点发光效果滤镜 -->
        <filter id="vertexGlow" x="-200%" y="-200%" width="400%" height="400%">
          <feGaussianBlur stdDeviation="2" result="coloredBlur"/>
          <feMerge>
            <feMergeNode in="coloredBlur"/>
            <feMergeNode in="SourceGraphic"/>
          </feMerge>
        </filter>
      </defs>

      <!-- 背景网格 -->
      <g stroke="#334155" stroke-width="0.5" fill="none">
        <polygon v-for="scale in grids" :key="scale" :points="getPolygonPoints(radius * scale)" />

        <!-- 轴线 -->
        <line v-for="i in sides" :key="`axis-${i}`"
          :x1="center" :y1="center"
          :x2="center + radius * Math.cos((Math.PI * 2 * (i-1)) / sides - Math.PI / 2)"
          :y2="center + radius * Math.sin((Math.PI * 2 * (i-1)) / sides - Math.PI / 2)"
          stroke-dasharray="2 2"
        />
      </g>
<!-- 刻度值 -->
      <g class="text-[6px] fill-slate-500 font-mono" text-anchor="middle" dominant-baseline="middle">
        <text v-for="scale in grids" :key="`text-${scale}`" :x="center" :y="center - radius * scale">
          {{ Math.round(scale * 100) }}
        </text>
      </g>

      <!-- 数据区域 -->
      <g class="filter drop-shadow-[0_0_8px_rgba(34,211,238,0.3)]">
        <path :d="dataPath"
              :fill="`${color}20`"
              :stroke="color"
              stroke-width="1.5"
              class="transition-all duration-1000 ease-out" />
      </g>

      <!-- 数据点 -->
      <g>
        <circle v-for="(point, i) in dataPoints" :key="i"
          :cx="point.x" :cy="point.y" r="2"
          fill="#0f172a" :stroke="color" stroke-width="1.5"
          class="transition-all duration-1000 ease-out"
        />
      </g>

      <!-- 最大圆顶点发光效果 -->
      <g filter="url(#vertexGlow)">
        <circle v-for="(vertex, i) in outerVertices" :key="`vertex-${i}`"
          :cx="vertex.x" :cy="vertex.y" r="2.5"
          :fill="color"
          class="opacity-80"
        >
          <animate attributeName="opacity" values="0.6;1;0.6" dur="2s" repeatCount="indefinite" :begin="`${i * 0.2}s`" />
        </circle>
      </g>

      <!-- 标签 -->
      <g class="text-[8px] fill-slate-400 font-medium">
        <text v-for="(point, i) in labelPoints" :key="i"
          :x="point.x" :y="point.y"
          :text-anchor="point.anchor"
          :dominant-baseline="point.baseline == 'hanging' ? 'hanging' : 'auto'"
          :dy="point.baseline === 'auto' ? '0.3em' : '0'"
        >
          {{ point.label }}
        </text>
      </g>
    </svg>
  </div>
</template>