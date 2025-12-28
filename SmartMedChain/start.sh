#!/bin/bash
# 智医链・全息健康助手 快速启动脚本 (Linux/Mac)

set -e

echo ""
echo "========================================="
echo "  智医链・全息健康助手 启动系统"
echo "========================================="
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到 Python3，请先安装 Python 3.8+"
    exit 1
fi

# 检查 Node.js
if ! command -v node &> /dev/null; then
    echo "[错误] 未检测到 Node.js，请先安装 Node.js 16+"
    exit 1
fi

echo "[✓] 环境检查完成"
echo ""

# 启动后端
echo "[启动后端服务...]"
cd backend

if [ ! -d "venv" ]; then
    echo "[创建虚拟环境]"
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt
echo "[后端依赖安装完成]"
echo ""

# 后台启动 FastAPI
python app.py &
BACKEND_PID=$!
echo "[FastAPI 已启动] PID: $BACKEND_PID"
echo "[API 文档] http://localhost:8000/docs"
sleep 2
echo ""

# 启动前端
cd ../frontend
echo "[启动前端服务...]"

if [ ! -d "node_modules" ]; then
    echo "[安装前端依赖，这可能需要几分钟...]"
    npm install
fi

echo ""
echo "========================================="
echo "  所有服务已启动！"
echo "========================================="
echo ""
echo "后端API: http://localhost:8000"
echo "前端应用: http://localhost:5173"
echo "API文档: http://localhost:8000/docs"
echo ""
echo "后端进程 PID: $BACKEND_PID"
echo ""
echo "启动前端开发服务器..."
npm run dev

# 清理
trap "kill $BACKEND_PID" EXIT
