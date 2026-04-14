<script>
import ChatHeader from './ChatHeader.vue';
import ChatBox from './ChatBox.vue';
import InputArea from './InputArea.vue';

export default {
  name: 'ChatContainer',
  components: {
    ChatHeader,
    ChatBox,
    InputArea
  },
  props: {
    sessionId: {
      type: String,
      default: null
    },
    messages: {
      type: Array,
      default: () => []
    },
    models: {
      type: Array,
      default: () => []
    },
    selectedModel: {
      type: String,
      default: ''
    },
    modelLoading: {
      type: Boolean,
      default: false
    },
    currentModelSupportsImages: {
      type: Boolean,
      default: false
    },

  },
  methods: {
    switchModel(newModel) {
      this.$emit('switch-model', newModel);
    },
    newConversation() {
      this.$emit('new-conversation');
    },
    sendMessage(message) {
      this.$emit('send-message', message);
    },
    handleDocumentUpload(file) {
      this.$emit('handle-document-upload', file);
    },

    renderMarkdown(text) {
      if (window.marked) {
        return window.marked.parse(text);
      }
      return text;
    }
  }
};
</script>

<template>
  <div class="chat-container">
    <ChatHeader
      :session-id="sessionId"
      :models="models"
      :selected-model="selectedModel"
      :model-loading="modelLoading"
      @switch-model="switchModel"
    />
    <ChatBox
      :messages="messages"
      :render-markdown="renderMarkdown"
    />
    <InputArea
      :current-model-supports-documents="true"
      @send-message="sendMessage"
      @handle-document-upload="handleDocumentUpload"
      @new-conversation="newConversation"
    />
  </div>
</template>

<style scoped>
/* 样式将通过全局CSS文件应用 */
</style>