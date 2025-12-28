# 智医链・全息健康助手 前端技术报告

本报告对 SmartMedChain/frontend 的关键技术点进行逐项分析，包含核心代码摘录与实现说明，便于审阅与交付。

---

## 项目概览
- 框架：Vue 3 + TypeScript + Vite
- UI：TailwindCSS + Element Plus（深色赛博医疗主题）
- 3D：Three.js（`shallowRef` + WebGL 性能优化）
- 状态：Pinia（`auth` / `chat`）
- 路由：Vue Router（多视图驾驶舱与工具页）
- 数据：Axios 封装 + Mock.js（本地开发联调）

参考： [frontend/package.json](SmartMedChain/frontend/package.json)

```json
{
  "dependencies": {
    "vue": "^3.4.15",
    "vue-router": "^4.2.5",
    "pinia": "^2.1.6",
    "three": "^0.161.0",
    "element-plus": "^2.4.4",
    "tailwindcss": "^3.4.1",
    "axios": "^1.6.2",
    "mockjs": "^1.1.0"
  }
}
```

---

## 构建与入口
- Vite 插件：Vue + GLSL（用于着色器资源）
- 别名：`@` 指向 `src`
- 开发服务器：端口 5173，自动打开

参考： [frontend/vite.config.ts](SmartMedChain/frontend/vite.config.ts)

```ts
export default defineConfig({
  plugins: [vue(), glsl()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) }
  },
  server: { port: 5173, open: true }
})
```

入口初始化：Pinia、Router、Element Plus、Mock 拦截。
参考： [frontend/src/main.ts](SmartMedChain/frontend/src/main.ts)

```ts
const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(ElementPlus)
app.mount('#app')
```

应用骨架与导航：根据路由名称隐藏/显示头部，`keep-alive`缓存知识库与问答视图。
参考： [frontend/src/App.vue](SmartMedChain/frontend/src/App.vue#L1-L40)

---

## 路由与视图
- 多页驾驶舱布局：健康驾驶舱、全息、数字孪生、知识库、问答室、生物流等。
- 守卫：`requiresAuth` 保护用户资料页，登录/注册跳转逻辑。

参考： [frontend/src/router/index.ts](SmartMedChain/frontend/src/router/index.ts)

```ts
const routes: RouteRecordRaw[] = [
  { path: '/', name: 'ClyHealthDashboard', component: () => import('@/views/ClyHealthDashboard.vue') },
  { path: '/health-cockpit', name: 'HealthCockpit', component: () => import('@/views/HealthCockpit.vue') },
  { path: '/qa', name: 'SmartQARoom', component: () => import('@/views/SmartQARoom.vue') },
  { path: '/:pathMatch(.*)*', redirect: '/health-cockpit' }
]
```

驾驶舱页面组合 ThreeBody 与 EcgCanvas，并展示患者生命体征及入口快捷导航。
参考： [frontend/src/views/HealthCockpit.vue](SmartMedChain/frontend/src/views/HealthCockpit.vue)

---

## 状态管理（Pinia）
### Chat Store
- 聊天消息持久化到 `localStorage`，便于未登录时的历史保留。
- `patientInfo` 结构集中定义生命体征信息，驾驶舱直接引用。

参考： [frontend/src/stores/chat.ts](SmartMedChain/frontend/src/stores/chat.ts)

```ts
export const useChatStore = defineStore('chat', () => {
  const messages = ref<Message[]>([])
  const patientInfo = ref({ vitals: { heartRate: 72, bloodPressure: '120/80' } })
  const addMessage = (m: Message) => { messages.value.push(m); saveToLocalStorage() }
  return { messages, patientInfo, addMessage }
})
```

### Auth Store
- 登录/注册/刷新/拉取用户信息；携带 `Bearer` Token。
- 将本地未登录聊天历史在登录后同步到后端（`/api/chat/sync`）。

参考： [frontend/src/stores/auth.ts](SmartMedChain/frontend/src/stores/auth.ts#L1-L60)

---

## 数据访问层
- Axios 客户端：自动附加 Token，统一 `baseURL`。
- 流式聊天：使用 `fetch` 直接获取 `ReadableStream`。

参考： [frontend/src/api/client.ts](SmartMedChain/frontend/src/api/client.ts#L1-L50)

```ts
export const chatAPI = {
  async chatStream(query: ChatQuery): Promise<Response> {
    return fetch(`${API_BASE_URL}/api/chat_stream`, {
      method: 'POST', headers, body: JSON.stringify(query)
    })
  }
}
```

Mock 拦截：生命体征、病历记录、知识库检索结果。
参考： [frontend/src/mock/index.ts](SmartMedChain/frontend/src/mock/index.ts)

---

## 关键组件
### ThreeBody.vue（3D孪生）
- 使用 `shallowRef` 避免 Vue 深代理性能瓶颈。
- 灯光：环境+青紫双色点光，材质采用 `MeshPhysicalMaterial`（半透明质感）。
- 交互：`Raycaster` 捕捉命中对象，提升器官 `emissiveIntensity` 高亮提示。

参考： [frontend/src/components/ThreeBody.vue](SmartMedChain/frontend/src/components/ThreeBody.vue)

```ts
const scene = shallowRef<THREE.Scene>()
const raycaster = new THREE.Raycaster()
organMeshes.set('Heart', heart)
// 鼠标命中后提升发光强度
if (hitObject.name === 'Heart') (hitObject.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.8
```

### EcgCanvas.vue（实时心电图）
- `requestAnimationFrame` 绘制扫描线与波形，基础正弦波+噪声+脉冲。
- 网格线按列渲染，营造医疗监视设备视觉。

参考： [frontend/src/components/EcgCanvas.vue](SmartMedChain/frontend/src/components/EcgCanvas.vue)

```ts
const y = getNextData()
ctx.moveTo(x, lastY); ctx.lineTo(x + 2, y); ctx.stroke()
if (x % 20 === 0) { ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke() }
```

### ChatWindow.vue（RAG 混合流解析）
- 读取后端流，优先解析 `EVIDENCE_JSON:` 段为证据卡片；其余文本作为回答正文累积。
- 使用 `TextDecoder` 与滚动缓冲，边读边渲染打字机效果。

参考： [frontend/src/components/ChatWindow.vue](SmartMedChain/frontend/src/components/ChatWindow.vue#L1-L60)

```ts
if (buffer.includes('EVIDENCE_JSON:')) {
  const jsonStr = buffer.substring(start + 14, end)
  assistantMessage.evidence = JSON.parse(jsonStr)
}
assistantMessage.content += buffer
```

---

## Three.js 复用封装
- `useThreeScene` 抽象初始化/循环/自适应/清理，减少重复代码与内存泄漏。

参考： [frontend/src/composables/useThreeScene.ts](SmartMedChain/frontend/src/composables/useThreeScene.ts)

```ts
renderer.value.setPixelRatio(Math.min(window.devicePixelRatio, 2))
scene.value.traverse((obj) => { obj.geometry?.dispose(); obj.material?.dispose() })
```

---

## 样式与主题
- Tailwind 扩展配色：赛博医疗与霓虹色板，统一面板与按钮原子类。
- 全局深色背景与玻璃拟态风格，组件局部 `backdrop-blur`。

参考： [frontend/tailwind.config.js](SmartMedChain/frontend/tailwind.config.js#L1-L40)

```js
extend: { colors: { 'cyber-cyan': '#06b6d4', 'neon-cyan': '#00f3ff' },
  animation: { 'scan-vertical': 'scanVertical 3s linear infinite' } }
```

---

## 运行与联调建议
- 前端：`npm run dev`（需要 Node 18+）。如报错，请检查依赖、端口占用、环境变量 `VITE_API_URL`。
- 后端：FastAPI 启动后，流式接口 `/api/chat_stream` 提供 RAG 混合流；前端通过 `fetch` 消费流。
- Mock 环境：开发期可使用 Mock.js 拦截患者与知识库数据，确保页面视觉与交互可演示。

---

## 安全提示
- 在根目录 [Medi.md](Medi.md#L2) 存在明文 API Key（`zhipiai的api`）。建议立即撤销并改为使用 `.env` 文件注入到 `VITE_API_URL`/后端配置，避免泄露风险。可协助自动清理与替换。

---

## 结语
此前端结构清晰、组件划分合理，具备 RAG 透明化与 3D/Canvas 创意展示的亮点。若需要，我可以：
- 生成配套后端接口文档与联调脚本
- 增补 3D 模型加载（GLTF）与材质库演示
- 接入 ECharts/GLSL 着色器增强仪表盘视觉
