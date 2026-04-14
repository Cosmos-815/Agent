<template>
  <div id="admin-app">
    <AdminPage />
    <div class="user-info">
      <span>欢迎, {{ currentUser.username }}!</span>
      <button @click="logout" class="logout-btn">返回登录</button>
    </div>
  </div>
</template>

<script>
import AdminPage from './AdminPage.vue';

export default {
  name: 'AdminInterface',
  components: {
    AdminPage
  },
  props: {
    currentUser: {
      type: Object,
      required: true
    }
  },
  methods: {
    logout() {
      this.$emit('logout');
    }
  }
}
</script>