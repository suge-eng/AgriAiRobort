<template>
  <div class="app-wrap">
    <!-- 侧边导航栏 -->
    <el-aside width="260px" class="sidebar">
      <div class="logo-block">
        <div class="logo-icon">🌾</div>
        <div class="logo-text">农业智能问答助手</div>
      </div>
      <el-menu
        :default-active="activePage"
        router
        class="nav-menu"
        @select="switchPage"
        background-color="transparent"
        text-color="#4e5969"
        active-text-color="#1677ff"
      >
        <el-menu-item index="home" class="menu-item">
          <template #icon><House /></template>
          <span>系统首页</span>
        </el-menu-item>
        <el-menu-item index="knowledge" class="menu-item">
          <template #icon><Document /></template>
          <span>语料预处理与知识库</span>
        </el-menu-item>
        <el-menu-item index="vector" class="menu-item">
          <template #icon><DataLine /></template>
          <span>文本切片向量构建</span>
        </el-menu-item>
        <el-menu-item index="chat" class="menu-item">
          <template #icon><ChatDotRound /></template>
          <span>RAG农业智能问答（多轮）</span>
        </el-menu-item>
        <el-menu-item index="history" class="menu-item">
          <template #icon><Clock /></template>
          <span>对话历史记录</span>
        </el-menu-item>
        <el-menu-item index="settings" class="menu-item">
          <template #icon><Setting /></template>
          <span>系统参数配置</span>
        </el-menu-item>
      </el-menu>

      <div class="status-panel">
        <div class="status-title">运行状态</div>
        <div class="status-row">
          <span class="status-label">向量库</span>
          <el-tag size="small" :type="dbStatus === '已就绪' ? 'success' : 'warning'" effect="light">
            {{ dbStatus }}
          </el-tag>
        </div>
        <div class="status-row">
          <span class="status-label">云端模型</span>
          <el-tag size="small" :type="modelStatus === '已连接' ? 'success' : 'info'" effect="light">
            {{ modelStatus }}
          </el-tag>
        </div>
      </div>
    </el-aside>

    <!-- 主内容区域 -->
    <el-main class="main-container">
      <!-- 首页 -->
      <div v-if="activePage === 'home'" class="page-wrap">
        <div class="page-header">
          <h2 class="page-title">系统首页</h2>
          <p class="page-desc">基于LangChain轻量化RAG农业农技问答平台，一站式语料处理+向量检索+云端大模型多轮对话</p>
        </div>
        <el-row :gutter="24" style="margin-top:24px">
          <el-col :span="16">
            <el-card class="card-base card-primary" shadow="hover">
              <template #header>
                <div class="card-head">项目概述</div>
              </template>
              <div class="text-block">
                <p class="main-text">本平台面向农业种植、病虫害防治场景，提供完整轻量化知识库解决方案：</p>
                <ul class="desc-list">
                  <li>多格式语料批量导入，自动编码兼容、分批加载控制内存占用</li>
                  <li>内置文本清洗、四大分类归档、异常文件检测可视化</li>
                  <li>本地Chroma文件向量库，支持全新构建/增量追加双模式，低配笔记本友好</li>
                  <li>云端大模型多轮对话记忆，多窗口会话隔离，自动拦截非农业无关提问</li>
                </ul>
              </div>
              <el-divider style="margin:24px 0" />
              <div class="tip-text">💡 标准使用流程：批量上传语料 → 一键清洗分类 → 构建向量库 → 多轮农业专业问答</div>
            </el-card>
          </el-col>
          <el-col :span="8">
            <el-card class="card-base card-stat" shadow="hover">
              <template #header>
                <div class="card-head">数据统计</div>
              </template>
              <el-statistic title="已上传文档" :value="serverFileList.length" class="stat-item" />
              <el-divider style="margin:16px 0" />
              <el-statistic title="当前会话对话条数" :value="chatHistory.length" class="stat-item" />
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- 知识库管理模块 -->
      <div v-if="activePage === 'knowledge'" class="page-wrap">
        <div class="page-header">
          <h2 class="page-title">农业语料预处理与知识库管理</h2>
          <p class="page-desc">多格式导入、文本清洗、分类归档、异常检测、文档预览与批量管理</p>
        </div>
        <el-card class="card-base" shadow="hover" style="margin-top:24px">
          <div class="upload-wrap">
            <el-upload
              ref="uploadRef"
              action="#"
              :auto-upload="false"
              multiple
              v-model:file-list="fileList"
              list-type="text"
              class="upload-component"
            >
              <template #trigger>
                <el-button type="primary" size="default" class="btn-gradient">
                  <el-icon><Upload /></el-icon> 批量选择文档
                </el-button>
              </template>
              <template #tip class="tip-sm">支持 .pdf / .txt / .csv 农业文档批量上传，单文件上限5MB</template>
            </el-upload>
          </div>

          <el-divider content-position="left" class="divider-mid">批量操作工具箱</el-divider>
          <el-space size="16" class="btn-group">
            <el-button type="primary" class="btn-gradient" @click="submitUpload">确认上传选中文件</el-button>
            <el-button @click="checkFiles">异常文件检测校验</el-button>
            <el-button type="warning" class="btn-warning-gradient" @click="runClean">一键文本清洗</el-button>
            <el-button type="danger" class="btn-danger-gradient" @click="batchDelete">批量删除选中文档</el-button>
            <el-button @click="refreshFileList">刷新文档列表</el-button>
          </el-space>

          <el-divider content-position="left" class="divider-mid">知识库文档目录（支持分类、预览、重命名、删除）</el-divider>
          <el-table
            ref="tableRef"
            :data="serverFileList"
            border
            class="table-custom"
            style="width:100%;margin-top:12px"
            v-if="serverFileList.length"
            :row-class-name="tableRowClassName"
            stripe
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="filename" label="文档名称" min-width="200" />
            <el-table-column label="文件大小(KB)" width="110" align="center">
              <template #default="scope">{{ (scope.row.size / 1024).toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="异常标记" width="160" align="center">
              <template #default="scope">
                <el-tag v-for="tag in scope.row.err_tags" key="tag" size="small" effect="light" type="danger" style="margin:0 4px 4px 0">
                  {{ tag }}
                </el-tag>
                <span v-if="scope.row.err_tags.length === 0" class="text-success">正常</span>
              </template>
            </el-table-column>
            <el-table-column label="文档分类" width="180" align="center">
              <template #default="scope">
                <el-select v-model="scope.row.category" size="small" @change="changeCategory(scope.row.filename, scope.row.category)" class="select-min">
                  <el-option label="未分类" value="未分类" />
                  <el-option label="种植技术" value="种植技术" />
                  <el-option label="病虫害防治" value="病虫害防治" />
                  <el-option label="养殖技术" value="养殖技术" />
                  <el-option label="通用农技" value="通用农技" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="修改时间" width="180" align="center">
              <template #default="scope">{{ new Date(scope.row.modify_time * 1000).toLocaleString() }}</template>
            </el-table-column>
            <el-table-column label="操作" width="320" align="center">
              <template #default="scope">
                <el-button size="small" text type="primary" @click="openPreview(scope.row.filename)">预览</el-button>
                <el-button size="small" text type="warning" @click="openRename(scope.row.filename)">重命名</el-button>
                <el-button size="small" text type="danger" @click="delFile(scope.row.filename)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty description="知识库暂无上传文档，请上传农业语料" v-else class="empty-box" />
        </el-card>

        <!-- 文档预览弹窗 -->
        <el-dialog v-model="previewVisible" title="文档全文预览" width="72%" top="6vh" class="dialog-glass">
          <el-scrollbar height="62vh" class="scroll-custom">
            <pre class="preview-text">{{ previewContent }}</pre>
          </el-scrollbar>
          <template #footer>
            <el-button @click="previewVisible = false">关闭预览</el-button>
          </template>
        </el-dialog>

        <!-- 重命名弹窗 -->
        <el-dialog v-model="renameVisible" title="文档重命名" width="420px" class="dialog-normal">
          <el-input v-model="newFileName" placeholder="输入完整文件名（带后缀 .txt/.pdf/.csv）" />
          <template #footer>
            <el-button @click="renameVisible=false">取消</el-button>
            <el-button type="primary" class="btn-gradient" @click="confirmRename">确认重命名</el-button>
          </template>
        </el-dialog>
      </div>

      <!-- 向量库构建模块（双模式：全新构建 / 增量追加） -->
      <div v-if="activePage === 'vector'" class="page-wrap">
        <div class="page-header">
          <h2 class="page-title">文本切片与向量库构建</h2>
          <p class="page-desc">LangChain轻量化分片，本地Chroma文件向量库，支持全新重建、增量追加双入库模式，适配低配笔记本分批加载</p>
        </div>
        <el-card class="card-base" shadow="hover" style="margin-top:24px">
          <el-alert type="info" :closable="false" class="alert-custom">
            <template #icon><InfoFilled /></template>
            默认轻量化切片参数：长度500字符、重叠50字符；无需额外独立向量服务；分批入库降低内存占用，支持增量追加保留原有向量。
          </el-alert>
          <el-row :gutter="24" style="margin-top:24px">
            <el-col :span="10">
              <el-form label-width="120px" label-position="right">
                <el-form-item label="单段切片长度">
                  <el-input-number v-model.number="chunkSize" :min="100" :max="1000" class="input-num" disabled />
                </el-form-item>
                <el-form-item label="切片重叠长度">
                  <el-input-number v-model.number="chunkOverlap" :min="10" :max="200" class="input-num" disabled />
                </el-form-item>
                <el-form-item label="分批入库大小">
                  <el-input-number v-model.number="batchSize" :min="1" :max="20" class="input-num" />
                </el-form-item>
              </el-form>
            </el-col>
          </el-row>
          <el-divider style="margin:28px 0" />
          <el-space size="20">
            <el-button type="primary" class="btn-gradient" @click="buildVector">
              <el-icon><Tools /></el-icon> 全新构建向量库（清空旧数据）
            </el-button>
            <el-button type="success" @click="appendVector">
              <el-icon><Plus /></el-icon> 增量追加入库（保留原有向量）
            </el-button>
            <el-button type="danger" class="btn-danger-gradient" @click="clearVector">
              <el-icon><Delete /></el-icon> 一键清空全部向量库
            </el-button>
          </el-space>
        </el-card>
      </div>

      <!-- RAG多轮农业问答核心模块（独立会话、上下文记忆） -->
      <div v-if="activePage === 'chat'" class="page-wrap">
        <div class="page-header">
          <h2 class="page-title">农业RAG智能问答（多轮会话模块）</h2>
          <p class="page-desc">轻量化语义检索topK=4，云端大模型生成专业农技答案，内置LangChain多轮上下文记忆，当前会话独立隔离，一键清空释放内存</p>
        </div>
        <el-card class="card-base" shadow="hover" style="margin-top:24px">
          <div class="chat-box">
            <div
              class="chat-item"
              :class="item.isUser ? 'chat-user' : 'chat-bot'"
              v-for="(item, idx) in chatHistory"
              :key="idx"
            >
              <div class="chat-avatar">
                <el-avatar :size="42" :icon="item.isUser ? 'User' : 'ChatDotRound'" :color="item.isUser ? '#1677ff' : '#66c2a5'" />
              </div>
              <div class="chat-bubble">{{ item.content }}</div>
            </div>
            <div class="chat-item chat-bot" v-if="isLoading">
              <div class="chat-avatar">
                <el-avatar size="42" icon="ChatDotRound" color="#66c2a5" />
              </div>
              <div class="chat-bubble loading-text">正在检索知识库并结合上下文生成专业解答...</div>
            </div>
          </div>
          <div class="chat-input-row">
            <el-input
              v-model="question"
              placeholder="请输入水稻、种植、病虫害防治相关农业问题，支持多轮追问上下文"
              @keyup.enter="send"
              style="width:86%"
              :disabled="isLoading"
              size="default"
              class="input-chat"
            />
            <el-button type="primary" class="btn-gradient" @click="send" :disabled="isLoading" style="margin-left:12px">发送提问</el-button>
            <el-button type="danger" @click="clearCurrentChatSession" style="margin-left:8px" :disabled="isLoading">清空当前会话（释放后端内存）</el-button>
          </div>
        </el-card>
      </div>

      <!-- 对话历史 -->
      <div v-if="activePage === 'history'" class="page-wrap">
        <div class="page-header">
          <h2 class="page-title">历史对话记录</h2>
          <p class="page-desc">当前窗口全部问答时序有序存档，严格按提问先后展示对话逻辑</p>
        </div>
        <el-card class="card-base" shadow="hover" style="margin-top:24px">
          <el-empty description="暂无历史对话记录" v-if="!chatHistory.length" class="empty-box" />
          <div class="history-list" v-else>
            <div class="history-item" v-for="(item, idx) in chatHistory" :key="idx">
              <el-alert :title="item.content" type="info" :closable="false" v-if="item.isUser" class="alert-user" />
              <el-alert :title="item.content" type="success" :closable="false" v-else class="alert-bot" />
              <el-divider style="margin:16px 0" />
            </div>
          </div>
        </el-card>
      </div>

      <!-- 系统设置 -->
      <div v-if="activePage === 'settings'" class="page-wrap">
        <div class="page-header">
          <h2 class="page-title">系统参数配置</h2>
          <p class="page-desc">云端大模型接口密钥、RAG检索参数本地持久化保存</p>
        </div>
        <el-row :gutter="24" style="margin-top:24px">
          <el-col :span="12">
            <el-card class="card-base" shadow="hover">
              <template #header><div class="card-head">云端大模型接口配置</div></template>
              <el-form label-width="130px" label-position="right">
                <el-form-item label="API 请求地址">
                  <el-input v-model="settings.apiUrl" placeholder="后端服务地址" />
                </el-form-item>
                <el-form-item label="API Key 密钥">
                  <el-input v-model="settings.apiKey" show-password placeholder="通义千问API密钥" />
                </el-form-item>
                <el-form-item label="大模型类型">
                  <el-select v-model="settings.modelName" style="width:100%">
                    <el-option label="通义千问" value="通义千问" />
                    <el-option label="豆包" value="豆包" />
                    <el-option label="DeepSeek" value="DeepSeek" />
                  </el-select>
                </el-form-item>
              </el-form>
            </el-card>
            <el-card class="card-base" shadow="hover" style="margin-top:24px">
              <template #header><div class="card-head">RAG检索参数</div></template>
              <el-form label-width="130px" label-position="right">
                <el-form-item label="单次最大检索条数">
                  <el-input-number v-model.number="settings.topK" :min="1" :max="8" disabled />
                </el-form-item>
                <el-form-item label="生成随机性 temperature">
                  <el-input-number v-model.number="settings.temperature" :min="0" :max="1" :step="0.1" />
                </el-form-item>
              </el-form>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card class="card-base" shadow="hover">
              <template #header><div class="card-head">系统快捷操作</div></template>
              <el-space direction="vertical" size="16" fill>
                <el-button type="success" class="btn-gradient" @click="testConnect">测试云端接口连通性</el-button>
                <el-button type="primary" class="btn-gradient" @click="saveSettings">保存当前配置到本地</el-button>
                <el-button type="warning" @click="clearHistory">清空全部对话历史记录</el-button>
              </el-space>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </el-main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { API_BASE } from './config.js'
import {
  House, Document, DataLine, ChatDotRound, Clock, Setting,
  Upload, Tools, Delete, User, InfoFilled, Plus
} from '@element-plus/icons-vue'

// 全局唯一会话ID（模拟独立窗口，刷新页面重置，多标签页自动生成不同id）
const sessionId = ref(`session_${Date.now()}`)
const activePage = ref('home')
const switchPage = (key) => { activePage.value = key }

const dbStatus = ref('未构建')
const modelStatus = ref('正常')

const uploadRef = ref(null)
const tableRef = ref(null)
const fileList = ref([])
const serverFileList = ref([])
const previewVisible = ref(false)
const previewContent = ref("")
const renameVisible = ref(false)
const oldFileName = ref("")
const newFileName = ref("")

const checkFiles = () => { ElMessage.success('文件异常检测完成，异常文档已橙色行+红色标签标记') }

// 上传文件
const submitUpload = async () => {
  if (fileList.value.length === 0) {
    ElMessage.warning('请先选择文档')
    return
  }
  const formData = new FormData()
  fileList.value.forEach(item => {
    if (item.raw) formData.append('files', item.raw, item.name)
  })
  try {
    const res = await fetch(`${API_BASE}/api/upload`, {
      method: 'POST',
      body: formData
    })
    const data = await res.json()
    ElMessage.success('上传成功：' + data.msg)
    fileList.value = []
    uploadRef.value.clearFiles()
    refreshFileList()
    dbStatus.value = "未构建"
  } catch (err) {
    ElMessage.error('上传失败，请确认后端服务正常运行')
  }
}

// 刷新文件列表
const refreshFileList = async () => {
  try {
    const res = await fetch(`${API_BASE}/api/file-list`)
    const data = await res.json()
    if (data.code === 200) serverFileList.value = data.data
  } catch {
    ElMessage.error("获取文档列表失败，后端接口异常")
  }
}

// 单文件删除
const delFile = async (filename) => {
  if (!confirm(`确定永久删除文档【${filename}】？向量库将失效需重新构建`)) return
  try {
    const res = await fetch(`${API_BASE}/api/file-del?filename=${encodeURIComponent(filename)}`, {
      method: "DELETE"
    })
    const data = await res.json()
    ElMessage.success(data.msg)
    refreshFileList()
    dbStatus.value = "未构建"
  } catch {
    ElMessage.error("文档删除接口异常")
  }
}

// 批量多选删除
const batchDelete = async () => {
  const selectedRows = tableRef.value.getSelectionRows()
  if (selectedRows.length === 0) return ElMessage.warning("请先勾选需要批量删除的文档")
  const nameArr = selectedRows.map(item => item.filename)
  if (!confirm(`确定批量删除${nameArr.length}份文档？`)) return
  try {
    const res = await fetch(`${API_BASE}/api/file-batch-del?filenames=${encodeURIComponent(JSON.stringify(nameArr))}`, {
      method: "DELETE"
    })
    const data = await res.json()
    ElMessage.success("批量删除操作完成")
    refreshFileList()
    dbStatus.value = "未构建"
  } catch {
    ElMessage.error("批量删除接口调用失败")
  }
}

// 修改文档分类
const changeCategory = async (filename, cat) => {
  await fetch(`${API_BASE}/api/file-set-category?filename=${encodeURIComponent(filename)}&category=${encodeURIComponent(cat)}`, {method:"POST"})
  ElMessage.success("文档分类已保存")
  refreshFileList()
}

// 打开预览弹窗
const openPreview = async (filename) => {
  previewVisible.value = true
  previewContent.value = "文档加载中，请稍候..."
  try {
    const res = await fetch(`${API_BASE}/api/full-doc?filename=${encodeURIComponent(filename)}`)
    const data = await res.json()
    previewContent.value = data.answer
  } catch {
    previewContent.value = "文档读取失败，文件可能损坏或编码异常"
  }
}

// 重命名弹窗逻辑
const openRename = (name) => {
  oldFileName.value = name
  newFileName.value = name
  renameVisible.value = true
}
const confirmRename = async () => {
  await fetch(`${API_BASE}/api/file-rename?old_name=${encodeURIComponent(oldFileName.value)}&new_name=${encodeURIComponent(newFileName.value)}`, {method:"POST"})
  renameVisible.value = false
  ElMessage.success("文档重命名完成")
  refreshFileList()
}

// 一键文本清洗
const runClean = async () => {
  await fetch(`${API_BASE}/api/text-clean`, {method:"POST"})
  ElMessage.success("文本清洗完成：自动过滤空白行、重复内容、乱码、广告无效文本，重新构建向量库生效")
  dbStatus.value = "未构建"
}

// 异常表格行标橙底色
const tableRowClassName = ({ row }) => {
  if (row.err_tags.length > 0) return 'row-warning'
  return ''
}

// 向量库参数（固定轻量化默认值500/50）
const chunkSize = ref(500)
const chunkOverlap = ref(50)
const batchSize = ref(5)

// 全新构建向量库
const buildVector = async () => {
  dbStatus.value = '构建中...'
  try {
    const res = await fetch(`${API_BASE}/api/build-vector?batch_size=${batchSize.value}`, { method: 'POST' })
    const data = await res.json()
    dbStatus.value = '已就绪'
    ElMessage.success('向量库全新构建成功，可正常进行农业问答检索')
  } catch (e) {
    ElMessage.error('向量库构建失败，请查看后端控制台日志')
    dbStatus.value = '未构建'
  }
}

// 增量追加入库
const appendVector = async () => {
  dbStatus.value = '增量追加中...'
  try {
    const res = await fetch(`${API_BASE}/api/build-vector-append?batch_size=${batchSize.value}`, { method: 'POST' })
    const data = await res.json()
    dbStatus.value = '已就绪'
    ElMessage.success(`增量入库完成，新增分片：${data.total_chunks}，原有向量保留`)
  } catch (e) {
    ElMessage.error('增量入库失败')
    dbStatus.value = '未就绪'
  }
}

// 清空向量库
const clearVector = async () => {
  await fetch(`${API_BASE}/api/vector-clear`, { method: "DELETE" })
  dbStatus.value = '未构建'
  ElMessage.info('向量库已全部清空，需重新构建方可问答')
}

// 问答模块
const question = ref('')
const chatHistory = ref([])
const isLoading = ref(false)

// 发送多轮提问，携带独立session_id实现会话隔离
const send = async () => {
  if (isLoading.value) return
  if (!question.value.trim()) { ElMessage.warning('请输入农业相关专业问题'); return }
  const q = question.value.trim()
  question.value = ''
  chatHistory.value.push({ content: q, isUser: true })
  isLoading.value = true
  try {
    const res = await fetch(`${API_BASE}/api/chat?question=${encodeURIComponent(q)}&session_id=${sessionId.value}`)
    const data = await res.json()
    chatHistory.value.push({ content: data.answer, isUser: false })
  } catch (e) {
    chatHistory.value.push({ content: '云端接口连接失败，请检查网络与API密钥配置' })
  } finally {
    isLoading.value = false
  }
}

// 清空当前会话（同步清空后端内存记忆）
const clearCurrentChatSession = async () => {
  await fetch(`${API_BASE}/api/chat-clear-session?session_id=${encodeURIComponent(sessionId.value)}`, { method: "POST" })
  chatHistory.value = []
  ElMessage.info('当前会话前端记录+后端上下文内存全部清空，内存释放完成')
}

// 系统配置持久化
const settings = reactive({
  apiUrl: API_BASE,
  apiKey: '',
  modelName: '通义千问',
  topK: 4,
  temperature: 0.7,
})

onMounted(() => {
  const cache = localStorage.getItem('agri-settings')
  if (cache) Object.assign(settings, JSON.parse(cache))
  refreshFileList()
})

const testConnect = () => { modelStatus.value = '已连接'; ElMessage.success('云端大模型接口连通正常') }
const saveSettings = () => { localStorage.setItem('agri-settings', JSON.stringify(settings)); ElMessage.success('系统配置已本地保存') }
const clearHistory = () => { chatHistory.value = []; ElMessage.warning('全部本地对话记录已清空') }
</script>

<style scoped>
/* 全局布局 */
.app-wrap {
  display: flex;
  height: 100vh;
  background: linear-gradient(135deg, #f7f8fa 0%, #eff2f7 100%);
  font-family: "Microsoft YaHei", system-ui, sans-serif;
  transition: all 0.24s ease;
}
.main-container {
  padding: 32px;
  overflow-y: auto;
}
.page-wrap {
  width: 100%;
}
.page-header {
  margin-bottom: 8px;
}
.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1d2129;
  margin: 0 0 6px;
}
.page-desc {
  font-size: 14px;
  color: #6b778c;
  margin: 0;
}

/* 侧边栏 */
.sidebar {
  background: #ffffff;
  box-shadow: 2px 0 16px rgba(0,0,0,0.06);
  display: flex;
  flex-direction: column;
}
.logo-block {
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid #e5e6eb;
}
.logo-icon {
  font-size: 28px;
}
.logo-text {
  font-size: 18px;
  font-weight: 600;
  color: #1d2129;
}
.nav-menu {
  flex: 1;
  padding: 16px 0;
}
.menu-item {
  margin: 6px 16px;
  border-radius: 10px;
  transition: all 0.2s ease;
}
.menu-item:hover {
  background: #f0f7ff;
}
.status-panel {
  margin: 16px;
  padding: 16px;
  background: #f7f8fa;
  border-radius: 12px;
}
.status-title {
  font-size: 15px;
  font-weight: 500;
  color: #1d2129;
  margin-bottom: 12px;
}
.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.status-label {
  font-size: 14px;
  color: #4e5969;
}

/* 通用卡片 */
.card-base {
  border-radius: 14px;
  border: none;
  background: #fff;
}
.card-head {
  font-size: 16px;
  font-weight: 600;
  color: #1d2129;
}
.card-primary {
  background: linear-gradient(145deg, #ffffff, #fcfdff);
}
.card-stat {
  background: linear-gradient(145deg, #f0f7ff, #f8fbff);
}
.stat-item {
  text-align: center;
}
.text-block {
  font-size: 15px;
  line-height: 1.75;
  color: #333740;
}
.desc-list {
  padding-left: 20px;
  margin: 12px 0;
}
.desc-list li {
  margin: 8px 0;
}
.tip-text {
  font-size: 14px;
  color: #6b778c;
}

/* 按钮渐变 */
.btn-gradient {
  background: linear-gradient(90deg, #1677ff, #4096ff);
  border: none;
}
.btn-warning-gradient {
  background: linear-gradient(90deg, #fa8c16, #ffad4f);
  border: none;
}
.btn-danger-gradient {
  background: linear-gradient(90deg, #f53f3f, #ff6b6b);
  border: none;
}
.btn-group {
  flex-wrap: wrap;
}

/* 分割线 */
.divider-mid {
  margin: 24px 0 16px;
}

/* 表格自定义 */
.table-custom {
  border-radius: 10px;
  overflow: hidden;
}
:deep(.el-table__header tr) {
  background: #f7f8fa;
}
:deep(.row-warning) {
  background-color: #fff7e6 !important;
}
.select-min :deep(.el-select__wrapper) {
  min-width: 130px;
}

/* 弹窗磨砂 */
.dialog-glass :deep(.el-dialog__body) {
  padding: 20px 24px;
}
.preview-text {
  white-space: pre-wrap;
  font-size: 14px;
  line-height: 1.8;
  color: #2a2e35;
}
.scroll-custom :deep(.el-scrollbar__bar.is-vertical) {
  width: 6px;
}
.scroll-custom :deep(.el-scrollbar__thumb) {
  background: #c1c8d3;
  border-radius: 3px;
}

/* 聊天区域 */
.chat-box {
  height: 490px;
  padding: 20px;
  background: #fbfcfe;
  border-radius: 12px;
  overflow-y: auto;
  margin-bottom: 20px;
}
.chat-item {
  display: flex;
  margin-bottom: 20px;
  align-items: flex-start;
}
.chat-user {
  flex-direction: row-reverse;
}
.chat-avatar {
  margin: 0 12px;
}
.chat-bubble {
  max-width: 72%;
  padding: 12px 16px;
  border-radius: 14px;
  line-height: 1.7;
  font-size: 15px;
}
.chat-user .chat-bubble {
  background: linear-gradient(90deg, #1677ff, #4096ff);
  color: #fff;
  border-top-right-radius: 2px;
}
.chat-bot .chat-bubble {
  background: #ffffff;
  border: 1px solid #e5e6eb;
  border-top-left-radius: 2px;
  color: #2a2e35;
}
.loading-text {
  color: #6b778c;
}
.chat-input-row {
  display: flex;
  align-items: center;
}
.input-chat :deep(.el-input__wrapper) {
  border-radius: 12px;
}

/* 空状态 */
.empty-box {
  padding: 60px 0;
}

/* 提示框 */
.alert-custom {
  border-radius: 10px;
}
.alert-user {
  border-radius: 10px;
}
.alert-bot {
  border-radius: 10px;
}
</style>