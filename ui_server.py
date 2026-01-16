#!/usr/bin/env python3
"""
简单的 UI 预览服务器
用于展示 AI-AutoUI 应用的界面效果
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

app = FastAPI(title="AI-AutoUI UI Preview")

@app.get("/")
async def root():
    """首页重定向到 UI 预览"""
    return FileResponse("/workspaces/AI-AutoUI/ui_preview.html")

@app.get("/ui_preview.html")
async def ui_preview():
    """提供 UI 预览页面"""
    return FileResponse("/workspaces/AI-AutoUI/ui_preview.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8888,
        log_level="info"
    )
