# 农业智能问答助手 🌾

基于 **LangChain + ChromaDB + 通义千问大模型** 的轻量化 RAG（检索增强生成）农业智能问答系统。

## ✨ 功能特性

- **多格式语料导入**：支持 PDF / TXT / CSV 批量上传，自动编码兼容
- **语料预处理**：文本清洗（广告过滤 / 乱码去除 / 空行合并）、四大分类归档、异常文件可视化标记
- **向量库管理**：本地 ChromaDB 文件向量库，支持全新构建 / 增量追加双模式，低配笔记本友好
- **RAG 智能问答**：语义检索 + 大模型生成，内置领域意图识别拦截无关提问
- **多轮对话**：独立会话上下文记忆，支持会话级清空释放内存
- **对话历史持久化**：SQLite 持久化存储对话记录
- **可视化管理**：Vue 3 + Element Plus 前端，文件管理 / 向量构建 / 问答 / 配置一站式面板

## 🏗️ 技术栈

| 层级 | 技术 |
|------|------|
| **后端框架** | FastAPI |
| **RAG 管线** | LangChain (langchain / langchain-community / langchain-chroma / langchain-huggingface) |
| **向量数据库** | ChromaDB |
| **嵌入模型** | HuggingFace `all-MiniLM-L6-v2` |
| **生成大模型** | 通义千问 (OpenAI 兼容接口) |
| **持久化** | SQLite |
| **前端框架** | Vue 3 + Vite |
| **UI 组件** | Element Plus |
| **部署** | Docker / Docker Compose |

## 📁 项目结构

```
.
├── backend/                      # 后端
│   ├── app.py                    # FastAPI 入口
│   ├── config.py                 # 配置管理
│   ├── database.py               # SQLite 对话历史持久化
│   ├── requirements.txt          # 依赖清单
│   ├── Dockerfile                # 容器化配置
│   ├── .env                      # 环境变量 (API Key，不提交)
│   ├── routes/                   # API 路由
│   │   ├── knowledge.py          # 知识库管理
│   │   ├── vector.py             # 向量库管理
│   │   └── chat.py               # 智能问答
│   ├── services/                 # 业务逻辑
│   │   ├── document_service.py   # 文档处理
│   │   ├── vector_service.py     # 向量构建
│   │   └── rag_service.py        # RAG 问答
│   └── tests/                    # 单元测试
│       └── test_chat.py
├── agri-rag-front/               # 前端
│   ├── src/
│   │   ├── App.vue               # 主页面
│   │   ├── main.js               # 入口
│   │   └── config.js             # API 配置
│   ├── vite.config.js
│   ├── Dockerfile
│   └── .env
└── docker-compose.yml             # 一键部署
```

## 🚀 快速开始

### 方式一：本地运行

**1. 后端**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env，填入你的通义千问 API Key
python app.py
# 后端服务运行于 http://127.0.0.1:8000
```

**2. 前端**
```bash
cd agri-rag-front
npm install
npm run dev
# 前端运行于 http://127.0.0.1:5173
```

### 方式二：Docker 部署

```bash
docker-compose up -d
```

- 后端：http://localhost:8000
- 前端：http://localhost:3000

## 📖 使用流程

1. **上传语料** → 在「语料预处理」面板批量上传农业文档（PDF/TXT/CSV）
2. **清洗分类** → 一键文本清洗，按「种植技术 / 病虫害防治 / 养殖技术 / 通用农技」分类归档
3. **构建向量库** → 选择「全新构建」或「增量追加」，系统自动分片嵌入
4. **智能问答** → 在「RAG 智能问答」面板输入问题，系统检索知识库并结合上下文生成答案

## 🔧 配置项

通过 `backend/.env` 配置：

| 变量 | 说明 | 示例 |
|------|------|------|
| `DASHSCOPE_API_KEY` | 通义千问 API 密钥 | `sk-xxxx` |
| `DASHSCOPE_BASE_URL` | 接口地址 | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `LLM_MODEL` | 生成模型 | `qwen-turbo` |
| `EMBEDDING_MODEL` | 嵌入模型 | `all-MiniLM-L6-v2` |
| `HOST` / `PORT` | 服务监听 | `127.0.0.1` / `8000` |

## 🧪 运行测试

```bash
cd backend
pytest tests/ -v
```

## ⚠️ 注意事项

- 本项目的 API Key 通过环境变量管理，**请勿硬编码提交**
- 语料文件、向量数据库不在版本控制中
- 首次启动需上传文档并构建向量库后方可进行问答

## 📄 License

MIT License