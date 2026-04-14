<template>
  <div class="auth-container">
    <div class="auth-form">
      <h2>{{ isLogin ? '登录' : '注册' }}</h2>
      
      <div class="form-group">
        <input 
          v-model="localAuthForm.identifier" 
          :placeholder="isLogin ? '用户名/邮箱/手机号' : '用户名'"
          type="text"
        >
      </div>
      
      <div v-if="!isLogin" class="form-group">
        <input 
          v-model="localAuthForm.email" 
          placeholder="邮箱 (必填)"
          type="email"
        >
      </div>
      
      <div v-if="!isLogin" class="form-group">
        <input 
          v-model="localAuthForm.phone" 
          placeholder="手机号 (必填)"
          type="tel"
        >
      </div>
      
      <div class="form-group">
        <input 
          v-model="localAuthForm.password" 
          placeholder="密码"
          type="password"
        >
      </div>
      
      <div v-if="!isLogin" class="form-group">
        <input 
          v-model="localAuthForm.confirmPassword" 
          placeholder="确认密码"
          type="password"
        >
      </div>
      <div v-if="!isLogin" class="form-gorup">
        <div v-if="!isLogin" class="form-group">
            <div class="radio-group">
              <label>
                <input 
                  type="radio" 
                  v-model="localAuthForm.role" 
                  value="user"
                  checked
                > 用户
              </label>
              <label>
                <input 
                  type="radio" 
                  v-model="localAuthForm.role" 
                  value="admin"
                > 管理员
              </label>
            </div>
          </div>
      </div>
      <button @click="submitAuthForm" :disabled="authLoading" class="auth-button">
        {{ authLoading ? '提交中...' : (isLogin ? '登录' : '注册') }}
      </button>
      
      <div class="auth-switch">
        <span @click="toggleAuthMode">
          {{ isLogin ? '还没有账户？点击注册' : '已有账户？点击登录' }}
        </span>
      </div>
      
      <div v-if="authMessage" class="auth-message" :class="authMessageType">
        {{ authMessage }}
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AuthComponent',
  props: {
    isLogin: {
      type: Boolean,
      default: true
    },
    authForm: {
      type: Object,
      required: true
    },
    authLoading: {
      type: Boolean,
      default: false
    },
    authMessage: {
      type: String,
      default: ''
    },
    authMessageType: {
      type: String,
      default: 'info'
    }
  },
  data() {
    return {
      localAuthForm: { ...this.authForm }
    };
  },
  watch: {
    authForm: {
      handler(newVal) {
        this.localAuthForm = { ...newVal };
      },
      deep: true
    }
  },
  methods: {
    async submitAuthForm() {
      // 验证表单
      if (!this.validateAuthForm()) {
        return;
      }
      
      // 通知父组件处理表单提交
      this.$emit('submit-auth-form', {
        isLogin: this.isLogin,
        authForm: this.localAuthForm
      });
    },
    toggleAuthMode() {
      // 重置密码字段
      this.localAuthForm.password = '';
      this.localAuthForm.confirmPassword = '';
      this.$emit('toggle-auth-mode');
    },
    validateAuthForm() {
      if (!this.isLogin) {
        // 注册验证
        if (!this.localAuthForm.identifier || this.localAuthForm.identifier.length < 3) {
          this.$emit('update-auth-message', {
            message: '用户名长度至少3位',
            type: 'error'
          });
          return false;
        }
        
        if (this.localAuthForm.email && !this.isValidEmail(this.localAuthForm.email)) {
          this.$emit('update-auth-message', {
            message: '邮箱格式不正确',
            type: 'error'
          });
          return false;
        }
        
        if (this.localAuthForm.phone && !this.isValidPhone(this.localAuthForm.phone)) {
          this.$emit('update-auth-message', {
            message: '手机号格式不正确',
            type: 'error'
          });
          return false;
        }
        
        if (!this.localAuthForm.password || this.localAuthForm.password.length < 8) {
          this.$emit('update-auth-message', {
            message: '密码长度至少8位',
            type: 'error'
          });
          return false;
        }
        
        if (this.localAuthForm.password !== this.localAuthForm.confirmPassword) {
          this.$emit('update-auth-message', {
            message: '两次输入的密码不一致',
            type: 'error'
          });
          return false;
        }
      } else {
        // 登录验证
        if (!this.localAuthForm.identifier) {
          this.$emit('update-auth-message', {
            message: '请输入用户名/邮箱/手机号',
            type: 'error'
          });
          return false;
        }
        
        if (!this.localAuthForm.password) {
          this.$emit('update-auth-message', {
            message: '请输入密码',
            type: 'error'
          });
          return false;
        }
      }
      
      return true;
    },
    isValidEmail(email) {
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      return emailRegex.test(email);
    },
    isValidPhone(phone) {
      const phoneRegex = /^1[3-9]\d{9}$/;
      return phoneRegex.test(phone);
    }
  }
}
</script>