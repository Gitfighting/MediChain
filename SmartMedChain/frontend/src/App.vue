<script setup lang="ts">
import { RouterView, useRoute } from 'vue-router'
import { computed, onMounted } from 'vue'
import { useAuthStore } from './stores/auth'

const route = useRoute()
const showHeader = computed(() => !['ClyHealthDashboard', 'MedicalKnowledgeBase', 'SmartQARoom', 'Login', 'Register'].includes(route.name as string))

const authStore = useAuthStore()

onMounted(() => {
  authStore.checkAuth()
  // Check auth every 5 minutes
  setInterval(() => {
    authStore.checkAuth()
  }, 5 * 60 * 1000)
})
</script>

<template>
  <div class="app-container">
    <header class="app-header" v-if="showHeader">
      <!-- <div class="logo">智医链 · SMCC</div> -->
      <nav class="nav">
        <router-link to="/holographic">全息舱</router-link>
        <router-link to="/health-cockpit">驾驶舱</router-link>
        <router-link to="/digital-twin">数字孪生</router-link>
        <router-link to="/knowledge">知识库</router-link>
        <router-link to="/qa">问答室</router-link>
        <router-link to="/bio-stream">监控</router-link>
      </nav>
    </header>
    <router-view v-slot="{ Component }">
      <keep-alive include="MedicalKnowledgeBase,SmartQARoom">
        <component :is="Component" />
      </keep-alive>
    </router-view>
  </div>
</template>

<style scoped>
.app-container {
  width: 100%;
  height: 100%;
  background: #0f172a;
}
.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.logo {
  font-weight: 700;
  font-size: 14px;
  color: #67e8f9;
}
.nav {
  display: flex;
  gap: 10px;
}
.nav a {
  color: #cbd5e1;
  padding: 6px 10px;
  border: 1px solid #334155;
  border-radius: 8px;
}
.nav a.router-link-active {
  color: #67e8f9;
  border-color: #22d3ee;
}
.user-actions {
  display: flex;
  align-items: center;
}
.avatar-btn {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #cbd5e1;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}
.avatar-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  color: white;
}
</style>
