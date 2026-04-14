<template>
  <div class="admin-token-usage">
    <div class="usage-header">
      <h3><i class="fas fa-chart-bar"></i> Token 使用统计</h3>
    </div>
    <div class="usage-stats">
      <div class="stat-item">
        <div class="stat-label">总使用量</div>
        <div class="stat-value">{{ totalTokensFormatted }}</div>
      </div>
      <div class="stat-item">
        <div class="stat-label">活跃用户数</div>
        <div class="stat-value">{{ activeUsers }}</div>
      </div>
      <div class="stat-item">
        <div class="stat-label">今日使用量</div>
        <div class="stat-value">{{ dailyTokens }}</div>
      </div>
    </div>
    <div class="usage-chart" v-if="dailyUsage.length > 0">
      <h4>近期使用趋势</h4>
      <div class="chart-container">
        <div 
          v-for="(day, index) in dailyUsage" 
          :key="index" 
          class="chart-bar"
          :title="`${day.date}: ${day.total_tokens} tokens`"
        >
          <div class="bar" :style="{ height: calculateBarHeight(day.total_tokens) }"></div>
          <div class="label">{{ formatDate(day.date) }}</div>
        </div>
      </div>
    </div>
    <div class="no-data" v-else>
      暂无详细使用数据
    </div>
  </div>
</template>

<script>
export default {
  name: 'AdminTokenUsage',
  data() {
    return {
      totalTokens: 0,
      activeUsers: 0,
      dailyTokens: 0,
      dailyUsage: []
    };
  },
  computed: {
    totalTokensFormatted() {
      // 格式化大数字，例如 1,234 或 1.2k
      if (this.totalTokens >= 1000000) {
        return (this.totalTokens / 1000000).toFixed(1) + 'M';
      } else if (this.totalTokens >= 1000) {
        return (this.totalTokens / 1000).toFixed(1) + 'k';
      }
      return this.totalTokens.toLocaleString();
    }
  },
  mounted() {
    this.fetchAdminTokenUsage();
  },
  methods: {
    async fetchAdminTokenUsage() {
      try {
        const response = await fetch('/admin/token-usage', {
          method: 'GET',
          credentials: 'include' // 包含cookies用于认证
        });
        
        if (response.ok) {
          const data = await response.json();
          this.totalTokens = data.total_tokens || 0;
          this.activeUsers = data.active_users || 0;
          
          // 计算今日使用量
          const today = new Date().toISOString().split('T')[0];
          const todayUsage = data.recent_usage.filter(item => 
            item.created_at.startsWith(today)
          ).reduce((sum, item) => sum + item.total_tokens, 0);
          this.dailyTokens = todayUsage;
        } else {
          console.error('获取管理员token使用情况失败:', response.statusText);
        }
        
        // 获取其他统计数据
        await this.fetchDailyUsage();
      } catch (error) {
        console.error('获取管理员token使用情况时出错:', error);
      }
    },
    async fetchDailyUsage() {
      try {
        const response = await fetch('/token-usage/user', {
          method: 'GET',
          credentials: 'include' // 包含cookies用于认证
        });
        
        if (response.ok) {
          const data = await response.json();
          
          // 按日期分组统计
          const dailyMap = {};
          data.forEach(item => {
            const date = item.created_at.split('T')[0]; // 提取日期部分
            if (!dailyMap[date]) {
              dailyMap[date] = {
                date: date,
                total_tokens: 0
              };
            }
            dailyMap[date].total_tokens += item.total_tokens;
          });
          
          // 转换为数组并取最近7天的数据
          const dailyArray = Object.values(dailyMap);
          this.dailyUsage = dailyArray
            .sort((a, b) => new Date(a.date) - new Date(b.date))
            .slice(-7); // 只取最近7天
        } else {
          console.error('获取每日token使用情况失败:', response.statusText);
        }
      } catch (error) {
        console.error('获取每日token使用情况时出错:', error);
      }
    },
    calculateBarHeight(tokens) {
      if (this.dailyUsage.length === 0) return '0px';
      
      // 找到最大值来计算比例
      const maxTokens = Math.max(...this.dailyUsage.map(d => d.total_tokens));
      if (maxTokens === 0) return '0px';
      
      // 设置最大高度为60px
      const maxHeight = 60;
      const height = (tokens / maxTokens) * maxHeight;
      return Math.max(height, 5) + 'px'; // 最小高度为5px
    },
    formatDate(dateString) {
      const date = new Date(dateString);
      return `${date.getMonth() + 1}/${date.getDate()}`;
    }
  }
};
</script>

<style scoped>
.admin-token-usage {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 15px;
  margin: 10px;
  color: white;
  backdrop-filter: blur(10px);
  min-width: 300px;
  flex: 1;
  min-width: 250px;
}

.usage-header h3 {
  margin: 0 0 15px 0;
  font-size: 16px;
}

.usage-stats {
  display: flex;
  justify-content: space-around;
  margin-bottom: 15px;
  flex-wrap: wrap;
}

.stat-item {
  text-align: center;
  margin: 5px 10px;
  flex: 1;
  min-width: 80px;
}

.stat-label {
  font-size: 12px;
  color: #ccc;
}

.stat-value {
  font-size: 18px;
  font-weight: bold;
  color: #4CAF50;
}

.usage-chart h4 {
  margin: 15px 0 10px 0;
  font-size: 14px;
}

.chart-container {
  display: flex;
  justify-content: space-around;
  align-items: flex-end;
  height: 80px;
  padding: 10px 5px;
}

.chart-bar {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  margin: 0 2px;
}

.bar {
  width: 100%;
  background: linear-gradient(to top, #4CAF50, #8BC34A);
  border-radius: 3px 3px 0 0;
  transition: height 0.3s ease;
}

.label {
  font-size: 10px;
  margin-top: 5px;
  color: #ccc;
}

.no-data {
  text-align: center;
  color: #ccc;
  font-size: 12px;
  padding: 10px 0;
}
</style>