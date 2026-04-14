<template>
  <div id="chat-box" class="chat-box glass">
    <div 
      v-for="(message, index) in messages" 
      :key="index"
      :class="['message', message.role]"
    >
      <div class="avatar">
        <i :class="message.role === 'user' ? 'fas fa-user' : 'fas fa-robot'"></i>
      </div>
      <div class="message-content">
        <!-- 显示文档信息（不显示文档内容预览） -->
        <div 
          v-if="message.isDocument" 
          class="document-message"
        >
          <div class="document-preview">
            <i class="fas fa-file-alt document-icon"></i>
            <div class="document-info">
              <div class="document-name" v-if="message.documentName">{{ message.documentName }}</div>
              <div class="document-type" v-if="message.documentType">{{ message.documentType }}</div>
            </div>
          </div>
          <!-- 显示用户发送的完整消息内容，而不是文档内容预览 -->
          <div class="text-content" v-if="message.content" v-html="renderMarkdown(message.content)"></div>
        </div>
        <div 
          v-else-if="message.isStreaming"
          class="text-content"
        >
          <!-- 在流式输出期间显示内容和思考动画 -->
          <div v-html="renderMarkdown(message.content)"></div>
          <div class="thinking-animation">
            <div class="thinking-dot"></div>
            <div class="thinking-dot"></div>
            <div class="thinking-dot"></div>
          </div>
        </div>
        <div 
          v-else 
          class="text-content"
          :key="message.content"
          v-html="renderMarkdown(message.content)"
        ></div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ChatBox',
  props: {
    messages: {
      type: Array,
      default: () => []
    },
    renderMarkdown: {
      type: Function,
      required: true
    }
  },
  mounted() {
    this.scrollToBottom();
  },
  updated() {
    this.$nextTick(() => {
      this.scrollToBottom();
    });
  },
  methods: {
    scrollToBottom() {
      this.$nextTick(() => {
        const chatBox = document.querySelector('.chat-box');
        if (chatBox) {
          chatBox.scrollTop = chatBox.scrollHeight;
        }
      });
    }
  }
};
</script>

<style scoped>
.document-message {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 10px;
  border: 1px solid #e9ecef;
  margin: 5px 0;
}

.document-preview {
  display: flex;
  align-items: center;
  padding: 8px;
  background: white;
  border-radius: 6px;
  border: 1px solid #dee2e6;
  margin-bottom: 8px;
}

.document-icon {
  font-size: 24px;
  color: #4a90e2;
  margin-right: 10px;
}

.document-info {
  flex: 1;
}

.document-name {
  font-weight: bold;
  color: #333;
  margin-bottom: 4px;
}

.document-type {
  font-size: 0.8em;
  color: #6c757d;
}

.text-content {
  line-height: 1.6;
  padding: 8px;
}
</style>