@echo off
REM 检查后端服务

echo 检查后端服务...

REM 尝试连接到后端
curl -s http://127.0.0.1:8000/health > nul 2>&1

if errorlevel 1 (
    echo.
    echo 警告: 无法连接到后端服务
    echo.
    echo 请确保后端服务正在运行:
    echo   cd backend
    echo   python -m uvicorn app.main:app --reload
    echo.
    echo 继续启动前端...（无后端支持）
    echo.
) else (
    echo ✓ 后端连接正常
)
