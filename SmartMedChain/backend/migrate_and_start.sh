#!/bin/bash

echo "========================================"
echo "SmartMedChain 迁移到 BGE-M3 + Faiss"
echo "========================================"
echo ""

cd SmartMedChain/backend

echo "[1/4] 安装新依赖..."
pip install faiss-cpu sentence-transformers FlagEmbedding torch numpy tqdm -q
if [ $? -ne 0 ]; then
    echo "❌ 错误: 依赖安装失败"
    exit 1
fi
echo "✅ 依赖安装完成"

echo ""
echo "[2/4] 下载 BGE-M3 模型（首次运行，约2GB）..."
python -c "from FlagEmbedding import BGEM3FlagModel; model = BGEM3FlagModel('BAAI/bge-m3'); print('✅ BGE-M3 模型已下载')"
if [ $? -ne 0 ]; then
    echo "❌ 错误: 模型下载失败，请检查网络"
    exit 1
fi

echo ""
echo "[3/4] 测试 RAG 引擎..."
python rag_engine.py
if [ $? -ne 0 ]; then
    echo "❌ 错误: RAG 引擎测试失败"
    exit 1
fi

echo ""
echo "[4/4] 启动后端服务..."
echo "========================================"
echo "✅ 迁移完成！服务即将启动..."
echo "========================================"
echo ""
echo "访问 http://localhost:8000/docs 查看 API 文档"
echo "按 Ctrl+C 停止服务"
echo ""
python app.py
