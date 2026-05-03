@echo off
echo ========================================
echo 废品回收站运营管理平台 - 前端服务启动
echo ========================================

cd /d "%~dp0frontend"

echo 检查Node.js环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Node.js，请先安装Node.js 16+
    pause
    exit /b 1
)

echo 检查依赖...
if not exist "node_modules" (
    echo 安装依赖...
    npm install
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

echo 启动前端开发服务...
echo 服务地址: http://localhost:3000
echo.
echo 按 Ctrl+C 停止服务
echo ========================================

npm run dev

pause
