<template>
  <div class="auth-page">
    <div class="box register-box">
      <h2>用户注册</h2>
      <form @submit.prevent="handleRegister">
        <div class="input-box">
          <label>账号</label>
          <input type="text" v-model="form.username" required />
        </div>
        <div class="input-box">
          <label>邮箱</label>
          <input type="email" v-model="form.email" required />
        </div>
        <div class="input-box">
          <label>密码</label>
          <input type="password" v-model="form.password" required />
        </div>

        <div v-if="authStore.authError" class="error-msg">
          {{ authStore.authError }}
        </div>
        
        <div class="btn-box">
            <button type="submit" :disabled="authStore.isLoading">
              {{ authStore.isLoading ? '注册中...' : '立即注册' }}
            </button>
             <div class="links">
                <router-link to="/login">已有账号？去登录</router-link>
            </div>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useAuthStore } from '../stores/auth'
import bgImage from '@/asset/basketball.jpeg'

const authStore = useAuthStore()

const form = reactive({
  username: '',
  email: '',
  password: ''
})

const handleRegister = async () => {
  await authStore.register(form.username, form.email, form.password)
  
  if (authStore.isAuthenticated) {
    // Redirect logic
    import('../router').then(({ default: router }) => {
       const redirect = router.currentRoute.value.query.redirect as string || '/'
       router.push(redirect)
    })
  }
}
</script>

<style scoped>
/* Base Styles adapted from Login.vue and Registerdemo.css */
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
  padding: 20px;
  flex-direction: column;
  background-image: url('../asset/basketball.jpeg');
  background-repeat: no-repeat;
  background-size: cover;
  background-position: center;
  font-family: sans-serif;
}

.box {
    border-radius: 20px;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-direction: column;
    width: 380px; /* Slightly wider for register form */
    max-width: 90vw;
    padding: 30px 0;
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
    margin-bottom: 20px;
    font-size: 24px;
}

.input-box {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: start;
    margin-bottom: 15px;
    width: 100%;
    padding: 0 40px;
}

.input-box > label {
    margin-bottom: 5px;
    color: rgba(255, 255, 255, 0.9);
    font-size: 13px;
}

.input-box > input,
.input-box > textarea {
    color: rgba(255, 255, 255, 0.9);
    font-size: 14px;
    width: 100%;
    background: rgba(255, 255, 255, 0.2);
    border: 1px solid rgba(255, 255, 255, 0.5);
    border-radius: 5px;
    transition: 0.2s;
    outline: none;
    padding: 8px 10px;
    letter-spacing: 1px;
}

.input-box > input {
    height: 35px;
}

.input-box > textarea {
    resize: none;
    font-family: inherit;
}

.input-box > input:focus,
.input-box > textarea:focus {
    border: 1px solid rgba(255, 255, 255, 0.9);
    background: rgba(255, 255, 255, 0.3);
}

/* Remove unused styles */

.btn-box {
    margin-top: 15px;
    display: flex;
    width: 100%;
    justify-content: center;
    align-items: center;
    flex-direction: column;
    gap: 10px;
}

.btn-box > button {
    width: 150px;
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
}

.btn-box > button:disabled {
    opacity: 0.7;
    cursor: not-allowed;
}

.links {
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
