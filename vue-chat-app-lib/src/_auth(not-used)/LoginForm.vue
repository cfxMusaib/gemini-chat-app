<template>
  <div class="login-container">
    <div class="login-form">
      <h2>Login to Chat</h2>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="username">Username:</label>
          <input 
            id="username"
            v-model="username" 
            type="text" 
            required 
            placeholder="Enter username"
            :disabled="isLoading"
          />
        </div>
        
        <div class="form-group">
          <label for="password">Password:</label>
          <input 
            id="password"
            v-model="password" 
            type="password" 
            required 
            placeholder="Enter password"
            :disabled="isLoading"
          />
        </div>
        
        <button type="submit" :disabled="isLoading || !username || !password">
          {{ isLoading ? 'Logging in...' : 'Login' }}
        </button>
        
        <div v-if="error" class="error-message">
          {{ error }}
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'

export default {
  name: 'LoginForm',
  props: {
    apiUrl: {
      type: String,
      required: true
    }
  },
  emits: ['login-success'],
  setup(props, { emit }) {
    const username = ref('')
    const password = ref('')
    const isLoading = ref(false)
    const error = ref('')

    const handleLogin = async () => {
      if (!username.value || !password.value) return
      
      isLoading.value = true
      error.value = ''
      
      try {
        const response = await fetch(`${props.apiUrl}/login`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          credentials: 'include', // Important for cookies
          body: JSON.stringify({
            username: username.value,
            password: password.value
          })
        })
        
        const data = await response.json()
        
        if (response.ok) {
          emit('login-success', data.user)
        } else {
          error.value = data.error || 'Login failed'
        }
      } catch (err) {
        error.value = 'Network error. Please try again.'
        console.error('Login error:', err)
      } finally {
        isLoading.value = false
      }
    }

    return {
      username,
      password,
      isLoading,
      error,
      handleLogin
    }
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  padding: 20px;
}

.login-form {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 400px;
}

.login-form h2 {
  text-align: center;
  margin-bottom: 20px;
  color: #333;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
  color: #555;
}

.form-group input {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 16px;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: none;
  border-color: #007bff;
}

.form-group input:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}

button {
  width: 100%;
  padding: 12px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
  margin-bottom: 15px;
}

button:hover:not(:disabled) {
  background-color: #0056b3;
}

button:disabled {
  background-color: #6c757d;
  cursor: not-allowed;
}

.error-message {
  color: #dc3545;
  background-color: #f8d7da;
  border: 1px solid #f5c6cb;
  padding: 10px;
  border-radius: 4px;
  margin-bottom: 15px;
}

.demo-credentials {
  background-color: #f8f9fa;
  padding: 15px;
  border-radius: 4px;
  border: 1px solid #dee2e6;
}

.demo-credentials h3 {
  margin: 0 0 10px 0;
  color: #495057;
  font-size: 14px;
}

.demo-credentials p {
  margin: 5px 0;
  font-size: 14px;
  color: #6c757d;
}
</style>
