import os
import logging
from fastapi import APIRouter, Query
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from config import UPLOAD_FOLDER
from services.vector_service import (
    build_vector_full, build_vector_append, clear_vector_store
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["向量库管理"])


@router.post("/build-vector")
def api_build_vector(batch_size: int = Query(5, description="分批加载分片大小")):
    try:
        total = build_vector_full(batch_size)
        return {"code": 200, "msg": "轻量化向量库全新构建完成", "total_chunks": total}
    except Exception as e:
        logger.error(f"构建向量库异常：{str(e)}")
        return {"code": 500, "msg": "构建失败"}


@router.post("/build-vector-append")
def api_build_vector_append(batch_size: int = Query(5)):
    try:
        total = build_vector_append(batch_size)
        if total is None:
            return {"code": 400, "msg": "向量库不存在，请先执行全新构建"}
        if total == 0:
            return {"code": 400, "msg": "未读取到任何有效文档"}
        return {"code": 200, "msg": "增量追加入库完成", "total_chunks": total}
    except Exception as e:
        logger.error(f"增量构建异常：{str(e)}")
        return {"code": 500, "msg": "增量入库失败"}


@router.delete("/vector-clear")
def api_clear_vector():
    try:
        clear_vector_store()
        return {"code": 200, "msg": "向量库已一键清空"}
    except PermissionError as e:
        return {"code": 500, "msg": f"文件被占用：{str(e)}"}
    except Exception as e:
        return {"code": 500, "msg": f"清空失败：{str(e)}"}


@router.get("/full-doc")
def get_full_document(filename: str = Query("")):
    all_text = ""
    upload_abs = os.path.abspath(UPLOAD_FOLDER)
    if filename:
        path = os.path.join(upload_abs, filename)
        all_text += f"【文件名：{filename}】\n"
        all_text += _read_file_content(path, filename)
    else:
        for name in os.listdir(upload_abs):
            path = os.path.join(upload_abs, name)
            all_text += f"\n【文件名：{name}】\n"
            all_text += _read_file_content(path, name)
    return {"code": 200, "answer": all_text}


def _read_file_content(path: str, filename: str) -> str:
    try:
        if filename.endswith(".txt"):
            for enc in ["utf-8-sig", "utf-8", "gbk", "gb2312"]:
                try:
                    with open(path, "r", encoding=enc) as f:
                        return f.read()
                except Exception:
                    continue
        elif filename.endswith(".pdf"):
            loader = PyPDFLoader(path)
            return "\n".join(p.page_content for p in loader.load())
        elif filename.endswith(".csv"):
            loader = CSVLoader(path, encoding="utf-8-sig")
            return "\n".join(r.page_content for r in loader.load())
    except Exception:
        return "文件读取失败\n"
    return ""