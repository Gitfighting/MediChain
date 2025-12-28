# Python 依赖包安装指南

## 快速开始

```bash
# 进入后端目录
cd SmartMedChain/backend

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

---

## 分模块安装

### 方案1：最小安装（仅API服务，使用智谱AI云端嵌入）

```bash
pip install fastapi uvicorn pydantic python-multipart sqlalchemy passlib[bcrypt] python-jose[cryptography] langchain langchain-zhipuai chromadb zhipuai python-dotenv
```

**适用场景**：
- 测试演示环境
- 无GPU服务器
- 使用智谱AI API（需要付费）

**资源需求**：
- RAM: 2GB+
- 磁盘: 500MB

---

### 方案2：本地推理（BGE-M3 + Faiss，完全离线）

```bash
# 基础包
pip install -r requirements.txt

# GPU加速（可选，需要CUDA 11.8+）
pip uninstall faiss-cpu -y
pip install faiss-gpu torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**适用场景**：
- 生产环境
- 离线部署
- 成本优化（免API费用）

**资源需求**：
- RAM: 8GB+（CPU推理）
- RAM: 4GB+ / VRAM: 6GB+（GPU推理）
- 磁盘: 3GB（模型文件）

---

## 依赖包分类说明

### 核心框架
| 包名 | 版本 | 作用 |
|------|------|------|
| fastapi | >=0.109.0 | Web框架，提供RESTful API |
| uvicorn | >=0.27.0 | ASGI服务器，支持流式响应 |
| pydantic | >=2.5.0 | 数据验证与序列化 |

### RAG 引擎
| 包名 | 版本 | 作用 |
|------|------|------|
| langchain | >=0.1.0 | RAG框架核心 |
| langchain-zhipuai | >=0.1.0 | 智谱AI GLM-4集成 |
| faiss-cpu | >=1.7.4 | 向量检索（CPU） |
| sentence-transformers | >=2.2.2 | 句子嵌入框架 |
| FlagEmbedding | >=1.2.0 | BGE-M3模型 |

### 数据库
| 包名 | 版本 | 作用 |
|------|------|------|
| sqlalchemy | >=2.0.0 | ORM框架 |
| alembic | >=1.13.0 | 数据库迁移 |
| chromadb | >=0.4.0 | 向量数据库（备选） |

### 认证与安全
| 包名 | 版本 | 作用 |
|------|------|------|
| passlib[bcrypt] | >=1.7.4 | 密码加密 |
| python-jose[cryptography] | >=3.3.0 | JWT Token |

---

## 环境变量配置

创建 `.env` 文件：

```bash
# 智谱AI配置（如使用云端服务）
ZHIPUAI_API_KEY=your_api_key_here
ZHIPUAI_MODEL=glm-4-flash

# JWT密钥（生产环境请修改）
SECRET_KEY=your-secret-key-please-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# HuggingFace镜像（国内加速）
HF_ENDPOINT=https://hf-mirror.com

# 数据库路径
DATABASE_URL=sqlite:///./users.db

# 向量库配置
VECTOR_DB_TYPE=faiss  # 可选: faiss, chromadb
EMBEDDING_MODEL=bge-m3  # 可选: bge-m3, zhipuai
```

---

## 首次运行检查

```bash
# 检查依赖安装
python test_install.py

# 预期输出示例：
# ✅ FastAPI: 0.109.2
# ✅ LangChain: 0.1.5
# ✅ ChromaDB: 0.4.22
# ✅ FlagEmbedding: 1.2.3
# ✅ PyTorch: 2.1.2 (CUDA: True)
```

---

## 常见问题

### Q1: 安装 faiss-cpu 失败
```bash
# 问题：缺少编译工具链
# 解决：使用预编译包
pip install faiss-cpu --no-build-isolation
```

### Q2: torch 安装后无法使用GPU
```bash
# 检查CUDA版本
nvidia-smi

# 重新安装对应版本（以CUDA 11.8为例）
pip uninstall torch torchvision torchaudio -y
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Q3: BGE-M3 模型下载慢
```bash
# 方案1：使用镜像站点
export HF_ENDPOINT=https://hf-mirror.com

# 方案2：手动下载
# 1. 从 https://hf-mirror.com/BAAI/bge-m3 下载模型文件
# 2. 放置到 ~/.cache/huggingface/hub/models--BAAI--bge-m3/
```

### Q4: Windows 下 python-magic 安装失败
```bash
# Windows 使用 python-magic-bin
pip install python-magic-bin
```

### Q5: 内存不足（OOM）
```python
# 在 rag_engine.py 中减少批处理大小
encode_kwargs = {
    "batch_size": 4,  # 默认16，可降低到4或2
    "normalize_embeddings": True
}
```

---

## 性能优化建议

### CPU环境
```bash
# 使用MKL加速
pip install mkl mkl-service

# 设置线程数（在脚本中）
import torch
torch.set_num_threads(4)  # 根据CPU核心数调整
```

### GPU环境
```bash
# 安装GPU版本
pip install faiss-gpu torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 设置设备（在 rag_engine.py 中）
device = 'cuda' if torch.cuda.is_available() else 'cpu'
```

---

## 依赖更新策略

```bash
# 查看过时包
pip list --outdated

# 更新特定包（谨慎操作，可能破坏兼容性）
pip install --upgrade langchain langchain-core langchain-community

# 冻结当前版本（生产环境）
pip freeze > requirements.lock.txt
```

---

## 生产环境部署

```bash
# 1. 使用 gunicorn + uvicorn workers
pip install gunicorn

# 2. 启动命令
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# 3. 使用 Docker（推荐）
# 见 Dockerfile
```

---

## 相关文档

- [requirements.txt](requirements.txt) - 依赖清单
- [test_install.py](test_install.py) - 依赖检查脚本
- [README.md](../README.md) - 项目总览
