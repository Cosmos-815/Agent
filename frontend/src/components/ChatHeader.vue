<template>
  <div class="header glass">
    <div class="logo">
      <i class="fas fa-robot"></i>
      <h1>智能助手</h1>
    </div>
    <div class="header-controls">
      <div class="session-info">会话ID: <span id="session-id">{{ sessionIdDisplay }}</span></div>
      <div class="model-selector">
        <select 
          id="model-select" 
          v-model="selectedModelValue" 
          @change="switchModel"
          :disabled="modelLoading"
        >
          <option 
            v-for="model in models" 
            :key="model.id" 
            :value="model.id"
          >
            {{ model.name }} {{ model.supports_images ? '🖼️' : '' }}
          </option>
        </select>
        <div 
          id="model-loading" 
          class="loading-indicator" 
          v-show="modelLoading"
        >
          <div class="spinner"></div>
          <span>模型切换中...</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ChatHeader',
  props: {
    sessionId: {
      type: String,
      default: null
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
    }
  },
  data() {
    return {
      selectedModelValue: this.selectedModel
    };
  },
  computed: {
    sessionIdDisplay() {
      return this.sessionId ? this.sessionId.slice(0, 8) : '';
    }
  },
  watch: {
    selectedModel(newVal) {
      this.selectedModelValue = newVal;
    }
  },
  methods: {
    switchModel() {
      this.$emit('switch-model', this.selectedModelValue);
    }
  }
};
</script>

<style scoped>
</style>