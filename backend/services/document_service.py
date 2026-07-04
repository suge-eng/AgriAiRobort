import os
import json
from config import UPLOAD_FOLDER, META_FILE, CATEGORY_LIST


def load_meta():
    if not os.path.exists(META_FILE):
        with open(META_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)
    with open(META_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_meta(meta):
    with open(META_FILE, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def get_file_list():
    upload_abs = os.path.abspath(UPLOAD_FOLDER)
    meta = load_meta()
    file_arr = []
    for name in os.listdir(upload_abs):
        file_path = os.path.join(upload_abs, name)
        stat = os.stat(file_path)
        m = meta.get(name, {
            "category": "未分类",
            "is_big_file": False,
            "is_empty": False,
            "is_broken": False,
            "encoding_err": False
        })
        err_tags = []
        if m["is_big_file"]: err_tags.append("超大文件")
        if m["is_empty"]: err_tags.append("空文档")
        if m["is_broken"]: err_tags.append("损坏文件")
        if m["encoding_err"]: err_tags.append("编码异常")
        file_arr.append({
            "filename": name,
            "size": stat.st_size,
            "modify_time": stat.st_mtime,
            "category": m["category"],
            "err_tags": err_tags
        })
    return file_arr


def clean_all_documents():
    import re
    upload_abs = os.path.abspath(UPLOAD_FOLDER)
    meta = load_meta()
    garbage_re = re.compile(r"广告|点击链接|优惠|加微信|联系方式|扫码领取")
    blank_line_re = re.compile(r"\n\s*\n+")
    clean_count = 0
    for filename in os.listdir(upload_abs):
        path = os.path.join(upload_abs, filename)
        if not filename.endswith(".txt"):
            continue
        raw_text = ""
        enc_list = ["utf-8-sig", "utf-8", "gbk", "gb2312"]
        for enc in enc_list:
            try:
                with open(path, "r", encoding=enc) as f:
                    raw_text = f.read()
                break
            except Exception:
                continue
        if not raw_text.strip():
            meta[filename]["is_broken"] = True
            continue
        clean = garbage_re.sub("", raw_text)
        final_text = blank_line_re.sub("\n", clean)
        with open(path, "w", encoding="utf-8-sig") as f:
            f.write(final_text)
        clean_count += 1
    save_meta(meta)
    return clean_count