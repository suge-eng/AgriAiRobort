import logging
from fastapi import APIRouter, Query
from openai import APIError, APITimeoutError
from services.rag_service import chat as chat_service, clear_chat_session

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["智能问答"])


@router.get("/chat")
def api_chat(question: str, session_id: str = Query("default")):
    try:
        answer = chat_service(question, session_id)
        return {"code": 200, "answer": answer}
    except APITimeoutError:
        return {"code": 200, "answer": "网络连接中断，云端模型响应超时"}
    except APIError as e:
        err_msg = str(e).lower()
        if "quota" in err_msg or "limit" in err_msg:
            return {"code": 200, "answer": "云端模型接口访问超限"}
        return {"code": 200, "answer": "大模型接口配置异常"}
    except Exception as e:
        logger.error(f"问答异常：{str(e)}")
        return {"code": 200, "answer": "系统繁忙，请稍后再试"}


@router.post("/chat-clear-session")
def api_clear_session(session_id: str = Query(...)):
    clear_chat_session(session_id)
    return {"code": 200, "msg": "当前会话上下文记忆已清空"}