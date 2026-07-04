import os
import gc
import time
import shutil
import logging
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain_core.documents import Document
from langchain_chroma import Chroma
from config import UPLOAD_FOLDER, CHROMA_PATH, CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL
from services.document_service import load_meta, save_meta

logger = logging.getLogger(__name__)
embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def load_documents():
    docs = []
    upload_abs = os.path.abspath(UPLOAD_FOLDER)
    meta = load_meta()
    for name in os.listdir(upload_abs):
        path = os.path.join(upload_abs, name)
        logger.info(f"开始处理文件：{name}")
        try:
            if name.endswith(".pdf"):
                loader = PyPDFLoader(path)
                docs.extend(loader.load())
                logger.info(f"PDF {name} 读取成功")
            elif name.endswith(".txt"):
                load_ok = False
                enc_list = ["utf-8-sig", "utf-8", "gbk", "gb2312"]
                for enc in enc_list:
                    try:
                        loader = TextLoader(path, encoding=enc)
                        docs.extend(loader.load())
                        logger.info(f"TXT {name} 编码[{enc}]读取成功")
                        load_ok = True
                        break
                    except Exception:
                        continue
                if not load_ok:
                    logger.error(f"全部编码读取失败：{name}")
                    meta[name]["encoding_err"] = True
                    save_meta(meta)
            elif name.endswith(".csv"):
                loader = CSVLoader(path, encoding="utf-8-sig")
                docs.extend(loader.load())
                logger.info(f"CSV {name} 读取成功")
        except Exception as e:
            logger.error(f"文件{name}读取异常：{repr(e)}")
            meta[name]["is_broken"] = True
            save_meta(meta)
    return docs


def build_vector_full(batch_size: int = 5):
    gc.collect()
    time.sleep(0.5)
    if os.path.exists(CHROMA_PATH):
        shutil.rmtree(CHROMA_PATH)
        logger.info("旧向量库已清空")

    docs = load_documents()
    logger.info(f"总有效文本块数量：{len(docs)}")
    if len(docs) == 0:
        docs.append(Document(page_content="无用户上传业务文档"))

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n"]
    )
    chunks = splitter.split_documents(docs)
    logger.info(f"分片完成，总分片数：{len(chunks)}")

    db = None
    total = len(chunks)
    for i in range(0, total, batch_size):
        batch = chunks[i:i + batch_size]
        if db is None:
            db = Chroma.from_documents(
                documents=batch,
                embedding=embeddings,
                persist_directory=CHROMA_PATH
            )
        else:
            db.add_documents(batch)
    logger.info("向量库全部分片入库完成")
    return total


def build_vector_append(batch_size: int = 5):
    if not os.path.exists(CHROMA_PATH):
        return None
    docs = load_documents()
    if len(docs) == 0:
        return 0
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n"]
    )
    chunks = splitter.split_documents(docs)
    db = Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)
    total = len(chunks)
    for i in range(0, total, batch_size):
        batch = chunks[i:i + batch_size]
        db.add_documents(batch)
    logger.info(f"增量入库完成，新增分片{total}条")
    return total


def clear_vector_store():
    gc.collect()
    time.sleep(0.3)
    if os.path.exists(CHROMA_PATH):
        shutil.rmtree(CHROMA_PATH)