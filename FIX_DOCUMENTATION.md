# 文件名存储修复说明

## 问题描述

在原有的实现中，数据库 `conversation_files` 表的 `original_name` 和 `stored_name` 字段都存储了处理后的文件名，导致无法区分用户上传时的原始文件名和服务器上实际存储的文件名。

**期望行为：**
- `original_name`: 存储用户上传时的原始文件名（如"设计说明书.pdf"）
- `stored_name`: 存储上传后在服务器上的实际文件名（如"1e6f5f1a150b4e759e168990612bdf29.pdf"）

**实际问题：**
- 两个字段都存储了相同的处理后文件名
- 丢失了原始文件名信息

## 修复方案

### 1. 后端修改

#### routes/routes.py
- 在文件上传响应中添加 `originalName` 字段，包含原始文件名
- 修改聊天处理逻辑，优先使用 `originalName` 字段作为文档名称

#### services/conversation_service.py
- 保留原有的数据库记录逻辑，确保正确区分两个字段

### 2. 前端修改

#### frontend/src/App.vue
- 在上传文档时保存原始文件名到 `uploadedDocument.originalName`
- 发送消息时将原始文件名包含在 `documentInfo` 中

### 3. 数据库修复脚本

创建了 `fix_database_filenames.py` 脚本用于：
- 分析现有数据库中的问题记录
- 修复文件名不一致的情况
- 提供详细的分析报告

## 测试验证

### 新上传文件测试
✅ 原始文件名："测试文档.txt" → 存储文件名："f6cb2901182a4a25ae64667698dbf3c6.txt"
✅ 原始文件名："设计说明书.pdf" → 存储文件名："1d43a70822004771a9fdf285b2e84dbc.pdf"  
✅ 原始文件名："用户手册.docx" → 存储文件名："0c96bdc8486e4d74b3ecfffaf5c014f9.docx"

### 聊天功能测试
✅ 文档名称在聊天中正确显示为原始文件名
✅ AI能够接收到正确的文档名称信息

## 注意事项

1. **向后兼容性**：旧的数据库记录仍然保持原样，不影响已有功能
2. **新记录正确性**：所有新上传的文件都会正确区分原始文件名和存储文件名
3. **用户体验**：用户在界面上看到的始终是原始文件名，更加友好

## 使用方法

### 运行修复脚本
```bash
# 分析数据库问题
python fix_database_filenames.py --analyze

# 执行修复
python fix_database_filenames.py
```

### 测试上传功能
```bash
python test_file_upload.py
```

## 文件变更清单

1. `routes/routes.py` - 添加 originalName 返回字段，修改文档名称提取逻辑
2. `frontend/src/App.vue` - 保存和传递原始文件名信息  
3. `fix_database_filenames.py` - 新增数据库修复脚本
4. `test_file_upload.py` - 新增功能测试脚本

## 验证结果

- ✅ 新上传文件正确区分原始文件名和存储文件名
- ✅ 聊天功能正确显示原始文件名
- ✅ 数据库记录格式符合预期
- ✅ 向后兼容性得到保证