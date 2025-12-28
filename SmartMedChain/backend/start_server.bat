@echo off
REM 智医链后端服务启动脚本
echo ========================================
echo 智医链全息健康助手 - 后端服务启动
echo ========================================
echo.

cd /d "%~dp0"

REM 检查 8000 端口是否被占用
netstat -ano | findstr ":8000" >nul
if %errorlevel% == 0 (
    echo [警告] 端口 8000 已被占用
    echo 请先关闭占用该端口的进程，或修改配置使用其他端口
    pause
    exit /b 1
)

REM 激活虚拟环境（如果存在）
if exist venv\Scripts\activate.bat (
    echo [INFO] 激活虚拟环境...
    call venv\Scripts\activate.bat
)

REM 启动服务
echo [INFO] 启动后端服务...
echo [INFO] 服务地址: http://localhost:8000
echo [INFO] API文档: http://localhost:8000/docs
echo [INFO] 按 Ctrl+C 停止服务
echo.

python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload

if %errorlevel% neq 0 (
    echo.
    echo [错误] 服务启动失败！
    echo 请检查：
    echo 1. Python 是否正确安装
    echo 2. 依赖包是否已安装 (pip install -r requirements.txt)
    echo 3. 端口 8000 是否可用
    pause
)
