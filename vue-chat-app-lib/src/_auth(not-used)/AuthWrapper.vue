<template>
  <div class="auth-wrapper">
    <!-- Show login form if not authenticated -->
    <login-form 
      v-if="!isAuthenticated && !isLoading"
      :api-url="apiUrl"
      @login-success="handleLoginSuccess"
    />
    
    <!-- Show loading spinner while checking auth status -->
    <div v-if="isLoading" class="loading">
      <div class="spinner"></div>
      <p>Checking authentication...</p>
    </div>
    
    <!-- Show chat app if authenticated -->
    <div v-if="isAuthenticated" class="authenticated-content">
      <div class="user-info">
        <span>Welcome, {{ user.name }}!</span>
        <button @click="handleLogout" class="logout-btn">Logout</button>
      </div>
      <slot></slot>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import LoginForm from './LoginForm.vue'

export default {
  name: 'AuthWrapper',
  components: {
    LoginForm
  },
  props: {
    apiUrl: {
      type: String,
      required: true
    }
  },
  setup(props) {
    const isAuthenticated = ref(false)
    const isLoading = ref(true)
    const user = ref(null)

    const checkAuthStatus = async () => {
      try {
        const response = await fetch(`${props.apiUrl}/auth/status`, {
          credentials: 'include'
        })
        const data = await response.json()
        
        if (data.authenticated) {
          isAuthenticated.value = true
          user.value = data.user
        } else {
          isAuthenticated.value = false
          user.value = null
        }
      } catch (error) {
        console.error('Auth check failed:', error)
        isAuthenticated.value = false
        user.value = null
      } finally {
        isLoading.value = false
      }
    }

    const handleLoginSuccess = (userData) => {
      isAuthenticated.value = true
      user.value = userData
    }

    const handleLogout = async () => {
      try {
        await fetch(`${props.apiUrl}/logout`, {
          method: 'POST',
          credentials: 'include'
        })
        isAuthenticated.value = false
        user.value = null
      } catch (error) {
        console.error('Logout failed:', error)
        // Still clear local state even if request fails
        isAuthenticated.value = false
        user.value = null
      }
    }

    onMounted(() => {
      checkAuthStatus()
    })

    return {
      isAuthenticated,
      isLoading,
      user,
      handleLoginSuccess,
      handleLogout
    }
  }
}
</script>

<style scoped>
.auth-wrapper {
  width: 100%;
  height: 100%;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #007bff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 15px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading p {
  color: #666;
  margin: 0;
}

.authenticated-content {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.user-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 15px;
  background-color: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
  font-size: 14px;
}

.user-info span {
  color: #495057;
  font-weight: 500;
}

.logout-btn {
  background-color: #dc3545;
  color: white;
  border: none;
  padding: 5px 10px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.logout-btn:hover {
  background-color: #c82333;
}
</style>
