import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .routers import system, config, versions, ldap, users


def create_app() -> FastAPI:
    app = FastAPI(
        title="Samba Admin API (AD DC)",
        version="1.0.0",
    )

    # CORS：开发阶段允许前端访问（生产再收紧）
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(system.router, prefix="/api/system", tags=["system"])
    app.include_router(config.router, prefix="/api/config", tags=["config"])
    app.include_router(versions.router, prefix="/api/versions", tags=["versions"])
    app.include_router(ldap.router, prefix="/api/ldap", tags=["ldap"])
    app.include_router(users.router, prefix="/api/users", tags=["users"])

    @app.get("/health")
    def health():
        return {"ok": True, "mode": "ad-dc"}

    return app

# 1. 创建 FastAPI 实例
app = create_app()


# ====== 下面是我们新增的：整合前端静态页面的核心代码 ======

# 获取 backend 目录的绝对路径
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST_DIR = os.path.join(BACKEND_DIR, "dist")

# 如果 dist 文件夹存在，则挂载前端页面
if os.path.exists(DIST_DIR):
    
    # 挂载 JS, CSS 等前端静态资源
    assets_dir = os.path.join(DIST_DIR, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    # 访问根目录时，返回前端网页
    @app.get("/")
    async def serve_spa():
        return FileResponse(os.path.join(DIST_DIR, "index.html"))

    # (防白屏兜底配置) 如果前端使用了路由跳转，刷新页面时防止报 404
    @app.get("/{catchall:path}")
    async def fallback(catchall: str):
        # 只要不是请求后端 api 接口的，全部分配给前端网页处理
        if not catchall.startswith("api/"):
            return FileResponse(os.path.join(DIST_DIR, "index.html"))