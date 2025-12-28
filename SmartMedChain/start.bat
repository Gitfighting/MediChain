@echo off
REM 智医链・全息健康助手 快速启动脚本 (Windows)

echo.
echo =========================================
echo  智医链・全息健康助手 启动系统
echo =========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查 Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js 16+
    pause
    exit /b 1
)

echo [✓] 环境检查完成
echo.

REM 启动后端
echo [启动后端服务...]
cd backend
if not exist venv (
    echo [创建虚拟环境]
    python -m venv venv
)

call venv\Scripts\activate.bat
pip install -q -r requirements.txt
echo [后端依赖安装完成]
echo.

REM 在新窗口启动 FastAPI
start cmd /k "cd %cd% && venv\Scripts\activate.bat && python app.py"
echo [FastAPI 已启动] http://localhost:8000
echo [API 文档] http://localhost:8000/docs
echo.

REM 启动前端
cd ..\frontend
echo [启动前端服务...]

if not exist node_modules (
    echo [安装前端依赖，这可能需要几分钟...]
    call npm install
)

echo.
echo =========================================
echo  所有服务已启动！
echo =========================================
echo.
echo 后端API: http://localhost:8000
echo 前端应用: http://localhost:5173
echo API文档: http://localhost:8000/docs
echo.
echo 按任意键启动前端开发服务器...
pause

npm run dev
