<script setup lang="ts">
import { computed, ref } from 'vue';

export interface RiskData {
  id: string;
  label: string;
  value: string;
  valueNumeric: string;
  riskLevel: string;
  x: number;
  y: number;
  iconPath: string;
  iconOffsetX: number;
  iconOffsetY: number;
  textAnchor: "start" | "middle" | "end";
  textX: number;
  textY1: number;
  textY2: number;
  lineX2: number;
  lineY2: number;
}

const props = defineProps<{
  score: number; // 0 to 100
  percentile: number;
  risks?: RiskData[]; // Optional to support legacy usage if any
}>();

const radius = 160;
const center = { x: 0, y: 0 }; // Relative to the group transform

// Helper to calculate coordinates
const polarToCartesian = (centerX: number, centerY: number, radius: number, angleInDegrees: number) => {
  const angleInRadians = (angleInDegrees - 180) * Math.PI / 180.0;
  return {
    x: centerX + (radius * Math.cos(angleInRadians)),
    y: centerY + (radius * Math.sin(angleInRadians))
  };
}

const describeArc = (x: number, y: number, radius: number, startAngle: number, endAngle: number) => {
  const start = polarToCartesian(x, y, radius, endAngle);
  const end = polarToCartesian(x, y, radius, startAngle);
  const largeArcFlag = endAngle - startAngle <= 180 ? "0" : "1";
  const d = [
    "M", start.x, start.y,
    "A", radius, radius, 0, largeArcFlag, 0, end.x, end.y
  ].join(" ");
  return d;
}

// Score is 0-100.
// Map 0 -> 0 degrees (Left)
// Map 100 -> 180 degrees (Right)
// Actually in polarToCartesian logic above:
// Input 0 -> angleInRadians = -PI -> (-r, 0)
// Input 180 -> angleInRadians = 0 -> (r, 0)
const progressPath = computed(() => {
  const p = Math.max(0, Math.min(props.score, 100)); // clamp
  const endAngle = (p / 100) * 180;
  // We want to draw from 0 to endAngle
  // But describeArc draws counter-clockwise or we need to check the flags.
  // My polarToCartesian uses (angle - 180).
  // if angle=0 => -180 deg => left.
  // if angle=180 => 0 deg => right.
  // describeArc(0, 0, 160, 0, endAngle)
  return describeArc(0, 0, radius, 0, endAngle);
});

// Pointer rotation
// 0% -> -90 deg (if pointer is vertical up initially)
// 50% -> 0 deg
// 100% -> 90 deg
const pointerRotation = computed(() => {
  const p = Math.max(0, Math.min(props.score, 100));
  return (p / 100) * 180 - 90;
});

// Interactive Data Points
const activePoint = ref<string | null>(null);
const tooltipData = ref({ title: '', value: '', sub: '' });

const showTooltip = (key: string, title: string, value: string, sub: string) => {
  activePoint.value = key;
  tooltipData.value = { title, value, sub };
};

const hideTooltip = () => {
  activePoint.value = null;
};

// Icons path data (Lucide compatible)
const icons = {
  cancer: "M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2 2 6.477 2 12s4.477 10 10 10zm0-5a5 5 0 1 0 0-10 5 5 0 0 0 0 10z", // Target/Cell
  heart: "M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z",
  copd: "M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2", // Wind
  diabetes: "M12 2.69l5.74 5.74a8.11 8.11 0 0 1 0 11.47 8.11 8.11 0 0 1-11.48 0 8.11 8.11 0 0 1 0-11.47L12 2.69z", // Droplet
  stroke: "M13 2L3 14h9l-1 8 10-12h-9l1-8z" // Zap
};

</script>

<template>
  <div class="w-full h-[350px] relative flex items-end justify-center group">
    <svg width="100%" height="100%" viewBox="0 0 600 350" class="overflow-visible select-none">
      <defs>
        <linearGradient id="meterGradient" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" style="stop-color:#3b82f6; stop-opacity:1" />
          <stop offset="100%" style="stop-color:#22d3ee; stop-opacity:1" />
        </linearGradient>

        <filter id="glow-effect" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="4" result="coloredBlur" />
          <feMerge>
            <feMergeNode in="coloredBlur" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <filter id="iconGlowWhite" x="-50%" y="-50%" width="200%" height="200%">
          <feDropShadow dx="0" dy="0" stdDeviation="2.5" flood-color="#ffffff" flood-opacity="0.6" />
        </filter>
        <filter id="iconGlowBlue" x="-50%" y="-50%" width="200%" height="200%">
          <feDropShadow dx="0" dy="0" stdDeviation="2.5" flood-color="#60a5fa" flood-opacity="0.5" />
        </filter>
      </defs>

      <!-- Main Gauge Group -->
      <g transform="translate(300, 320)">
        <!-- Background Track -->
        <path d="M -160 0 A 160 160 0 0 1 160 0" fill="none" stroke="#1e293b" stroke-width="24"
          stroke-linecap="round" />

        <!-- Dynamic Progress Bar -->
        <path :d="progressPath" fill="none" stroke="url(#meterGradient)" stroke-width="24" stroke-linecap="round"
          filter="url(#glow-effect)" class="transition-all duration-1000 ease-out" />

        <!-- Pointer -->
        <!-- Pointer is a line from (0,0) to top. Originally it was x2=80 y2=-110 which is skewed.
             Let's make a standard needle and rotate it.
             Standard needle pointing UP: (0,0) to (0, -140).
        -->
        <g :style="{ transform: `rotate(${pointerRotation}deg)` }"
          class="transition-transform duration-1000 ease-out origin-center">
          <line x1="0" y1="0" x2="0" y2="-120" stroke="white" stroke-width="3" stroke-linecap="round"
            class="shadow-lg" />
          <circle cx="0" cy="0" r="6" fill="#0f172a" stroke="#fff" stroke-width="2" />
        </g>
      </g>

      <!-- Outer Rings (Data Points) -->
      <g transform="translate(300, 320)">
        <path d="M -200 -65 A 210 210 0 0 1 200 -65" fill="none" stroke="#334155" stroke-width="1"
          stroke-dasharray="3 3" opacity="0.4" />
        <path d="M -170 -210 A 270 270 0 0 1 170 -210" fill="none" stroke="#334155" stroke-width="1"
          stroke-dasharray="3 3" opacity="0.4" />
        <path d="M -50 -325 A 330 330 0 0 1 50 -325" fill="none" stroke="#334155" stroke-width="1"
          stroke-dasharray="3 3" opacity="0.4" />
      </g>

      <!-- Interactive Data Points -->
      <g v-for="risk in risks" :key="risk.id" :transform="`translate(${risk.x}, ${risk.y})`"
        class="cursor-pointer hover:opacity-100 transition-opacity duration-300"
        :class="activePoint && activePoint !== risk.id ? 'opacity-30' : 'opacity-80'"
        @mouseenter="showTooltip(risk.id, risk.label, risk.value, risk.riskLevel)" @mouseleave="hideTooltip">

        <circle :r="risk.id === 'stroke' ? 5 : 4" :fill="risk.id === 'stroke' ? '#22d3ee' : '#3b82f6'"
          :class="{ 'animate-pulse': risk.id === 'cancer' }"
          :filter="risk.id === 'stroke' ? 'url(#glow-effect)' : ''" />
        <circle r="25" fill="transparent" />

        <!-- Icon -->
        <g :transform="`translate(${risk.iconOffsetX}, ${risk.iconOffsetY}) scale(0.7)`" filter="url(#iconGlowWhite)">
          <path :d="risk.iconPath" fill="none" :stroke="risk.id === 'stroke' ? '#22d3ee' : '#22d3ee'" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round" />
          <animate attributeName="opacity" values="0.9;1;0.9" dur="0.8s" repeatCount="indefinite" />
        </g>

        <!-- Content -->
        <template v-if="risk.id === 'stroke'">
          <line x1="0" y1="0" x2="0" y2="40" stroke="#22d3ee" stroke-width="1" stroke-dasharray="2 2" opacity="0.5" />
          <text x="0" y="-25" text-anchor="middle" class="fill-white text-2xl font-bold"
            style="text-shadow: 0 2px 10px rgba(34, 211, 238, 0.4)">{{ risk.valueNumeric }} <tspan font-size="14"
              fill="#94A3B8">%</tspan></text>
          <text x="0" y="-5" text-anchor="middle" class="fill-slate-300 text-sm font-medium">{{ risk.label }}</text>
        </template>
        <template v-else>
          <text :x="risk.textX" :y="risk.textY1" :text-anchor="risk.textAnchor" class="fill-white text-lg font-bold"
            style="text-shadow: 0 2px 4px rgba(0,0,0,0.5)">{{ risk.valueNumeric }} <tspan font-size="10" fill="#94A3B8">
              %</tspan></text>
          <text :x="risk.textX" :y="risk.textY2" :text-anchor="risk.textAnchor"
            class="fill-slate-400 text-xs font-medium">{{ risk.label }}</text>
          <line x1="0" y1="0" :x2="risk.lineX2" :y2="risk.lineY2" stroke="#3b82f6" stroke-width="1" opacity="0.3" />
        </template>
      </g>

    </svg>

    <!-- Center Text -->
    <div class="absolute bottom-0 text-center mb-6 z-10 pointer-events-none">
      <div class="text-7xl font-bold text-white tracking-tighter drop-shadow-2xl font-sans transition-all duration-300"
        :class="activePoint ? 'opacity-20 blur-sm' : 'opacity-100'">
        {{ percentile }}<span class="text-2xl align-top text-slate-400 font-light ml-1 relative top-2">t h</span>
      </div>
      <div
        class="text-slate-500 text-[10px] uppercase tracking-[0.3em] mb-2 font-bold transform scale-y-90 transition-all duration-300"
        :class="activePoint ? 'opacity-20' : 'opacity-100'">百分位</div>
      <div class="text-slate-200 text-sm font-medium tracking-wide transition-all duration-300"
        :class="activePoint ? 'opacity-20' : 'opacity-100'">患病风险</div>
    </div>

    <!-- Interactive Tooltip Overlay -->
    <div v-if="activePoint"
      class="absolute bottom-10 left-1/2 -translate-x-1/2 bg-slate-800/90 backdrop-blur-md border border-slate-700 p-4 rounded-xl shadow-2xl text-center z-20 w-48 animate-in fade-in zoom-in duration-200">
      <div class="text-slate-400 text-xs font-bold uppercase tracking-wider mb-1">{{ tooltipData.title }}</div>
      <div class="text-3xl font-bold text-white mb-1">{{ tooltipData.value }}</div>
      <div class="text-emerald-400 text-xs font-medium bg-emerald-400/10 py-1 px-2 rounded-full inline-block">{{
        tooltipData.sub }}</div>
    </div>
  </div>
</template>

<style scoped>
.origin-center {
  transform-origin: 0 0;
  /* Since we are inside the translate(300, 320) group, 0 0 is the pivot */
}

</style>