from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import router
from app.config import settings

# 创建FastAPI应用实例
app = FastAPI(
    title="健康文档语义检索系统",
    description="实现用户上传非结构化健康文档，系统自动向量化并实现自然语言语义检索",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该配置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router, prefix="/api")

# 根路径
@app.get("/")
def read_root():
    return {
        "message": "健康文档语义检索系统",
        "version": "1.0.0",
        "docs": "/docs",
        "client_access_url": "http://localhost:8000",
        "frontend_url": "http://localhost:3001",
        "api_base_url": "http://localhost:8000/api",
        "info": "请使用 http://localhost:8000 访问服务，0.0.0.0:8000 是服务器内部绑定地址"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=True
    )
