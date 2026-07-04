import os
import sys
import io
import logging

os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

try:
    sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8')
except Exception:
    pass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import UPLOAD_FOLDER, HOST, PORT
from database import init_db
from routes.knowledge import router as knowledge_router
from routes.vector import router as vector_router
from routes.chat import router as chat_router

app = FastAPI(title="农业智能问答助手")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
init_db()

app.include_router(knowledge_router)
app.include_router(vector_router)
app.include_router(chat_router)


@app.get("/")
def index():
    return {"status": "后端服务运行正常"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT)