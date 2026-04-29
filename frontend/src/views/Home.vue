<template>
  <div class="home-container">
    <header class="header">
      <div class="header-content">
        <div class="logo">
          <span class="logo-icon">🍾</span>
          <span class="logo-text">漂流瓶</span>
        </div>
        <div class="user-info">
          <span class="welcome-text">你好，{{ userStore.username }}</span>
          <button class="btn btn-secondary btn-logout" @click="handleLogout">
            退出登录
          </button>
        </div>
      </div>
    </header>

    <main class="main">
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-icon">🎯</div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.thrown }}</div>
            <div class="stat-label">已扔出</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">🎣</div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.picked }}</div>
            <div class="stat-label">已打捞</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">🌊</div>
          <div class="stat-info">
            <div class="stat-number">{{ stats.available }}</div>
            <div class="stat-label">海中漂流</div>
          </div>
        </div>
      </div>

      <div class="content-grid">
        <div class="card action-card">
          <div class="action-icon throw-icon">💌</div>
          <h2 class="action-title">扔出漂流瓶</h2>
          <p class="action-desc">写下你的心情，让它随波逐流</p>

          <div class="form-group">
            <textarea
              v-model="bottleContent"
              placeholder="写下你想说的话..."
              maxlength="500"
              class="bottle-input"
            ></textarea>
            <div class="char-count">{{ bottleContent.length }}/500</div>
          </div>

          <button
            class="btn btn-primary btn-block"
            :disabled="!bottleContent.trim() || throwing"
            @click="handleThrow"
          >
            {{ throwing ? '扔出中...' : '扔 出' }}
          </button>

          <div v-if="throwMessage" :class="['message', throwSuccess ? 'success' : 'error']">
            {{ throwMessage }}
          </div>
        </div>

        <div class="card action-card">
          <div class="action-icon fish-icon">🎣</div>
          <h2 class="action-title">打捞漂流瓶</h2>
          <p class="action-desc">每次打捞有50%的成功率</p>

          <button
            class="btn btn-primary btn-fish"
            :disabled="fishing"
            @click="handleFish"
          >
            {{ fishing ? '打捞中...' : '开始打捞' }}
          </button>

          <div v-if="fishResult" class="fish-result">
            <div v-if="fishResult.success" class="bottle-card">
              <div class="bottle-header">
                <span class="bottle-icon">📜</span>
                <span class="bottle-time">{{ fishResult.bottle.created_at }}</span>
              </div>
              <div class="bottle-content">{{ fishResult.bottle.content }}</div>
            </div>
            <div v-else class="fail-message">
              <span class="fail-icon">😔</span>
              <span>{{ fishResult.message }}</span>
            </div>
          </div>

          <div v-if="fishMessage && !fishResult" :class="['message', fishSuccess ? 'success' : 'error']">
            {{ fishMessage }}
          </div>
        </div>
      </div>
    </main>

    <footer class="footer">
      <p>🍾 漂流瓶 - 让缘分随波逐流</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import api from '@/api'

const router = useRouter()
const userStore = useUserStore()

const bottleContent = ref('')
const throwing = ref(false)
const fishing = ref(false)

const throwMessage = ref('')
const throwSuccess = ref(false)

const fishResult = ref<any>(null)
const fishMessage = ref('')
const fishSuccess = ref(false)

const stats = ref({
  thrown: 0,
  picked: 0,
  available: 0
})

onMounted(() => {
  loadStats()
})

async function loadStats() {
  try {
    const data = await api.getStats()
    stats.value = data
  } catch (err) {
    console.error('加载统计失败:', err)
  }
}

function handleLogout() {
  userStore.logout()
  router.push({ name: 'login' })
}

async function handleThrow() {
  if (!bottleContent.value.trim()) return

  throwing.value = true
  throwMessage.value = ''
  throwSuccess.value = false

  try {
    const result = await api.throwBottle(bottleContent.value)
    throwMessage.value = result.message
    throwSuccess.value = true
    bottleContent.value = ''
    loadStats()
  } catch (err: any) {
    throwMessage.value = err.response?.data?.message || '扔出失败，请重试'
    throwSuccess.value = false
  } finally {
    throwing.value = false
  }
}

async function handleFish() {
  fishing.value = true
  fishResult.value = null
  fishMessage.value = ''
  fishSuccess.value = false

  try {
    const result = await api.fishBottle()
    if (result.success) {
      fishResult.value = result
      fishSuccess.value = true
    } else {
      fishResult.value = {
        success: false,
        message: result.message
      }
      fishSuccess.value = false
    }
    loadStats()
  } catch (err: any) {
    fishMessage.value = err.response?.data?.message || '打捞失败，请重试'
    fishSuccess.value = false
  } finally {
    fishing.value = false
  }
}
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  font-size: 32px;
}

.logo-text {
  font-size: 24px;
  font-weight: 700;
  color: #333;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.welcome-text {
  color: #666;
}

.btn-logout {
  padding: 8px 20px;
  font-size: 14px;
}

.main {
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px 20px;
  width: 100%;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin-bottom: 32px;
}

.stat-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.stat-icon {
  font-size: 40px;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-number {
  font-size: 32px;
  font-weight: 700;
  color: #667eea;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-top: 4px;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
}

.action-card {
  text-align: center;
}

.action-icon {
  font-size: 56px;
  margin-bottom: 16px;
}

.throw-icon {
  animation: float 3s ease-in-out infinite;
}

.fish-icon {
  animation: bob 2s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-10px) rotate(5deg); }
}

@keyframes bob {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

.action-title {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.action-desc {
  color: #666;
  margin-bottom: 24px;
}

.bottle-input {
  min-height: 150px !important;
  font-size: 16px !important;
  line-height: 1.6 !important;
}

.char-count {
  text-align: right;
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.btn-block {
  width: 100%;
  padding: 14px 32px;
  font-size: 16px;
}

.btn-fish {
  width: 100%;
  padding: 16px 32px;
  font-size: 18px;
}

.message {
  margin-top: 16px;
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 14px;
}

.message.success {
  background: #f6ffed;
  border: 1px solid #b7eb8f;
  color: #52c41a;
}

.message.error {
  background: #fff1f0;
  border: 1px solid #ffa39e;
  color: #cf1322;
}

.fish-result {
  margin-top: 24px;
}

.bottle-card {
  background: linear-gradient(135deg, #fff9e6 0%, #fff3cd 100%);
  border: 1px solid #ffeaa7;
  border-radius: 12px;
  padding: 20px;
  text-align: left;
}

.bottle-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.bottle-icon {
  font-size: 24px;
}

.bottle-time {
  font-size: 12px;
  color: #999;
}

.bottle-content {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
  white-space: pre-wrap;
}

.fail-message {
  background: #f1f1f1;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.fail-icon {
  font-size: 48px;
}

.fail-message span:last-child {
  color: #666;
  font-size: 16px;
}

.footer {
  text-align: center;
  padding: 24px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
}

@media (max-width: 768px) {
  .stats-row {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .content-grid {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .header-content {
    flex-direction: column;
    gap: 12px;
  }
}
</style>
