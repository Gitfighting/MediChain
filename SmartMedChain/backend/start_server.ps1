# 智医链后端服务启动脚本 (PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "智医链全息健康助手 - 后端服务启动" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 进入脚本所在目录
Set-Location $PSScriptRoot

# 检查 8000 端口
$portInUse = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($portInUse) {
    Write-Host "[警告] 端口 8000 已被占用" -ForegroundColor Yellow
    Write-Host "进程 ID: $($portInUse.OwningProcess)" -ForegroundColor Yellow
    $continue = Read-Host "是否尝试终止该进程? (y/n)"
    if ($continue -eq 'y') {
        Stop-Process -Id $portInUse.OwningProcess -Force
        Start-Sleep -Seconds 2
    } else {
        exit 1
    }
}

# 激活虚拟环境
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "[INFO] 激活虚拟环境..." -ForegroundColor Green
    & .\venv\Scripts\Activate.ps1
}

# 启动服务
Write-Host "[INFO] 启动后端服务..." -ForegroundColor Green
Write-Host "[INFO] 服务地址: http://localhost:8000" -ForegroundColor Cyan
Write-Host "[INFO] API文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "[INFO] 按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""

try {
    python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
} catch {
    Write-Host ""
    Write-Host "[错误] 服务启动失败！" -ForegroundColor Red
    Write-Host "请检查：" -ForegroundColor Yellow
    Write-Host "1. Python 是否正确安装" -ForegroundColor Yellow
    Write-Host "2. 依赖包是否已安装 (pip install -r requirements.txt)" -ForegroundColor Yellow
    Write-Host "3. 端口 8000 是否可用" -ForegroundColor Yellow
    Read-Host "按任意键退出"
}
