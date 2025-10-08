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
      // Convert http://localhost:5001 to localhost:5001 for Socket.IO
      const wsUrl = props.websocketUrl.replace('http://', '').replace('https://', '')
      console.log('Connecting to WebSocket:', wsUrl)
      socket = io(wsUrl)
      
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
      sendMessage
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
</style>
