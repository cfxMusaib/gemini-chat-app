<template>
  <div class="chat-container">
    <div class="chat-messages" ref="messagesContainer">
      <div 
        v-for="(message, index) in messages" 
        :key="index" 
        :class="['message', message.type]"
      >
        <div class="message-content">{{ message.content }}</div>
        <div class="message-time">{{ message.timestamp }}</div>
      </div>
    </div>
    
    <div class="chat-input">
      <input 
        v-model="currentMessage" 
        @keyup.enter="sendMessage"
        placeholder="Type your message..."
        :disabled="isLoading"
      />
      <button @click="sendMessage" :disabled="isLoading || !currentMessage.trim()">
        {{ isLoading ? 'Sending...' : 'Send' }}
      </button>
    </div>
    
    <!-- Debug buttons -->
    <div class="debug-panel">
      <h4>Debug Panel</h4>
      <div class="debug-buttons">
        <button @click="debugLogin" class="debug-btn">Test Login</button>
        <button @click="debugAuthStatus" class="debug-btn">Test Auth Status</button>
        <button @click="debugSubmitChat" class="debug-btn">Test Submit Chat</button>
        <button @click="debugClear" class="debug-btn">Clear Debug</button>
      </div>
      <div v-if="debugResults.length > 0" class="debug-results">
        <div v-for="(result, index) in debugResults" :key="index" :class="['debug-result', result.isError ? 'error' : 'success']">
          <h5>{{ result.title }}</h5>
          <pre>{{ JSON.stringify(result.data, null, 2) }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import io from 'socket.io-client'

export default {
  name: 'ChatApp',
  props: {
    websocketUrl: {
      type: String,
      required: true
    }
  },
  setup(props) {
    const messages = ref([])
    const currentMessage = ref('')
    const isLoading = ref(false)
    const messagesContainer = ref(null)
    const debugResults = ref([])
    let socket = null

    const addMessage = (content, type = 'user') => {
      const message = {
        content,
        type,
        timestamp: new Date().toLocaleTimeString()
      }
      messages.value.push(message)
      
      // Auto scroll to bottom
      nextTick(() => {
        if (messagesContainer.value) {
          messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
        }
      })
    }

    const sendMessage = async () => {
      if (!currentMessage.value.trim() || isLoading.value) return
      
      const message = currentMessage.value.trim()
      currentMessage.value = ''
      isLoading.value = true
      
      // Add user message to chat
      addMessage(message, 'user')
      
      try {
        // Send message to backend with unique client ID
        const response = await fetch(`${props.websocketUrl.replace('ws://', 'http://').replace('wss://', 'https://')}/submitChatData`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          credentials: 'include',
          body: JSON.stringify({ 
            query: message,
            client_id: socket?.id || 'unknown'
          })
        })
        
        if (!response.ok) {
          throw new Error('Failed to send message')
        }
      } catch (error) {
        console.error('Error sending message:', error)
        addMessage('Error sending message. Please try again.', 'error')
        isLoading.value = false
      }
    }

    const connectWebSocket = () => {
      // Use the full URL for Socket.IO connection
      const wsUrl = props.websocketUrl
      console.log('Connecting to WebSocket:', wsUrl)
      
      // Configure Socket.IO with authentication
      socket = io(wsUrl, {
        withCredentials: true,  // Send cookies with WebSocket connection
        transports: ['websocket', 'polling']  // Allow both transports
      })
      
      socket.on('connect', () => {
        console.log('Connected to WebSocket')
        // addMessage('Connected to chat server', 'system')
      })
      
      socket.on('cfx-genai', (data) => {
        console.log('Received cfx-genai event:', data)
        isLoading.value = false
        
        if (data.error) {
          addMessage(`Error: ${data.error}`, 'error')
        } else if (data.response) {
          addMessage(data.response, 'bot')
        }
      })
      
      socket.on('disconnect', () => {
        console.log('Disconnected from WebSocket')
        addMessage('Disconnected from chat server', 'system')
      })
      
      socket.on('connect_error', (error) => {
        console.error('WebSocket connection error:', error)
        addMessage('Failed to connect to chat server', 'error')
      })
    }

    // Debug functions
    const addDebugResult = (title, data, isError = false) => {
      debugResults.value.push({
        title,
        data,
        isError,
        timestamp: new Date().toLocaleTimeString()
      })
    }

    const debugLogin = async () => {
      try {
        console.log('Testing login...')
        const response = await fetch(`${props.websocketUrl.replace('ws://', 'http://').replace('https://', 'https://')}/login`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          credentials: 'include',
          body: JSON.stringify({
            username: 'admin',
            password: 'admin123'
          })
        })
        
        const data = await response.json()
        console.log('Login response:', data)
        console.log('Document cookies:', document.cookie)
        
        addDebugResult('Login Test', {
          status: response.status,
          data: data,
          cookies: document.cookie
        })
        
      } catch (error) {
        console.error('Login error:', error)
        addDebugResult('Login Error', { error: error.message }, true)
      }
    }

    const debugAuthStatus = async () => {
      try {
        console.log('Testing auth status...')
        const response = await fetch(`${props.websocketUrl.replace('ws://', 'http://').replace('https://', 'https://')}/auth/status`, {
          credentials: 'include'
        })
        
        const data = await response.json()
        console.log('Auth status:', data)
        
        addDebugResult('Auth Status Test', {
          status: response.status,
          data: data,
          cookies: document.cookie
        })
        
      } catch (error) {
        console.error('Auth status error:', error)
        addDebugResult('Auth Status Error', { error: error.message }, true)
      }
    }

    const debugSubmitChat = async () => {
      try {
        console.log('Testing submit chat...')
        const response = await fetch(`${props.websocketUrl.replace('ws://', 'http://').replace('https://', 'https://')}/submitChatData`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          credentials: 'include',
          body: JSON.stringify({
            query: 'Hello debug test',
            client_id: socket?.id || 'debug123'
          })
        })
        
        const data = await response.json()
        console.log('Submit chat response:', data)
        
        addDebugResult('Submit Chat Test', {
          status: response.status,
          data: data,
          cookies: document.cookie
        })
        
      } catch (error) {
        console.error('Submit chat error:', error)
        addDebugResult('Submit Chat Error', { error: error.message }, true)
      }
    }

    const debugClear = () => {
      debugResults.value = []
    }

    onMounted(() => {
      connectWebSocket()
    })

    onUnmounted(() => {
      if (socket) {
        socket.disconnect()
      }
    })

    return {
      messages,
      currentMessage,
      isLoading,
      messagesContainer,
      debugResults,
      sendMessage,
      debugLogin,
      debugAuthStatus,
      debugSubmitChat,
      debugClear
    }
  }
}
</script>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: 500px;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  font-family: Arial, sans-serif;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background-color: #f9f9f9;
}

.message {
  margin-bottom: 12px;
  padding: 8px 12px;
  border-radius: 8px;
  max-width: 80%;
}

.message.user {
  background-color: #007bff;
  color: white;
  margin-left: auto;
  text-align: right;
}

.message.bot {
  background-color: white;
  color: #333;
  border: 1px solid #ddd;
}

.message.system {
  background-color: #e9ecef;
  color: #6c757d;
  text-align: center;
  font-style: italic;
  max-width: 100%;
}

.message.error {
  background-color: #dc3545;
  color: white;
  max-width: 100%;
}

.message-content {
  margin-bottom: 4px;
}

.message-time {
  font-size: 0.8em;
  opacity: 0.7;
}

.chat-input {
  display: flex;
  padding: 16px;
  background-color: white;
  border-top: 1px solid #ddd;
}

.chat-input input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  margin-right: 8px;
}

.chat-input input:focus {
  outline: none;
  border-color: #007bff;
}

.chat-input button {
  padding: 8px 16px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.chat-input button:hover:not(:disabled) {
  background-color: #0056b3;
}

.chat-input button:disabled {
  background-color: #6c757d;
  cursor: not-allowed;
}

/* Debug Panel Styles */
.debug-panel {
  background-color: #f8f9fa;
  border-top: 1px solid #dee2e6;
  padding: 15px;
  font-size: 14px;
}

.debug-panel h4 {
  margin: 0 0 10px 0;
  color: #495057;
  font-size: 16px;
}

.debug-buttons {
  display: flex;
  gap: 8px;
  margin-bottom: 15px;
  flex-wrap: wrap;
}

.debug-btn {
  background-color: #6c757d;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.debug-btn:hover {
  background-color: #5a6268;
}

.debug-results {
  max-height: 300px;
  overflow-y: auto;
}

.debug-result {
  margin-bottom: 10px;
  padding: 10px;
  border-radius: 4px;
  border: 1px solid #dee2e6;
}

.debug-result.success {
  background-color: #d4edda;
  border-color: #c3e6cb;
}

.debug-result.error {
  background-color: #f8d7da;
  border-color: #f5c6cb;
}

.debug-result h5 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: bold;
}

.debug-result pre {
  margin: 0;
  font-size: 12px;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
