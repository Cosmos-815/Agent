<template>
  <div class="input-area glass">
    <!-- 显示已选择的文档预览 -->
    <div v-if="selectedDocument" class="document-preview-container">
      <div class="document-preview">
        <i :class="getDocumentIcon(selectedDocument.type)" class="document-icon"></i>
        <div class="document-info">
          <div class="document-name">{{ selectedDocument.name }}</div>
          <div class="document-size">{{ formatFileSize(selectedDocument.size) }}</div>
        </div>
        <button 
          class="document-remove-btn" 
          @click="removeDocument"
          title="移除文档"
        >
          <i class="fas fa-times"></i>
        </button>
      </div>
    </div>
    
    <input 
      type="file" 
      id="document-upload" 
      accept=".pdf,.doc,.docx,.ppt,.pptx,.xls,.xlsx,.txt" 
      ref="documentUpload" 
      @change="onFileChange" 
      hidden
    />
    <div class="action-buttons">
      <button 
        class="new-conversation-btn glass" 
        @click="handleNewConversation"
      >
        <i class="fas fa-plus"></i> <span>新的对话</span>
      </button>
      <button 
        id="action-btn" 
        class="upload-btn glass" 
        @click="handleActionButton"
      >
        <i class="fas fa-file-upload"></i> <span id="action-btn-text">上传文档</span>
      </button>
    </div>
    <div class="input-wrapper glass">
      <input 
        type="text" 
        id="user-input" 
        placeholder="输入问题或指令..." 
        v-model="userInput" 
        @keyup.enter="sendMessage"
      />
      <button class="send-btn glass" @click="sendMessage">
        <i class="fas fa-paper-plane"></i>
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'InputArea',
  props: {
    currentModelSupportsDocuments: {
      type: Boolean,
      default: true
    }
  },
  data() {
    return {
      userInput: '',
      selectedDocument: null,
      selectedDocumentUrl: null
    };
  },
  methods: {
    handleNewConversation() {
      this.$emit('new-conversation');
    },
    handleActionButton() {
      this.$refs.documentUpload.click();
    },
    sendMessage() {
      if (this.selectedDocument || this.userInput.trim()) {
        // 发送文档内容和用户输入
        const message = {
          text: this.userInput.trim(),
          document: this.selectedDocument,
          documentUrl: this.selectedDocumentUrl
        };
        this.$emit('send-message', message);
        // 发送后清空文档和输入框
        this.userInput = '';
        this.selectedDocument = null;
        this.selectedDocumentUrl = null;
      }
    },
    onFileChange(event) {
      const file = event.target.files[0];
      if (file) {
        // 保存文档引用
        this.selectedDocument = file;
        // 创建文档预览URL
        this.selectedDocumentUrl = URL.createObjectURL(file);
        // 触发上传事件，但不立即发送给模型
        this.$emit('handle-document-upload', file);
      }
    },
    removeDocument() {
      // 移除已选择的文档
      if (this.selectedDocumentUrl) {
        URL.revokeObjectURL(this.selectedDocumentUrl);
      }
      this.selectedDocument = null;
      this.selectedDocumentUrl = null;
    },
    getDocumentIcon(fileType) {
      // 根据文件类型返回相应的图标
      const type = fileType.toLowerCase();
      if (type.includes('pdf')) {
        return 'fas fa-file-pdf';
      } else if (type.includes('word') || type.includes('doc')) {
        return 'fas fa-file-word';
      } else if (type.includes('excel') || type.includes('xls')) {
        return 'fas fa-file-excel';
      } else if (type.includes('powerpoint') || type.includes('ppt')) {
        return 'fas fa-file-powerpoint';
      } else if (type.includes('text') || type.includes('txt')) {
        return 'fas fa-file-alt';
      } else {
        return 'fas fa-file';
      }
    },
    formatFileSize(bytes) {
      if (bytes === 0) return '0 Bytes';
      const k = 1024;
      const sizes = ['Bytes', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
  }
};
</script>

<style scoped>
.document-preview-container {
  margin-bottom: 10px;
  padding: 8px;
}

.document-preview {
  display: flex;
  align-items: center;
  padding: 8px;
  background: white;
  border-radius: 6px;
  border: 1px solid #dee2e6;
}

.document-icon {
  font-size: 20px;
  color: #4a90e2;
  margin-right: 8px;
}

.document-info {
  flex: 1;
  min-width: 0; /* 允许内容收缩 */
}

.document-name {
  font-weight: bold;
  color: #333;
  font-size: 0.9em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.document-size {
  font-size: 0.7em;
  color: #6c757d;
}

.document-remove-btn {
  background: none;
  border: none;
  color: #6c757d;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  font-size: 14px;
  margin-left: 8px;
}

.document-remove-btn:hover {
  background: #f8f9fa;
  color: #dc3545;
}

.action-buttons {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.new-conversation-btn {
  padding: 12px 20px;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
  background: rgba(255, 255, 255, 0.8);
  color: var(--text-color);
  width: fit-content;
  z-index: 10;
  position: relative;
}

.new-conversation-btn:hover {
  background: rgba(255, 255, 255, 1);
  border-color: var(--primary-color);
  color: var(--primary-color);
}
</style>