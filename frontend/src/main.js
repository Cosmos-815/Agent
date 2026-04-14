import { createApp } from 'vue'
import App from './App.vue'
import 'prismjs/themes/prism.css'

// 导入marked库
import { marked } from 'marked'

// 将marked设置为全局可用
window.marked = marked

// 导入PrismJS
import Prism from 'prismjs'
window.Prism = Prism

// 导入font awesome CSS（通过CDN链接在index.html中引入）
// 或者可以通过npm安装并导入

createApp(App).mount('#app')