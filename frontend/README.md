# AI 助手前端

这是一个使用 Vue 3 构建的 AI 助手前端项目。项目采用组件化架构，包含以下功能：

## 项目结构

```
src/
├── App.vue           # 主应用组件
├── main.js          # 应用入口文件
├── assets/          # 静态资源
│   └── style.css    # 全局样式
└── components/      # Vue 组件
    ├── ChatBox.vue      # 聊天消息显示组件
    ├── ChatContainer.vue # 聊天容器组件
    ├── ChatHeader.vue    # 聊天头部组件（包含模型选择等）
    ├── HistorySidebar.vue # 历史记录侧边栏组件
    └── InputArea.vue     # 输入区域组件（包含文本输入和图片上传）
```

## 功能特性

- 聊天界面
- 历史对话记录
- 多模型切换
- 图片上传支持
- Markdown 渲染
- 代码高亮
- 响应式设计

## 开发

```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build
```

## 代理配置

开发服务器配置了代理，将 API 请求转发到后端服务器（localhost:5001）。