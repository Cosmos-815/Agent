<template>
  <div id="app">
    <HistorySidebar 
      :history="history" 
      :format-time="formatTime"
      @load-history-session="loadHistorySession"
      @delete-history="deleteHistory"
    />
    <ChatContainer 
      :session-id="sessionId"
      :messages="messages"
      :models="models"
      :selected-model="selectedModel"
      :model-loading="modelLoading"
      :current-model-supports-images="currentModelSupportsImages"
      :uploaded-document="uploadedDocument"
      @switch-model="switchModel"
      @send-message="sendMessage"
      @handle-document-upload="handleDocumentUpload"
      @new-conversation="newConversation"
    />

    <div class="user-info">
      <span>欢迎, {{ currentUser.username }}!</span>
      <button @click="logout" class="logout-btn">登出</button>
    </div>
  </div>
</template>

<script>
import HistorySidebar from './HistorySidebar.vue';
import ChatContainer from './ChatContainer.vue';

export default {
  name: 'MainInterface',
  components: {
    HistorySidebar,
    ChatContainer
  },
  props: {
    history: {
      type: Array,
      required: true
    },
    sessionId: {
      type: String,
      required: true
    },
    messages: {
      type: Array,
      required: true
    },
    models: {
      type: Array,
      required: true
    },
    selectedModel: {
      type: String,
      required: true
    },
    modelLoading: {
      type: Boolean,
      default: false
    },
    currentModelSupportsImages: {
      type: Boolean,
      default: false
    },
    currentUser: {
      type: Object,
      required: true
    },
    uploadedDocument: {
      type: Object,
      default: null
    }
  },
  methods: {
    formatTime(dateString) {
      const date = new Date(dateString);
      const now = new Date();
      const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));

      if (diffDays === 0) {
        return `今天 ${date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}`;
      } else if (diffDays === 1) {
        return `昨天 ${date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}`;
      } else {
        return `${date.getMonth()+1}/${date.getDate()} ${date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}`;
      }
    },
    loadHistorySession(sessionId) {
      this.$emit('load-history-session', sessionId);
    },
    deleteHistory(sessionId) {
      this.$emit('delete-history', sessionId);
    },
    switchModel(newModel) {
      this.$emit('switch-model', newModel);
    },
    sendMessage(message) {
      this.$emit('send-message', message);
    },
    handleDocumentUpload(file) {
      this.$emit('handle-document-upload', file);
    },
    newConversation() {
      this.$emit('new-conversation');
    },
    
    logout() {
      this.$emit('logout');
    }
  }
}
</script>