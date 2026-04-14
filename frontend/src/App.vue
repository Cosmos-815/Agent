<template>
  <!-- 登录/注册界面 -->
  <AuthComponent
    v-if="!isLoggedIn && !showAdminPage"
    :is-login="isLogin"
    :auth-form="authForm"
    :auth-loading="authLoading"
    :auth-message="authMessage"
    :auth-message-type="authMessageType"
    @submit-auth-form="handleAuthSubmit"
    @toggle-auth-mode="toggleAuthMode"
    @update-auth-message="updateAuthMessage"
  />
  
  <!-- 管理员页面 -->
  <AdminInterface
    v-else-if="showAdminPage"
    :current-user="currentUser"
    @logout="logout"
  />
  
  <!-- 主界面 -->
  <MainInterface
    v-else
    :history="history"
    :session-id="sessionId"
    :messages="messages"
    :models="models"
    :selected-model="selectedModel"
    :model-loading="modelLoading"
    :current-model-supports-images="currentModelSupportsImages"
    :current-user="currentUser"

    @load-history-session="loadHistorySession"
    @delete-history="deleteHistory"
    @switch-model="switchModel"
    @send-message="sendMessage"
    @handle-document-upload="handleDocumentUpload"
    @new-conversation="newConversation"
    @logout="logout"
  />
</template>

<script>
import AuthComponent from './components/AuthComponent.vue';
import MainInterface from './components/MainInterface.vue';
import AdminInterface from './components/AdminInterface.vue';

export default {
  name: 'App',
  components: {
    AuthComponent,
    MainInterface,
    AdminInterface
  },
  data() {
    return {
      isLoggedIn: false,
      showAdminPage: false, // 是否显示管理员页面
      currentUser: null,
      isLogin: true, // true表示登录，false表示注册
      authForm: {
        identifier: '', // 用户名/邮箱/手机号
        email: '',
        phone: '',
        password: '',
        confirmPassword: '',
        role: 'user'
      },
      authLoading: false,
      authMessage: '',
      authMessageType: 'info', // 'info', 'success', 'error'
      
      sessionId: null,
      messages: [],
      history: [],
      models: [],
      selectedModel: '',
      modelLoading: false,
      currentModelSupportsImages: false,
      userInput: '',
      isThinking: false, // 添加思考状态
      uploadedDocument: null // 存储上传的文档
    };
  },
  
  async mounted() {
    // 检查用户是否已登录
    await this.checkAuthStatus();
    
    if (this.isLoggedIn) {
      this.initApp();
    }
  },
  
  methods: {

    
    async checkAuthStatus() {
      try {
        const response = await fetch('/user');
        const data = await response.json();
        
        if (data.success && data.user) {
          this.currentUser = data.user;
          
          // 根据用户角色决定显示哪个界面
          if (data.user.role === 'admin') {
            this.isLoggedIn = false; // 设置为未登录状态以显示管理员页面
            this.showAdminPage = true;
          } else {
            this.isLoggedIn = true; // 普通用户正常登录
            this.showAdminPage = false;
          }
        } else {
          this.isLoggedIn = false;
          this.showAdminPage = false;
        }
      } catch (error) {
        console.error('检查登录状态失败:', error);
        this.isLoggedIn = false;
        this.showAdminPage = false;
      }
    },
    
    async initApp() {
      this.initMarkdown();
      await this.loadHistory();
      await this.loadModels();
      this.initParticles();
    },
    
    toggleAuthMode() {
      this.isLogin = !this.isLogin;
      this.authMessage = '';
      // 切换时清空密码字段
      this.authForm.password = '';
      this.authForm.confirmPassword = '';
    },
    
    async handleAuthSubmit({ isLogin, authForm }) {
      this.authLoading = true;
      this.authMessage = '';
      
      try {
        let url, data;
        
        if (isLogin) {
          // 登录
          url = '/login';
          data = {
            identifier: authForm.identifier,
            password: authForm.password
          };
        } else {
          // 注册
          url = '/register';
          data = {
            username: authForm.identifier,
            email: authForm.email,
            phone: authForm.phone,
            password: authForm.password,
            role: authForm.role
          };
        }
        
        const response = await fetch(url, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
          this.authMessage = result.message;
          this.authMessageType = 'success';
          
          if (isLogin) {
            // 登录成功，获取用户信息
            this.currentUser = result.user;
            
            // 检查用户角色，如果是管理员则显示管理员页面，否则显示主界面
            if (this.currentUser.role === 'admin') {
              this.isLoggedIn = false; // 设置为未登录状态以显示管理员页面
              this.showAdminPage = true;
              // 不初始化应用，因为管理员页面不需要聊天功能
            } else {
              this.isLoggedIn = true; // 普通用户正常登录
              this.showAdminPage = false; // 确保不显示管理员页面
              // 初始化应用
              this.initApp();
            }
            
            // 确保界面更新
            this.$nextTick(() => {
              // 确保界面正确显示
              console.log('登录后界面状态:', this.isLoggedIn, this.showAdminPage, this.currentUser.role);
            });
          } else {
            // 注册成功，自动切换到登录模式
            setTimeout(() => {
              this.isLogin = true;
              this.authForm.password = '';
              this.authMessage = '注册成功，请登录';
            }, 1500);
          }
        } else {
          this.authMessage = result.message;
          this.authMessageType = 'error';
        }
      } catch (error) {
        this.authMessage = `请求失败: ${error.message}`;
        this.authMessageType = 'error';
      } finally {
        this.authLoading = false;
      }
    },
    
    updateAuthMessage({ message, type }) {
      this.authMessage = message;
      this.authMessageType = type;
    },
    
    async logout() {
      try {
        await fetch('/logout', {
          method: 'POST'
        });
        
        this.isLoggedIn = false;
        this.showAdminPage = false;
        this.currentUser = null;
        this.sessionId = null;
        this.messages = [];
        this.history = [];
        this.uploadedDocument = null;
      } catch (error) {
        console.error('登出失败:', error);
      }
    },
    
    // 以下方法是聊天相关功能，需要保留
    initMarkdown() {
      import('marked').then((marked) => {
        marked.setOptions({
          highlight: function(code, lang) {
            const prism = window.Prism;
            if (prism && prism.languages[lang]) {
              return prism.highlight(code, prism.languages[lang], lang);
            }
            return code;
          },
          breaks: true,
          gfm: true,
          tables: true,
          sanitize: false
        });
      });
    },
    
    async loadModels() {
      try {
        const response = await fetch('/models');
        const data = await response.json();
        
        this.models = data.models;
        this.selectedModel = data.current_model;
        this.updateUIForModel(data.current_model);
      } catch (error) {
        console.error('加载模型失败:', error);
      }
    },
    
    updateUIForModel(modelId) {
      const model = this.models.find(m => m.id === modelId);
      this.currentModelSupportsImages = model ? model.supports_images : false;
    },
    
    async switchModel(newModel) {
      this.modelLoading = true;
      
      try {
        const response = await fetch('/switch-model', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ model: newModel })
        });

        const result = await response.json();
        if (result.success) {
          this.updateUIForModel(newModel);
          this.addSystemMessage(`已切换到模型: ${this.models.find(m => m.id === newModel)?.name}`);
        } else {
          this.addSystemMessage(`切换失败: ${result.error}`);
        }
      } catch (error) {
        this.addSystemMessage(`请求失败: ${error.message}`);
      } finally {
        this.modelLoading = false;
      }
    },
    
    addSystemMessage(content) {
      this.messages.push({
        role: 'system',
        content: content
      });
    },
    
    addMessage(role, content, isDocument = false, documentName = '', documentType = '', documentContent = '') {
      const message = {
        role: role,
        content: content
      };
      
      if (isDocument) {
        message.isDocument = true;
        message.documentName = documentName;
        message.documentType = documentType;
        message.documentContent = documentContent;
      }
      
      this.messages.push(message);
    },
    
    newConversation() {
      // 创建新的会话ID
      this.sessionId = this.generateUUID();
      // 清空当前对话消息
      this.messages = [];
      // 清空已上传的文档
      this.uploadedDocument = null;
      // 添加系统消息提示
      this.addSystemMessage('已创建新的对话');
    },
    
    async handleDocumentUpload(file) {
      try {
        const formData = new FormData();
        formData.append('document', file);

        const response = await fetch('/upload', {
          method: 'POST',
          body: formData
        });

        const result = await response.json();
        if (result.success) {
          // 确保有会话ID
          if (!this.sessionId) {
            this.sessionId = this.generateUUID();
          }
          
          if (result.documentUrl) {
            // 保存文档信息，但不添加到消息列表，只在本地状态中保存
            this.uploadedDocument = {
              name: result.documentName,
              type: result.documentType,
              filename: result.filename,  // 存储实际文件名，用于发送时使用
              originalName: result.originalName,  // 原始文件名
              url: result.documentUrl
            };
            console.log('文档已上传并保存到本地状态:', this.uploadedDocument);
            
            // 仅在本地状态保存文档信息，不在ChatBox中显示
            // 只有在用户发送消息时才会在ChatBox中显示
          } else if (result.imageUrl) {
            // 保持原有的图片上传功能
            // 对于图片，我们仍然添加到消息列表，因为这是原有功能
            this.addMessage('user', result.imageUrl, true);
          }
        } else {
          this.addSystemMessage(`上传失败: ${result.error}`);
        }
      } catch (error) {
        console.error('上传失败:', error);
        this.addSystemMessage(`上传失败: ${error.message}`);
      }
    },
    
    async sendMessage(message) {
      // 检查是否是对象（包含文档和文本）
      let userMessage = '';
      let documentInfo = null;
      
      if (typeof message === 'object') {
        // 包含文档和文本输入
        userMessage = message.text || '';
        if (message.document && this.uploadedDocument) {
          documentInfo = {
            name: this.uploadedDocument.name,
            type: this.uploadedDocument.type,
            filename: this.uploadedDocument.filename,  // 存储的文件名
            originalName: this.uploadedDocument.originalName  // 原始文件名
          };
        }
      } else {
        // 纯文本消息
        userMessage = message;
      }
      
      if (!userMessage.trim() && !documentInfo) return;

      // 清除系统消息
      this.messages = this.messages.filter(msg => msg.role !== 'system');

      if (!this.sessionId) {
        this.sessionId = this.generateUUID();
      }

      // 添加用户消息到聊天记录 - 现在才添加到ChatBox
      if (documentInfo) {
        // 构建显示的消息内容，只包含文档名称和用户问题
        const displayMessage = userMessage ? `用户问题: ${userMessage}` : `上传了文档: ${documentInfo.name}`;
        
        this.addMessage(
          'user', 
          displayMessage, 
          true, 
          documentInfo.name, 
          documentInfo.type
        );
        // 清除已上传的文档
        this.uploadedDocument = null;
      } else {
        this.addMessage('user', userMessage);
      }

      console.log('发送给后端的消息内容:', userMessage, '文档信息:', documentInfo); // 添加调试信息

      try {
        // 调用新的API处理函数
        this.handleAIMessageStreamWithDocument(userMessage, documentInfo); 
      } catch (error) {
        console.error('发送失败:', error);
        this.addSystemMessage(`请求失败: ${error.message}`);
      }
    },
    
    async handleAIMessageStreamWithDocument(userMessage, documentInfo) {
      // 设置思考状态为true
      this.isThinking = true;
      
      // 添加思考中动画占位消息
      const thinkingMessage = {
        role: 'assistant',
        content: '',  // 初始内容为空
        isThinking: true,
        isStreaming: true  // 添加流式状态标识
      };
      this.messages.push(thinkingMessage);
      
      try {
        // 发送POST请求到后端API
        const response = await fetch('/chat', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            session_id: this.sessionId,
            message: userMessage,
            document: documentInfo
          })
        });
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let aiResponse = '';
        
        // 处理流式响应
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          
          const chunk = decoder.decode(value, { stream: true });
          const lines = chunk.split('\n');
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.slice(6); // 移除 'data: ' 前缀
              
              if (dataStr === '[DONE]') {
                // 完成后移除流式状态
                const thinkingMsgIndex = this.messages.findIndex(msg => msg.isThinking);
                if (thinkingMsgIndex !== -1) {
                  this.messages[thinkingMsgIndex].isThinking = false;
                  this.messages[thinkingMsgIndex].isStreaming = false;
                  this.messages[thinkingMsgIndex].content = aiResponse;
                }
                this.isThinking = false;
                this.loadHistory();
                return;
              }
              
              if (dataStr.trim() === '') continue;
              if (dataStr.trim() === ': heartbeat') continue;
              
              try {
                const data = JSON.parse(dataStr);
                
                if (data.error) {
                  this.messages = this.messages.filter(msg => !msg.isThinking);
                  this.messages.push({
                    role: 'assistant',
                    content: `<div class="error">${data.error}</div>`
                  });
                  this.isThinking = false;
                  return;
                }
                
                if (data.content) {
                  aiResponse += data.content;
                  // 实时更新内容
                  const thinkingMsgIndex = this.messages.findIndex(msg => msg.isThinking);
                  if (thinkingMsgIndex !== -1) {
                    // 直接更新内容，Vue会响应式更新
                    this.messages[thinkingMsgIndex].content = aiResponse;
                  }
                  
                  // 高亮代码
                  this.$nextTick(() => {
                    if (window.Prism) {
                      window.Prism.highlightAll();
                    }
                    // 确保滚动到底部
                    const chatBox = document.querySelector('.chat-box');
                    if (chatBox) {
                      chatBox.scrollTop = chatBox.scrollHeight;
                    }
                  });
                }
              } catch (e) {
                console.error('解析数据错误:', e, '数据:', dataStr);
              }
            }
          }
        }
      } catch (error) {
        console.error('建立连接失败:', error);
        this.messages = this.messages.filter(msg => !msg.isThinking);
        this.messages.push({
          role: 'assistant',
          content: `<div class="error">连接失败: ${error.message}</div>`
        });
        this.isThinking = false;
      }
    },
    
    async loadHistory() {
      try {
        const response = await fetch('/history');
        if (!response.ok) {
          throw new Error(`服务器错误: ${response.status}`);
        }
        this.history = await response.json();
      } catch (error) {
        console.error('加载历史记录失败:', error);
        this.addSystemMessage(`加载历史记录失败: ${error.message}`);
      }
    },
    
    async loadHistorySession(sessionId) {
      try {
        const response = await fetch(`/history/${sessionId}`);
        if (!response.ok) {
          throw new Error(`服务器错误: ${response.status}`);
        }

        const history = await response.json();
        this.sessionId = sessionId;
        this.messages = [];

        // 首先获取该会话的文件信息
        const fileNames = await this.fetchDocumentNamesForSession(sessionId);
        const fileNameMap = {}; // 创建文件名映射，以存储原始文件名
        fileNames.forEach(file => {
          fileNameMap[file.stored_name] = file.original_name;
        });

        history.messages.forEach(msg => {
          if (msg.role === 'user') {
            let textContent = '';
            let hasDocument = false;
            let documentName = '';
            
            msg.content.forEach(content => {
              if (content.type === 'image_url') {
                this.addMessage('user', content.image_url.url, true);
              } else if (content.type === 'text') {
                // 检查是否包含文档内容
                if (content.text.includes('\n文档内容:\n') || content.text.startsWith('文档内容:\n')) {
                  hasDocument = true;
                  
                  // 提取用户的问题部分
                  if (content.text.includes('\n\n用户问题: ')) {
                    const parts = content.text.split('\n\n用户问题: ');
                    const userQuestion = parts[1];
                    textContent = userQuestion;
                    
                    // 从文档内容中提取文档名称
                    const docContentPart = parts[0];
                    const nameMatch = docContentPart.match(/文档名称: ([^\n]+)/);
                    if (nameMatch) {
                      documentName = nameMatch[1];
                    }
                  } else {
                    // 没有用户问题，只上传了文档
                    textContent = '上传了文档并询问相关问题';
                    
                    // 从文档内容中提取文档名称
                    const nameMatch = content.text.match(/文档名称: ([^\n]+)/);
                    if (nameMatch) {
                      documentName = nameMatch[1];
                    } else {
                      // 如果没有在文本中找到文档名称，使用从数据库获取的第一个文件名
                      if (fileNames && fileNames.length > 0) {
                        documentName = fileNames[0].original_name;
                      }
                    }
                  }
                } else {
                  textContent = content.text;
                }
              }
            });
            
            if (hasDocument) {
              // 如果用户有提问，则显示问题；否则显示上传文档信息
              let displayText = textContent;
              if (textContent === '上传了文档并询问相关问题' && documentName) {
                displayText = `上传了文档: ${documentName}`;
              }
              this.addMessage('user', displayText, true, documentName, documentName.split('.').pop());
            } else {
              this.addMessage('user', textContent);
            }
          } else if (msg.role === 'assistant') {
            let assistantText = '';
            msg.content.forEach(content => {
              if (content.type === 'text') {
                assistantText += content.text;
              }
            });
            this.addMessage('assistant', assistantText);
          }
        });

      } catch (error) {
        console.error('加载对话失败:', error);
        this.addSystemMessage(`加载对话失败: ${error.message}`);
      }
    },

    async fetchDocumentNamesForSession(sessionId) {
      // 从后端获取该会话的文件名列表
      try {
        const response = await fetch(`/history/${sessionId}/files`);
        if (!response.ok) {
          throw new Error(`服务器错误: ${response.status}`);
        }
        const data = await response.json();
        if (data.files && data.files.length > 0) {
          // 返回所有文件的原始名称
          return data.files.map(file => file.original_name);
        }
        return [];
      } catch (error) {
        console.error('获取文档名称失败:', error);
        return [];
      }
    },

    async deleteHistory(sessionId) {
      if (!confirm('确定要删除此对话记录吗？')) return;

      try {
        const response = await fetch(`/history/${sessionId}`, {
          method: 'DELETE'
        });

        const result = await response.json();
        if (result.success) {
          this.loadHistory();
          if (sessionId === this.sessionId) {
            this.sessionId = null;
            this.messages = [];
          }
        } else {
          alert('删除失败: ' + (result.error || '未知错误'));
        }
      } catch (error) {
        alert('删除失败: ' + error.message);
      }
    },
    
    
    async loadTokenUsage() {

    },

    generateUUID() {
      return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        const r = Math.random() * 16 | 0, v = c === 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
      });
    },
    
    escapeHtml(text) {
      const div = document.createElement('div');
      div.textContent = text;
      return div.innerHTML;
    },
    
    initParticles() {
      const canvas = document.createElement('canvas');
      canvas.user_id = 'particle-canvas';
      canvas.style.position = 'fixed';
      canvas.style.top = '0';
      canvas.style.left = '0';
      canvas.style.zIndex = '-1';
      document.body.appendChild(canvas);

      const ctx = canvas.getContext('2d');
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;

      const particles = [];
      const particleCount = 100;

      for (let i = 0; i < particleCount; i++) {
        particles.push({
          x: Math.random() * canvas.width,
          y: Math.random() * canvas.height,
          radius: Math.random() * 2 + 1,
          speed: Math.random() * 0.5 + 0.1,
          angle: Math.random() * Math.PI * 2,
          color: `rgba(${Math.floor(Math.random() * 50 + 150)},
                       ${Math.floor(Math.random() * 100 + 150)},
                       ${Math.floor(Math.random() * 100 + 200)},
                       ${Math.random() * 0.2 + 0.1})`
        });
      }

      function drawParticles() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        particles.forEach(p => {
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
          ctx.fillStyle = p.color;
          ctx.fill();

          p.x += Math.cos(p.angle) * p.speed;
          p.y += Math.sin(p.angle) * p.speed;

          if (p.x < 0 || p.x > canvas.width) p.angle = Math.PI - p.angle;
          if (p.y < 0 || p.y > canvas.height) p.angle = -p.angle;
        });

        requestAnimationFrame(drawParticles);
      }

      drawParticles();
      window.addEventListener('resize', () => {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
      });
    }
  }
};
</script>

<style>
@import './assets/mainPage.css';
@import './assets/login.css';
</style>