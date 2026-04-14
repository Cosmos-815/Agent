# AI 助手项目 - 技术文档

## 项目概述

这是一个全栈 AI 助手应用，结合了 Flask 后端和 Vue.js 前端。用户可以通过 Web 界面与多种 AI 模型进行对话，上传文档进行分析，并管理对话历史。系统支持用户认证、token 使用统计和多模型切换。

## 技术栈

### 后端
- **框架**: Flask 3.1.0
- **数据库**: MySQL (通过 PyMySQL)
- **ORM**: Flask-SQLAlchemy 3.1.0
- **数据库迁移**: Flask-Migrate 4.0.0
- **会话管理**: Flask-Session 0.8.0
- **AI 模型集成**: 
  - OpenAI GPT-4o (支持多模态)
  - Anthropic Claude 3.5 Sonnet
  - Google Gemini Pro
  - DeepSeek Chat
- **文档处理**:
  - PyMuPDF (PDF 解析)
  - python-docx (Word 文档)
  - python-pptx (PowerPoint)
  - pandas (Excel 处理)
- **图像处理**: Pillow
- **环境管理**: python-dotenv

### 前端
- **框架**: Vue 3
- **构建工具**: Vite
- **路由**: Vue Router 4
- **Markdown 渲染**: marked
- **代码高亮**: prismjs
- **样式**: CSS

### 开发工具
- **Python 版本**: 3.13.4
- **包管理**: pip
- **前端包管理**: npm
- **打包工具**: PyInstaller (用于生成可执行文件)

## 项目结构

```
Assistant/
├── app.py                    # Flask 应用入口
├── app.spec                 # PyInstaller 配置文件
├── requirements.txt         # Python 依赖
├── .env                    # 环境变量配置
├── config/                 # 配置文件
│   ├── config.py          # 应用配置（模型配置等）
│   └── db_config.py       # 数据库配置
├── models/                 # 数据模型
│   ├── user_model.py      # 用户模型
│   ├── conversation_model.py # 对话相关模型
│   └── model_manager.py   # AI 模型管理器
├── services/               # 业务逻辑服务
│   ├── auth_service.py    # 认证服务
│   ├── conversation_service.py # 对话历史服务
│   └── token_service.py   # Token 使用统计服务
├── routes/                 # API 路由
│   └── routes.py          # 所有路由定义
├── utils/                  # 工具类
│   └── upload_manager.py  # 文件上传和管理
├── frontend/              # Vue.js 前端
│   ├── src/
│   │   ├── App.vue        # 主应用组件
│   │   ├── main.js        # 应用入口
│   │   ├── assets/        # 静态资源
│   │   └── components/    # Vue 组件
│   │       ├── ChatBox.vue
│   │       ├── ChatContainer.vue
│   │       ├── ChatHeader.vue
│   │       ├── HistorySidebar.vue
│   │       └── InputArea.vue
│   ├── package.json       # 前端依赖
│   ├── vite.config.js     # Vite 配置
│   └── README.md          # 前端文档
├── conversation_history/   # 对话历史存储（JSON 文件）
├── uploads/               # 上传文件存储
├── flask_session/         # Flask 会话文件存储
├── instance/              # 数据库文件（SQLite）或实例目录
└── build/                 # PyInstaller 构建输出
```

## 数据库设计

### 主要数据表

1. **users** - 用户表
   - `user_id`: 主键，自增
   - `username`: 用户名，唯一
   - `email`: 邮箱，唯一
   - `phone`: 手机号，唯一
   - `password_hash`: 密码哈希
   - `role`: 角色 (user/admin)
   - `status`: 状态 (1=正常/0=禁用)

2. **conversations** - 对话表
   - `session_id`: UUID，主键
   - `user_id`: 外键，关联 users
   - `title`: 对话标题
   - `model_name`: 使用的模型名称
   - `history_path`: 历史记录文件路径
   - `has_files`: 是否包含文件

3. **conversation_files** - 对话文件表
   - `file_id`: 主键，自增
   - `session_id`: 外键，关联 conversations
   - `user_id`: 外键，关联 users
   - `file_type`: 文件类型 (upload/image/model_output)
   - `original_name`: 原始文件名
   - `stored_name`: 存储文件名（UUID）
   - `file_path`: 文件路径
   - `mime_type`: MIME 类型
   - `file_size`: 文件大小

4. **token_usage** - Token 使用记录表
   - `token_id`: 主键，自增
   - `user_id`: 外键，关联 users
   - `session_id`: 外键，关联 conversations
   - `model_name`: 模型名称
   - `prompt_tokens`: 提示 tokens
   - `completion_tokens`: 完成 tokens
   - `total_tokens`: 总 tokens（计算列）

5. **user_token_summary** - 用户 Token 汇总表
   - `user_id`: 主键，关联 users
   - `total_tokens`: 总 token 使用量
   - `updated_at`: 更新时间

## API 接口

### 认证相关
- `POST /register` - 用户注册
- `POST /login` - 用户登录
- `POST /logout` - 用户登出
- `GET /user` - 获取当前用户信息

### 模型管理
- `GET /models` - 获取可用模型列表
- `POST /switch-model` - 切换当前模型

### 对话功能
- `POST /chat` - 发送消息并接收流式响应
- `GET /history` - 获取历史对话列表
- `GET /history/<session_id>` - 获取单个对话详情
- `DELETE /history/<session_id>` - 删除对话记录

### 文件上传
- `POST /upload` - 上传文档或图片
- `GET /uploads/<filename>` - 获取上传的文件

### Token 统计
- `GET /token-usage/summary` - 获取当前用户的 token 汇总
- `GET /token-usage/session/<session_id>` - 获取指定会话的 token 使用情况
- `GET /token-usage/user` - 获取当前用户的 token 使用明细
- `GET /admin/token-usage` - 管理员获取所有用户 token 统计

## 开发与部署

### 环境设置

1. **Python 环境**
   ```bash
   # 创建虚拟环境
   python -m venv .venv

   # 激活虚拟环境 (Windows)
   .venv\Scripts\activate

   # 安装依赖
   pip install -r requirements.txt
   ```

2. **数据库设置**
   ```bash
   # 确保 MySQL 服务运行，创建数据库
   # 修改 .env 中的 DATABASE_URL

   # 初始化数据库迁移
   flask db init

   # 创建迁移脚本
   flask db migrate -m "Initial migration"

   # 应用迁移
   flask db upgrade
   ```

3. **前端依赖**
   ```bash
   cd frontend
   npm install
   ```

### 运行应用

1. **启动后端服务器** (端口 5001)
   ```bash
   python app.py
   # 或使用 flask run
   flask run --port 5001 --host 0.0.0.0
   ```

2. **启动前端开发服务器** (端口 5173)
   ```bash
   cd frontend
   npm run dev
   ```

3. **访问应用**
   - 开发模式: http://localhost:5173
   - 后端 API: http://localhost:5001

### 生产构建

1. **构建前端**
   ```bash
   cd frontend
   npm run build
   ```

2. **打包为可执行文件** (使用 PyInstaller)
   ```bash
   # 确保 frontend/dist 目录存在
   pyinstaller app.spec
   ```

   构建结果在 `dist/VHM` 目录中。

### 环境变量配置

`.env` 文件示例:
```env
# 数据库配置
DATABASE_URL=mysql+pymysql://root:123456@localhost/assistant

# Flask配置
SECRET_KEY=your-secret-key-change-in-production
FLASK_ENV=development
```

### 模型 API 密钥配置

在 `config/config.py` 的 `MODEL_CONFIGS` 中配置各模型的 API 密钥：
- OpenAI GPT-4o: `api_key` 字段
- Anthropic Claude: `api_key` 字段
- Google Gemini: `api_key` 字段
- DeepSeek: `api_key` 字段

## 关键组件说明

### ModelManager (`models/model_manager.py`)
- 管理多个 AI 模型客户端
- 处理模型切换逻辑
- 提供统一的 API 调用接口

### UploadManager (`utils/upload_manager.py`)
- 处理文件上传和验证
- 提取文档文本内容（PDF, DOCX, TXT, PPTX, Excel）
- 压缩图片文件
- 支持多种文件格式

### ConversationHistoryManager (`services/conversation_service.py`)
- 管理对话历史的保存和加载
- 智能生成对话标题
- 处理文件与对话的关联
- 提供历史记录查询功能

### AuthService (`services/auth_service.py`)
- 用户注册和登录验证
- 密码哈希和安全验证
- 邮箱和手机号格式验证

### TokenService (`services/token_service.py`)
- 记录和统计 token 使用情况
- 提供用户 token 使用报告
- 支持按会话和时间范围查询

## 开发约定

### 代码风格
- 使用 Python 3.13+ 语法
- 遵循 Flask 应用结构
- 数据库操作使用 SQLAlchemy ORM
- 错误处理使用 try-except 块
- 日志输出使用 print（可考虑升级到 logging）

### 前端约定
- Vue 3 组合式 API
- 组件化开发
- 响应式设计
- 使用 Vue Router 进行路由管理

### 安全考虑
- 密码使用 Werkzeug 哈希
- 文件上传验证扩展名
- 会话使用签名 cookie
- API 密钥存储在配置中

## 常见问题

### 1. 数据库连接失败
- 检查 MySQL 服务是否运行
- 验证 `.env` 中的 `DATABASE_URL`
- 确保数据库 `assistant` 存在

### 2. 模型 API 调用失败
- 检查 `config/config.py` 中的 API 密钥
- 验证网络连接和 API 配额
- 查看控制台错误信息

### 3. 文件上传问题
- 检查 `uploads` 目录权限
- 验证文件扩展名是否允许
- 查看文件大小限制（当前 100MB）

### 4. 前端代理配置
- 前端开发服务器配置了代理到 `localhost:5001`
- 生产部署需要正确配置 Nginx/Apache 反向代理

## 扩展与维护

### 添加新 AI 模型
1. 在 `config/config.py` 的 `MODEL_CONFIGS` 中添加模型配置
2. 在 `models/model_manager.py` 中更新客户端逻辑
3. 在 `routes/routes.py` 中添加相应的消息格式转换函数

### 添加新文件类型支持
1. 在 `config/config.py` 的 `ALLOWED_EXTENSIONS` 中添加扩展名
2. 在 `utils/upload_manager.py` 中添加文本提取方法

### 数据库迁移
1. 修改模型类
2. 运行 `flask db migrate -m "描述"`
3. 运行 `flask db upgrade`

---

*本文档最后更新: 2026-01-27*