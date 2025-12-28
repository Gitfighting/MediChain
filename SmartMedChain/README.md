# 智医链・全息健康助手

这是一个集成 RAG（检索增强生成）、3D 数字孪生和流式医学咨询的全栈项目。

## 项目结构

```
SmartMedChain/
├── backend/                 # Python FastAPI 后端
│   ├── app.py               # FastAPI 应用入口
│   ├── rag_engine.py        # LangChain + ChromaDB RAG 引擎
│   ├── requirements.txt      # Python 依赖
│   ├── vector_db/           # 向量数据库（自动生成）
│   ├── documents/           # 医学文档存放处
│   └── .gitignore
├── frontend/                # Vue 3 + TypeScript 前端
│   ├── src/
│   │   ├── components/      # Vue 组件
│   │   │   ├── ThreeBody.vue    # 3D 人体模型
│   │   │   ├── EcgCanvas.vue    # 心电图实时监测
│   │   │   └── ChatWindow.vue   # AI 聊天窗口
│   │   ├── views/           # 页面视图
│   │   │   └── Dashboard.vue    # 主仪表板
│   │   ├── stores/          # Pinia 状态管理
│   │   ├── api/             # API 接口
│   │   ├── router/          # Vue Router 路由
│   │   ├── mock/            # Mock.js 模拟数据
│   │   ├── main.ts          # 应用入口
│   │   ├── App.vue          # 根组件
│   │   ├── style.css        # 全局样式
│   │   └── config.ts        # 配置文件
│   ├── public/              # 静态资源
│   ├── index.html           # HTML 模板
│   ├── package.json         # npm 依赖
│   ├── vite.config.ts       # Vite 构建配置
│   ├── tailwind.config.js   # Tailwind CSS 配置
│   ├── tsconfig.json        # TypeScript 配置
│   └── .gitignore
└── README.md
```

## 快速开始

### 后端设置

1. 安装 Python 依赖（建议使用虚拟环境）

```bash
cd SmartMedChain/backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
```

2. 运行 FastAPI 服务

```bash
python app.py
# 或使用 Uvicorn
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

服务将在 `http://localhost:8000` 启动，API 文档可访问 `http://localhost:8000/docs`

### 前端设置

1. 安装 Node.js 依赖

```bash
cd SmartMedChain/frontend
npm install
```

2. 启动开发服务器

```bash
npm run dev
# 浏览器将自动打开 http://localhost:5173
```

3. 构建生产版本

```bash
npm run build
npm run preview
```

## 核心功能

### 1. RAG 医学知识检索系统

- 使用 ChromaDB 存储医学文档的向量表示
- 支持相似度评分（0-100%）
- 返回原始文档来源和页码
- 流式传输证据数据

**API 端点：**
- `POST /api/chat_stream` - 流式聊天（推荐）
- `POST /api/chat` - 非流式聊天
- `GET /api/health` - 健康检查

### 2. 3D 数字孪生

- 使用 Three.js 渲染交互式人体模型
- 鼠标悬停器官时自动高亮
- 实时旋转动画
- 赛博朋克视觉风格

### 3. 心电图实时监测

- Canvas 绘制高性能波形
- Mock.js 生成模拟生命体征数据
- 科技感网格背景
- 实时更新显示

### 4. AI 诊疗助手

- 集成流式 LLM 响应
- 显示检索到的医学证据
- 患者信息卡片
- 实时交互聊天界面

## 配置说明

### 环境变量

在 `frontend/.env.local` 创建：

```
VITE_API_URL=http://localhost:8000
```

### API Key 配置

后端默认使用本地 HuggingFace 嵌入模型。若要使用智谱 AI 的 API：

在 `backend/rag_engine.py` 中修改：

```python
from langchain_zhipuai.embeddings import ZhipuAIEmbeddings
embeddings = ZhipuAIEmbeddings(
    api_key="your_api_key_here",
    model="embedding-2"
)
```

## 技术栈

### 后端
- **FastAPI** - 异步 Web 框架
- **LangChain** - LLM 应用框架
- **ChromaDB** - 向量数据库
- **Pydantic** - 数据验证

### 前端
- **Vue 3** - 组合式 API
- **TypeScript** - 类型安全
- **Vite** - 快速构建工具
- **Three.js** - 3D 图形库
- **Tailwind CSS** - 原子化 CSS
- **Pinia** - 状态管理
- **Element Plus** - UI 组件库
- **Mock.js** - 数据模拟

## 设计特色

### 赛博医疗主题配色

| 用途 | 颜色 | Hex |
| --- | --- | --- |
| 背景 | Deep Slate | #0f172a |
| 主色 | Neon Cyan | #06b6d4 |
| 强调 | Electric Red | #ef4444 |
| 玻璃 | Slate 800 | #1e293b |

### 玻璃拟态效果

所有卡片均采用：
- 背景模糊（`backdrop-filter: blur(12px)`）
- 半透明背景（`rgba(30, 41, 59, 0.6)`）
- 柔和边框（`border: 1px solid rgba(255, 255, 255, 0.08)`）

## API 响应格式

### 流式聊天响应

```
EVIDENCE_JSON:[{"content":"...","source":"...","page":1,"score":92.5}]\n\n
ANSWER_START:
患者目前的心率变异性表明...
:ANSWER_END
```

前端使用特殊分隔符解析 JSON 证据和文本答案。

## 使用 Huatuo-26M 构建知识库

Huatuo-26M 是中文医疗问答类大规模数据集，常见提供 JSONL/CSV 格式。你可以通过其官方发布页（如 Hugging Face/GitHub 的项目页）下载到本地，然后用本项目的导入脚本写入向量库。

1. 下载数据集文件到 `backend/documents/` 目录，例如 `huatuo-26m.jsonl`。
2. 设置环境变量 `ZHIPUAI_API_KEY`（用于生成嵌入向量）。
3. 运行导入脚本：

```bash
cd SmartMedChain/backend
python ingest_huatuo_26m.py --input ./documents/huatuo-26m.jsonl --format jsonl --qa-fields instruction:output --source Huatuo-26M
```

参数：
- `--input`: 数据文件路径（支持 .jsonl 与 .csv）
- `--format`: 文件格式；不填则按扩展名自动判断
- `--qa-fields`: 问答字段映射（如 question:answer、instruction:output），不提供时脚本会尝试常见键名
- `--chunk-size`: 文本分块大小（默认 1000 字符）
- `--batch-size`: 每批入库条数（默认 200）
- `--source`: 元数据来源名称（用于检索结果显示）

完成后，向量库会保存在 `backend/chroma_db_<embedding_model>/`，与当前的智谱嵌入模型维度一致。前端检索将使用这些文档作为 RAG 证据。

快速测试（内置示例文件）：

```bash
cd SmartMedChain/backend
python ingest_huatuo_26m.py --input ./documents/huatuo_sample.jsonl --format jsonl --qa-fields instruction:output --source HuatuoSample
```

> 提示：Huatuo-26M 的官方下载地址可能更新，请在其官方主页或发布仓库查阅最新链接与使用条款，确保合规使用。

## 常见问题

### Q: 如何添加自定义医学文档？

A: 编辑 `backend/rag_engine.py` 中的 `init_sample_data()` 函数，添加新的文档到 `sample_docs` 列表。

### Q: 前端无法连接后端？

A: 确保：
1. 后端服务运行在 `http://localhost:8000`
2. CORS 已启用（代码中已配置）
3. 防火墙未阻止 8000 端口

### Q: 如何使用真实 LLM API？

A: 在 `backend/app.py` 中修改 `generate_llm_response()` 函数，集成 OpenAI、Claude 或智谱 GLM API。

## 后续扩展

- [ ] 集成真实医学 LLM（GPT-4、Claude 3）
- [ ] 支持 PDF/DOCX 文档上传
- [ ] 患者数据持久化（数据库）
- [ ] 多语言支持
- [ ] 移动端适配
- [ ] WebSocket 实时推送
- [ ] 用户认证系统

## 许可证

MIT License

## 联系方式

项目作者：SmartMedChain Team

---

**提示：** 本项目仅供学习和演示用途，不作为真实医疗建议。
