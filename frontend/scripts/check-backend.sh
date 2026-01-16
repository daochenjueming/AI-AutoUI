#!/bin/bash

# 检查后端服务
echo "检查后端服务..."

# 尝试连接到后端
if ! curl -s http://127.0.0.1:8000/health > /dev/null 2>&1; then
  echo ""
  echo "⚠️  警告：无法连接到后端服务"
  echo ""
  echo "请确保后端服务正在运行："
  echo "  cd backend"
  echo "  python -m uvicorn app.main:app --reload"
  echo ""
  echo "继续启动前端...（无后端支持）"
  echo ""
fi

echo "✓ 后端检查完成"
