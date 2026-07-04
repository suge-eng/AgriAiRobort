import os
import re
import logging
from openai import OpenAI, APIError, APITimeoutError
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.chat_history import InMemoryChatMessageHistory, BaseChatMessageHistory
from config import (
    DASHSCOPE_API_KEY, DASHSCOPE_BASE_URL, LLM_MODEL,
    CHROMA_PATH, EMBEDDING_MODEL, TOP_K, MAX_MEMORY_ROUND
)
from database import save_message, get_recent_messages, clear_session as db_clear_session

logger = logging.getLogger(__name__)

embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
SESSION_POOL: dict[str, BaseChatMessageHistory] = {}

client = OpenAI(
    api_key=DASHSCOPE_API_KEY,
    base_url=DASHSCOPE_BASE_URL
)


def get_session_history(sid: str) -> BaseChatMessageHistory:
    if sid not in SESSION_POOL:
        SESSION_POOL[sid] = InMemoryChatMessageHistory()
        db_messages = get_recent_messages(sid, MAX_MEMORY_ROUND)
        for row in db_messages:
            if row["role"] == "user":
                SESSION_POOL[sid].add_message(HumanMessage(row["content"]))
            else:
                SESSION_POOL[sid].add_message(AIMessage(row["content"]))
    return SESSION_POOL[sid]


def trim_chat_history(history: BaseChatMessageHistory):
    all_messages = history.messages
    max_msg_count = MAX_MEMORY_ROUND * 2
    if len(all_messages) > max_msg_count:
        keep_messages = all_messages[-max_msg_count:]
        history.clear()
        for msg in keep_messages:
            history.add_message(msg)


def clear_chat_session(session_id: str):
    if session_id in SESSION_POOL:
        SESSION_POOL[session_id].clear()
        del SESSION_POOL[session_id]
    db_clear_session(session_id)


def chat(question: str, session_id: str = "default") -> str:
    q_strip = question.strip()
    if not q_strip:
        return "请输入有效的农业问题，不可为空"
    if len(q_strip) > 300:
        return "提问内容过长，请精简你的农业问题（限制300字符以内）"
    illegal_pattern = re.compile(r'[<>$%^&*{}|\\~`]')
    clean_q = illegal_pattern.sub("", q_strip)
    if clean_q != q_strip:
        return "提问包含非法特殊符号，请删除符号后重新输入"

    history_store = get_session_history(session_id)
    trim_chat_history(history_store)

    history_context = ""
    for msg in history_store.messages:
        if isinstance(msg, HumanMessage):
            history_context += f"用户历史提问：{msg.content}\n"
        elif isinstance(msg, AIMessage):
            history_context += f"你的历史回答：{msg.content}\n"

    check_prompt = f"""
你是专业农业农技专家，判断用户当前新问题是否属于农业问题。
上下文历史对话：
{history_context}
用户现在新提问：{clean_q}
判断规则：
1. 无关内容 → 只输出【否】
2. 如果是农业问题 → 只输出【是】
仅输出单个汉字，不要任何多余文字、解释、标点
"""
    try:
        check_resp = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": check_prompt}],
            temperature=0
        )
        judge = check_resp.choices[0].message.content.strip()
        if judge != "是":
            return "抱歉，我仅能解答农业相关农技问题"
    except Exception:
        pass

    if not os.path.exists(CHROMA_PATH):
        return "向量库未初始化，请先上传农业文档并构建向量库"

    db = Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)
    retriever = db.as_retriever(search_kwargs={"k": TOP_K})
    docs = retriever.invoke(clean_q)
    logger.info(f"检索召回片段：{[d.page_content for d in docs]}")
    context = "\n".join([d.page_content for d in docs])
    clean_context = context.replace("\n\n", "\n").strip()

    history_str = ""
    for msg in history_store.messages:
        if isinstance(msg, HumanMessage):
            history_str += f"用户提问：{msg.content}\n"
        elif isinstance(msg, AIMessage):
            history_str += f"农技专家回答：{msg.content}\n"

    answer_prompt = """
你是专业农业农技专家，结合上下文对话历史与参考资料作答，禁止编造信息。
如果用户的问题在资料中有，按照资料中的内容进行回答，如果用户问的问题在资料中没有，结合你的专业知识进行回答。
历史对话：
{history_str}
知识库参考：
{clean_context}
用户当前农业提问：{clean_q}
""".format(history_str=history_str, clean_context=clean_context, clean_q=clean_q)

    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": answer_prompt}],
        temperature=0
    )
    answer = resp.choices[0].message.content.strip()

    history_store.add_message(HumanMessage(clean_q))
    history_store.add_message(AIMessage(answer))
    save_message(session_id, "user", clean_q)
    save_message(session_id, "assistant", answer)

    return answer