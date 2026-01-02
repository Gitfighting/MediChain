# 智医链 · 全息健康助手 (SmartMedChain)

智医链（SmartMedChain）是一个集成 **RAG（检索增强生成）**、**3D 数字孪生**和**实时健康监测**的全栈医疗 AI 助手。本项目旨在通过现代化的技术手段，为用户提供智能化的医疗知识咨询和直观的健康状态感知。

---

## 🌟 核心亮点

- **智能医疗问答 (RAG)**: 基于 LangChain 和 BGE-M3 嵌入模型，结合向量数据库（Faiss/ChromaDB），实现精准的医学知识检索与证据溯源。
- **3D 全息数字孪生**: 使用 Three.js 构建交互式人体模型，通过 3D 可视化直观展示人体器官状态。
- **实时心电图 (ECG)**: 高性能 Canvas 渲染，实时展示模拟生命体征波形。
- **赛博朋克医疗视觉**: 极具未来感的 UI 设计，采用玻璃拟态、霓虹动效等现代视觉风格。

---

## 📂 项目结构

```text
.
├── SmartMedChain/          # 核心应用源码
│   ├── backend/            # FastAPI 后端 (Python)
│   │   ├── app.py          # 服务入口
│   │   ├── rag_engine.py   # RAG 检索逻辑
│   │   └── requirements.txt
│   └── frontend/           # Vue 3 前端 (TypeScript)
│       ├── src/            # 前端源码 (Three.js, Pinia, Router)
│       └── package.json    # 前端依赖
├── documents/              # 原始医学文档存放处
├── faiss_db/               # 预构建的向量数据库 (本地缓存)
├── setup.py                # 一键环境配置脚本
├── start.bat               # Windows 一键启动脚本
├── start.sh                # Linux/Mac 一键启动脚本
└── use_chimed_dataset.py   # ChiMed 数据集处理工具
```

---

## 🚀 快速开始

### 1. 环境准备
- **Python**: 3.8 或更高版本
- **Node.js**: 18.x 或更高版本 (推荐使用 LTS)
- **API Key**: 默认集成智谱 AI (GLM-4)，请在 `.env` 中配置您的密钥。

### 2. 一键初始化
在根目录下运行以下脚本，将自动安装前后端依赖并生成必要的配置文件：
```bash
python setup.py
```

### 3. 启动应用
使用以下脚本同时启动后端 API 和前端开发服务器：

**Windows:**
```powershell
.\start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

---

## 🛠 技术栈

### 后端 (Backend)
- **FastAPI**: 异步高性能 Web 框架。
- **LangChain**: 强大的 LLM 应用编排。
- **Faiss**: 高性能向量相似度检索。
- **BGE-M3**: 领先的中文医学语义嵌入模型。

### 前端 (Frontend)
- **Vue 3 (Composition API)**: 现代化响应式框架。
- **Three.js**: 渲染复杂的 3D 数字孪生模型。
- **Tailwind CSS**: 原子化、响应式样式设计。
- **Canvas API**: 绘制极致流畅的心电图波形。

---

## 📝 开发者指南

- **添加知识库**: 将医疗 PDF/TXT 放入 `SmartMedChain/backend/documents`，运行 `ingest_huatuo_26m.py` 进行向量化。
- **自定义 3D 模型**: 编辑 `SmartMedChain/frontend/src/components/ThreeBody.vue` 修改人体交互逻辑。
- **UI 色调**: 在 `frontend/tailwind.config.js` 中调整赛博风格配色。

---

## ⚖️ 免责声明
本项目仅供科研与学习参考，所提供的医疗建议由 AI 生成，**不能**替代专业医生的诊断与治疗。

---
© 2024 SmartMedChain Team | 助力全息智慧医疗
