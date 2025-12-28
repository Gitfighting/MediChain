<template>
  <div class="auth-page">
    <div class="box">
      <h2>用户登录</h2>
      <form @submit.prevent="handleLogin">
        <div class="input-box">
          <label>用户名</label>
          <input type="text" v-model="username" required placeholder="请输入用户名" />
        </div>
        <div class="input-box">
          <label>密码</label>
          <input type="password" v-model="password" required placeholder="请输入密码" />
        </div>
        
        <div v-if="authStore.authError" class="error-msg">
          {{ authStore.authError }}
        </div>

        <div class="btn-box">
          <button type="submit" :disabled="authStore.isLoading">
            {{ authStore.isLoading ? '登录中...' : '立即登录' }}
          </button>
          <div class="links">
             <router-link to="/register">注册账号</router-link>
             <router-link to="/" class="guest-link">游客访问</router-link>
          </div>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useDocumentsStore } from '../stores/documents'

const authStore = useAuthStore()
const documentsStore = useDocumentsStore()

const username = ref('')
const password = ref('')

const handleLogin = async () => {
  await authStore.login(username.value, password.value)
  if (authStore.isAuthenticated) {
    documentsStore.syncGuestData()
    documentsStore.loadFromStorage()
    // Manual redirect after login
    import('../router').then(({ default: router }) => {
       const redirect = router.currentRoute.value.query.redirect as string || '/'
       router.push(redirect)
    })
  }
}
</script>

<style scoped>
/* Reset & Base Styles adapted from Registerdemo.css */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

.auth-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  flex-direction: column;
  background-image: url('../asset/basketball.jpeg');
  background-repeat: no-repeat;
  background-size: cover;
  background-position: center;
  font-family: sans-serif; /* Add a default font */
}

.box {
    border-radius: 20px;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-direction: column;
    width: 350px;
    max-width: 90vw;
    padding: 40px 0; /* Adjusted padding */
    border-top: 1px solid rgba(255, 255, 255, 0.5);
    border-left: 1px solid rgba(255, 255, 255, 0.5);
    border-right: 1px solid rgba(255, 255, 255, 0.2);
    border-bottom: 1px solid rgba(255, 255, 255, 0.2);
    backdrop-filter: blur(10px);
    background: rgba(50, 50, 50, 0.2);
    box-shadow: 0 15px 25px rgba(0,0,0,0.2);
}

.box > h2 {
    color: rgba(255, 255, 255, 0.9);
    margin-bottom: 30px;
    font-size: 24px;
}

.input-box {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: start;
    margin-bottom: 20px;
    width: 100%;
    padding: 0 40px; /* Center align content with padding */
}

.input-box > label {
    margin-bottom: 5px;
    color: rgba(255, 255, 255, 0.9);
    font-size: 13px;
}

.input-box > input {
    color: rgba(255, 255, 255, 0.9);
    font-size: 14px;
    height: 35px;
    width: 100%; /* Full width of container */
    background: rgba(255, 255, 255, 0.2); /* Slightly more transparent */
    border: 1px solid rgba(255, 255, 255, 0.5);
    border-radius: 5px;
    transition: 0.2s;
    outline: none;
    padding: 0 10px;
    letter-spacing: 1px;
}

.input-box > input:focus {
    border: 1px solid rgba(255, 255, 255, 0.9);
    background: rgba(255, 255, 255, 0.3);
}

.btn-box {
    margin-top: 20px;
    display: flex;
    width: 100%;
    justify-content: center;
    align-items: center;
    flex-direction: column;
    gap: 15px;
}

.btn-box > button {
    width: 150px; /* Slightly wider */
    height: 40px;
    border: 1px solid rgba(255, 255, 255, 0.8);
    background: rgba(15, 138, 191, 0.6);
    color: rgba(255, 255, 255, 0.9);
    border-radius: 5px;
    transition: 0.3s;
    cursor: pointer;
    font-size: 14px;
    font-weight: bold;
}

.btn-box > button:hover:not(:disabled) {
    background: rgba(5, 114, 159, 0.8);
    transform: translateY(-1px);
    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
}

.btn-box > button:disabled {
    opacity: 0.7;
    cursor: not-allowed;
}

.links {
    display: flex;
    gap: 15px;
    font-size: 12px;
}

.links a {
    color: rgba(255, 255, 255, 0.7);
    text-decoration: none;
    transition: color 0.2s;
}

.links a:hover {
    color: #fff;
    text-decoration: underline;
}

.error-msg {
    color: #ff6b6b;
    font-size: 12px;
    margin-bottom: 10px;
    text-align: center;
    padding: 0 40px;
}
</style>
