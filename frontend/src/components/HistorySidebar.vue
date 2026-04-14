<template>
  <div class="history-sidebar glass">
    <div class="history-header">
      <h2><i class="fas fa-history"></i> 历史对话</h2>
    </div>
    <div id="history-list" class="history-list">
      <div 
        v-for="item in history" 
        :key="item.session_id" 
        class="history-item glass"
      >
        <div 
          class="history-content" 
          :data-id="item.session_id" 
          @click="loadHistorySession(item.session_id)"
        >
          <div class="title">
            <i class="fas fa-comment"></i> {{ item.title || '智能对话' }}
            <i 
              v-if="item.has_files" 
              class="fas fa-file" 
              style="margin-left: 5px; color: #4CAF50;"
            ></i>
          </div>
          <div class="preview">{{ item.preview || '无内容' }}</div>
          <div class="time">{{ formatTime(item.created_at) }}</div>
        </div>
        <button 
          class="delete-btn glass" 
          @click.stop="deleteHistory(item.session_id)"
        >
          <i class="fas fa-trash"></i>
        </button>
      </div>
      <div v-if="history.length === 0" class="empty">
        <i class="fas fa-inbox"></i> 暂无历史对话
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'HistorySidebar',
  props: {
    history: {
      type: Array,
      default: () => []
    },
    formatTime: {
      type: Function,
      required: true
    }
  },
  methods: {
    loadHistorySession(sessionId) {
      this.$emit('load-history-session', sessionId);
    },
    deleteHistory(sessionId) {
      this.$emit('delete-history', sessionId);
    }
  }
};
</script>

<style scoped>
</style>