<template>
  <div class="admin-page">
    <h1>管理员控制台</h1>
    <div class="admin-content">
      <AdminTokenUsage />
    </div>
  </div>
</template>

<script>
import AdminTokenUsage from './AdminTokenUsage.vue';

export default {
  name: 'AdminPage',
  components: {
    AdminTokenUsage
  }
}
</script>

<style scoped>
.admin-page {
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  align-items: center;
  min-height: 100vh;
  background-color: #f5f5f5;
  padding: 20px;
}

h1 {
  font-size: 2rem;
  color: #333;
  text-align: center;
  margin-bottom: 20px;
}

.admin-content {
  width: 100%;
  max-width: 1200px;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  gap: 20px;
  flex-wrap: wrap;
}
</style>