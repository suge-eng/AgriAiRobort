import os
import json
import logging
from fastapi import APIRouter, UploadFile, File, Query
from config import UPLOAD_FOLDER, META_FILE, CATEGORY_LIST, MAX_FILE_SIZE
from services.document_service import load_meta, save_meta, get_file_list, clean_all_documents

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["知识库管理"])


@router.post("/upload")
async def upload_files(files: list[UploadFile] = File(...)):
    save_names = []
    meta = load_meta()
    for file in files:
        filename = file.filename
        path = os.path.join(UPLOAD_FOLDER, filename)
        content = await file.read()
        with open(path, "wb") as f:
            f.write(content)
        save_names.append(filename)
        file_size = len(content)
        is_big = file_size > MAX_FILE_SIZE
        is_empty = file_size == 0
        meta[filename] = {
            "size": file_size,
            "category": "未分类",
            "is_big_file": is_big,
            "is_empty": is_empty,
            "is_broken": False,
            "encoding_err": False
        }
    save_meta(meta)
    return {"code": 200, "msg": "上传成功", "files": save_names}


@router.get("/file-list")
def api_get_file_list():
    return {"code": 200, "data": get_file_list()}


@router.delete("/file-del")
def delete_file(filename: str = Query(...)):
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(file_path):
        return {"code": 400, "msg": "文件不存在"}
    os.remove(file_path)
    meta = load_meta()
    if filename in meta:
        del meta[filename]
    save_meta(meta)
    return {"code": 200, "msg": f"文件{filename}已删除"}


@router.delete("/file-batch-del")
def batch_delete(filenames: str = Query(...)):
    name_list = json.loads(filenames)
    meta = load_meta()
    for name in name_list:
        path = os.path.join(UPLOAD_FOLDER, name)
        if os.path.exists(path):
            os.remove(path)
        if name in meta:
            del meta[name]
    save_meta(meta)
    return {"code": 200, "msg": f"已批量删除{len(name_list)}个文档"}


@router.post("/file-rename")
def rename_file(old_name: str = Query(...), new_name: str = Query(...)):
    old_path = os.path.join(UPLOAD_FOLDER, old_name)
    new_path = os.path.join(UPLOAD_FOLDER, new_name)
    if not os.path.exists(old_path):
        return {"code": 400, "msg": "原文件不存在"}
    if os.path.exists(new_path):
        return {"code": 400, "msg": "新文件名已存在"}
    os.rename(old_path, new_path)
    meta = load_meta()
    meta[new_name] = meta.pop(old_name)
    save_meta(meta)
    return {"code": 200, "msg": "重命名完成"}


@router.post("/file-set-category")
def set_file_category(filename: str = Query(...), category: str = Query(...)):
    if category not in CATEGORY_LIST:
        return {"code": 400, "msg": f"仅支持分类：{str(CATEGORY_LIST)}"}
    meta = load_meta()
    if filename not in meta:
        return {"code": 400, "msg": "文件不存在"}
    meta[filename]["category"] = category
    save_meta(meta)
    return {"code": 200, "msg": "分类修改成功"}


@router.post("/text-clean")
def clean_all_doc():
    count = clean_all_documents()
    return {"code": 200, "msg": f"文本清洗完成，处理文档数量：{count}"}