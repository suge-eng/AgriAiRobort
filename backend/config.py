import os
from dotenv import load_dotenv

load_dotenv()

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
DASHSCOPE_BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen-turbo")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

UPLOAD_FOLDER = "uploads"
CHROMA_PATH = "chroma_db"
META_FILE = "file_meta.json"
CHAT_DB_FILE = "chat_history.db"

CATEGORY_LIST = ["种植技术", "病虫害防治", "养殖技术", "通用农技"]
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_MEMORY_ROUND = 5
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K = 4