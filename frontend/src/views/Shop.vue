<template>
  <div class="shop-container">
    <header class="header">
      <div class="header-content">
        <div class="logo" @click="goHome" style="cursor: pointer">
          <span class="logo-icon">🍾</span>
          <span class="logo-text">漂流瓶</span>
        </div>
        <div class="header-tabs">
          <button
            class="tab-btn"
            @click="goHome"
          >
            漂流瓶
          </button>
          <button
            class="tab-btn active"
          >
            商店
          </button>
        </div>
        <div class="user-info">
          <div class="user-coins">
            <span class="coin-icon">💰</span>
            <span class="coin-count">{{ userStore.coins }}</span>
          </div>
          <button class="btn btn-secondary btn-logout" @click="handleLogout">
            退出登录
          </button>
        </div>
      </div>
    </header>

    <main class="main">
      <h2 class="page-title">道具商店</h2>
      <p class="page-desc">使用金币购买道具，让你的漂流瓶之旅更加精彩！</p>

      <div class="shop-grid">
        <div class="shop-item card">
          <div class="item-icon">📢</div>
          <h3 class="item-name">小喇叭</h3>
          <p class="item-desc">使用小喇叭可以发送弹幕，所有在线用户都能看到你的消息</p>
          <div class="item-price">
            <span class="price-icon">💰</span>
            <span class="price-value">100</span>
          </div>
          <div class="item-owned">
            已拥有: <span class="owned-count">{{ userStore.horns }}</span> 个
          </div>
          <div class="buy-controls">
            <button class="btn btn-secondary btn-qty" @click="decreaseQty('horn')">-</button>
            <span class="qty-value">{{ buyQty.horn }}</span>
            <button class="btn btn-secondary btn-qty" @click="increaseQty('horn')">+</button>
          </div>
          <button
            class="btn btn-primary btn-buy"
            :disabled="buying.horn || userStore.coins < buyQty.horn * 100"
            @click="handleBuy('horn')"
          >
            {{ buying.horn ? '购买中...' : `购买 (${buyQty.horn * 100} 金币)` }}
          </button>
        </div>

        <div class="shop-item card">
          <div class="item-icon">📝</div>
          <h3 class="item-name">便签</h3>
          <p class="item-desc">使用便签可以在首页便签栏留言，所有人都能看到你的留言</p>
          <div class="item-price">
            <span class="price-icon">💰</span>
            <span class="price-value">200</span>
          </div>
          <div class="item-owned">
            已拥有: <span class="owned-count">{{ userStore.notes }}</span> 个
          </div>
          <div class="buy-controls">
            <button class="btn btn-secondary btn-qty" @click="decreaseQty('note')">-</button>
            <span class="qty-value">{{ buyQty.note }}</span>
            <button class="btn btn-secondary btn-qty" @click="increaseQty('note')">+</button>
          </div>
          <button
            class="btn btn-primary btn-buy"
            :disabled="buying.note || userStore.coins < buyQty.note * 200"
            @click="handleBuy('note')"
          >
            {{ buying.note ? '购买中...' : `购买 (${buyQty.note * 200} 金币)` }}
          </button>
        </div>
      </div>

      <div class="tips-section">
        <h3 class="tips-title">💡 小提示</h3>
        <ul class="tips-list">
          <li>打捞漂流瓶时有概率获得金币、小喇叭或便签道具</li>
          <li>小喇叭可以让你的消息以弹幕形式在所有在线用户页面顶部滚动显示</li>
          <li>便签可以让你的留言显示在首页底部的便签栏中</li>
          <li>金币也可以通过商店页面购买更多道具</li>
        </ul>
      </div>
    </main>

    <footer class="footer">
      <p>🍾 漂流瓶 - 让缘分随波逐流</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import api from '@/api'

const router = useRouter()
const userStore = useUserStore()

const buyQty = reactive({
  horn: 1,
  note: 1
})

const buying = reactive({
  horn: false,
  note: false
})

function goHome() {
  router.push({ name: 'home' })
}

function handleLogout() {
  userStore.logout()
  router.push({ name: 'login' })
}

function increaseQty(type: 'horn' | 'note') {
  if (buyQty[type] < 99) {
    buyQty[type]++
  }
}

function decreaseQty(type: 'horn' | 'note') {
  if (buyQty[type] > 1) {
    buyQty[type]--
  }
}

async function handleBuy(type: 'horn' | 'note') {
  const qty = buyQty[type]
  const price = type === 'horn' ? 100 : 200
  
  if (userStore.coins < qty * price) {
    alert('金币不足！')
    return
  }

  buying[type] = true
  try {
    const result = await api.buyItem(type, qty)
    if (result.success) {
      userStore.updateUserInfo(result.user)
      buyQty[type] = 1
      alert(`购买成功！获得 ${qty} 个${type === 'horn' ? '小喇叭' : '便签'}`)
    }
  } catch (err: any) {
    console.error('购买失败:', err)
    alert(err.response?.data?.message || '购买失败，请重试')
  } finally {
    buying[type] = false
  }
}
</script>

<style scoped>
.shop-container {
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
  gap: 20px;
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

.header-tabs {
  display: flex;
  gap: 8px;
}

.tab-btn {
  padding: 8px 20px;
  border: none;
  background: transparent;
  color: #666;
  font-size: 14px;
  cursor: pointer;
  border-radius: 20px;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  gap: 6px;
}

.tab-btn:hover {
  background: rgba(102, 126, 234, 0.1);
}

.tab-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-coins {
  display: flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
  padding: 6px 12px;
  border-radius: 20px;
}

.coin-icon {
  font-size: 16px;
}

.coin-count {
  font-weight: 600;
  color: #8b4513;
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

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: white;
  margin-bottom: 8px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.page-desc {
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 32px;
  font-size: 16px;
}

.shop-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
  margin-bottom: 40px;
}

.shop-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.item-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.item-name {
  font-size: 20px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.item-desc {
  color: #666;
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 16px;
}

.item-price {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 12px;
}

.price-icon {
  font-size: 18px;
}

.price-value {
  font-size: 24px;
  font-weight: 700;
  color: #ff9800;
}

.item-owned {
  color: #888;
  font-size: 14px;
  margin-bottom: 16px;
}

.owned-count {
  color: #667eea;
  font-weight: 600;
}

.buy-controls {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.btn-qty {
  width: 36px;
  height: 36px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 600;
}

.qty-value {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  min-width: 40px;
  text-align: center;
}

.btn-buy {
  width: 100%;
  padding: 12px;
  font-size: 16px;
}

.tips-section {
  background: rgba(255, 255, 255, 0.9);
  border-radius: 16px;
  padding: 24px;
}

.tips-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
}

.tips-list {
  list-style: none;
  padding: 0;
}

.tips-list li {
  color: #666;
  padding: 8px 0;
  padding-left: 24px;
  position: relative;
  line-height: 1.6;
}

.tips-list li::before {
  content: '•';
  position: absolute;
  left: 8px;
  color: #667eea;
  font-weight: bold;
}

.footer {
  text-align: center;
  padding: 24px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border: none;
  transition: all 0.3s ease;
  text-decoration: none;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
  background: #f1f1f1;
  color: #333;
}

.btn-secondary:hover:not(:disabled) {
  background: #e0e0e0;
}

.card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  backdrop-filter: blur(10px);
  padding: 32px;
}

@media (max-width: 768px) {
  .header-content {
    flex-wrap: wrap;
  }

  .header-tabs {
    order: 3;
    width: 100%;
    justify-content: center;
  }

  .user-info {
    width: 100%;
    justify-content: space-between;
  }

  .shop-grid {
    grid-template-columns: 1fr;
  }
}
</style>
