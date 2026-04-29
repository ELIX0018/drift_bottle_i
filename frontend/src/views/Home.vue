<template>
  <div class="home-container">
    <header class="header">
      <div class="header-content">
        <div class="logo">
          <span class="logo-icon">🍾</span>
          <span class="logo-text">漂流瓶</span>
        </div>
        <div class="header-tabs">
          <button
            class="tab-btn"
            :class="{ active: activeTab === 'main' }"
            @click="activeTab = 'main'"
          >
            漂流瓶
          </button>
          <button
            class="tab-btn"
            :class="{ active: activeTab === 'conversations' }"
            @click="loadConversations"
          >
            对话 <span v-if="stats.conversations > 0" class="badge">{{ stats.conversations }}</span>
          </button>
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
      <div v-if="activeTab === 'main'" class="main-content">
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
            <p class="action-desc">每次打捞有50%的成功率（每分钟仅能收取一次）</p>

            <button
              class="btn btn-primary btn-fish"
              :disabled="fishing || fishCooldown > 0"
              @click="handleFish"
            >
              {{ fishing ? '打捞中...' : fishCooldown > 0 ? `请等待 ${fishCooldown}s` : '开始打捞' }}
            </button>

            <div v-if="fishResult" class="fish-result">
              <div v-if="fishResult.success" class="bottle-card">
                <div class="bottle-header">
                  <span class="bottle-icon">📜</span>
                  <span class="bottle-time">{{ fishResult.bottle.created_at }}</span>
                </div>
                <div class="bottle-content">{{ fishResult.bottle.content }}</div>
                
                <div v-if="fishResult.bottle.messages && fishResult.bottle.messages.length > 0" class="bottle-messages">
                  <div class="messages-title">历史留言：</div>
                  <div v-for="msg in fishResult.bottle.messages" :key="msg.id" class="history-message">
                    <span class="msg-user">{{ msg.username }}</span>
                    <span class="msg-time">{{ msg.created_at }}</span>
                    <div class="msg-content">{{ msg.content }}</div>
                  </div>
                </div>

                <div class="bottle-actions">
                  <button class="btn btn-action btn-reply" @click="showReplyModal = true">
                    💬 回复
                  </button>
                  <button class="btn btn-action btn-throwback" @click="showThrowbackModal = true">
                    🌊 扔回
                  </button>
                </div>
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
      </div>

      <div v-else-if="activeTab === 'conversations'" class="conversations-content">
        <h2 class="section-title">我的对话</h2>
        
        <div v-if="conversations.length === 0" class="empty-state">
          <div class="empty-icon">💬</div>
          <p>暂无对话，捞个漂流瓶开始聊天吧！</p>
        </div>

        <div v-else class="conversation-list">
          <div
            v-for="conv in conversations"
            :key="conv.id"
            class="conversation-item"
            @click="openConversation(conv.id)"
          >
            <div class="conv-avatar">
              <span class="avatar-icon">👤</span>
            </div>
            <div class="conv-info">
              <div class="conv-header">
                <span class="conv-username">{{ conv.other_user.username }}</span>
                <span class="conv-time">{{ conv.updated_at }}</span>
              </div>
              <div class="conv-preview">
                <span class="preview-text">{{ conv.last_message ? conv.last_message.content : '开始对话吧' }}</span>
              </div>
            </div>
            <div class="conv-actions">
              <button class="btn btn-sm btn-danger" @click.stop="confirmDeleteConversation(conv.id)">
                删除
              </button>
            </div>
          </div>
        </div>
      </div>
    </main>

    <div v-if="showReplyModal" class="modal-overlay" @click.self="showReplyModal = false">
      <div class="modal-content modal-large">
        <div class="modal-header">
          <h3>回复漂流瓶</h3>
          <button class="modal-close" @click="showReplyModal = false">&times;</button>
        </div>
        <div class="modal-body">
          <div class="bottle-preview">
            <div class="preview-label">漂流瓶内容：</div>
            <div class="preview-content">{{ fishResult.bottle.content }}</div>
          </div>
          <div class="form-group">
            <label>发送第一条消息：</label>
            <textarea
              v-model="replyMessage"
              placeholder="输入你想说的话..."
              maxlength="500"
              class="message-input"
            ></textarea>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="showReplyModal = false">取消</button>
          <button
            class="btn btn-primary"
            :disabled="startingConversation"
            @click="handleStartConversation"
          >
            {{ startingConversation ? '创建中...' : '开始对话' }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="showThrowbackModal" class="modal-overlay" @click.self="showThrowbackModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>扔回漂流瓶</h3>
          <button class="modal-close" @click="showThrowbackModal = false">&times;</button>
        </div>
        <div class="modal-body">
          <div class="bottle-preview">
            <div class="preview-label">当前内容：</div>
            <div class="preview-content">{{ fishResult.bottle.content }}</div>
          </div>
          <div class="form-group">
            <label>添加你的留言（可选）：</label>
            <textarea
              v-model="throwbackMessage"
              placeholder="写下你的留言，让更多人看到..."
              maxlength="500"
              class="message-input"
            ></textarea>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="showThrowbackModal = false">取消</button>
          <button
            class="btn btn-primary"
            :disabled="throwingBack"
            @click="handleThrowBack"
          >
            {{ throwingBack ? '扔回中...' : '扔回大海' }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="showChatModal" class="modal-overlay modal-chat" @click.self="showChatModal = false">
      <div class="modal-content modal-chat-content">
        <div class="modal-header chat-header">
          <div class="chat-info">
            <span class="chat-avatar">👤</span>
            <span class="chat-username">{{ currentConversation?.other_user?.username }}</span>
          </div>
          <div class="chat-actions">
            <button class="btn btn-sm btn-danger" @click="confirmDeleteCurrentConversation">
              删除对话
            </button>
            <button class="modal-close" @click="showChatModal = false">&times;</button>
          </div>
        </div>
        
        <div class="chat-body" ref="chatBody">
          <div v-if="currentConversation?.bottle_content" class="bottle-origin">
            <div class="origin-label">📜 漂流瓶原内容：</div>
            <div class="origin-content">{{ currentConversation.bottle_content }}</div>
          </div>
          
          <div class="messages-container">
            <div
              v-for="msg in currentConversation?.messages || []"
              :key="msg.id"
              :class="['message-bubble', msg.is_me ? 'me' : 'other']"
            >
              <div v-if="!msg.is_me" class="msg-avatar">👤</div>
              <div class="msg-wrapper">
                <div v-if="!msg.is_me" class="msg-username">{{ msg.username }}</div>
                <div class="msg-text">{{ msg.content }}</div>
                <div class="msg-time">{{ msg.created_at }}</div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="chat-footer">
          <textarea
            v-model="chatMessage"
            placeholder="输入消息..."
            maxlength="500"
            class="chat-input"
            @keydown.enter.exact.prevent="handleSendMessage"
          ></textarea>
          <button
            class="btn btn-primary btn-send"
            :disabled="!chatMessage.trim() || sendingMessage"
            @click="handleSendMessage"
          >
            发送
          </button>
        </div>
      </div>
    </div>

    <div v-if="showDeleteConfirm" class="modal-overlay" @click.self="showDeleteConfirm = false">
      <div class="modal-content modal-small">
        <div class="modal-body delete-confirm-body">
          <div class="confirm-icon">⚠️</div>
          <p>确定要删除此对话吗？此操作不可恢复。</p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="showDeleteConfirm = false">取消</button>
          <button class="btn btn-danger" @click="executeDeleteConversation">确认删除</button>
        </div>
      </div>
    </div>

    <footer class="footer">
      <p>🍾 漂流瓶 - 让缘分随波逐流</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import api from '@/api'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref<'main' | 'conversations'>('main')
const bottleContent = ref('')
const throwing = ref(false)
const fishing = ref(false)
const fishCooldown = ref(0)
let cooldownTimer: number | null = null

const throwMessage = ref('')
const throwSuccess = ref(false)

const fishResult = ref<any>(null)
const fishMessage = ref('')
const fishSuccess = ref(false)

const stats = ref({
  thrown: 0,
  picked: 0,
  available: 0,
  conversations: 0
})

const showReplyModal = ref(false)
const showThrowbackModal = ref(false)
const showChatModal = ref(false)
const showDeleteConfirm = ref(false)

const replyMessage = ref('')
const throwbackMessage = ref('')
const chatMessage = ref('')

const startingConversation = ref(false)
const throwingBack = ref(false)
const sendingMessage = ref(false)

const conversations = ref<any[]>([])
const currentConversation = ref<any>(null)
const pendingDeleteConversationId = ref<number | null>(null)

const chatBody = ref<HTMLElement | null>(null)

watch(showChatModal, async (newVal) => {
  if (newVal) {
    await nextTick()
    scrollToBottom()
  }
})

onMounted(() => {
  loadStats()
})

function scrollToBottom() {
  if (chatBody.value) {
    chatBody.value.scrollTop = chatBody.value.scrollHeight
  }
}

function startCooldown(seconds: number) {
  fishCooldown.value = seconds
  if (cooldownTimer) {
    clearInterval(cooldownTimer)
  }
  cooldownTimer = window.setInterval(() => {
    fishCooldown.value--
    if (fishCooldown.value <= 0) {
      fishCooldown.value = 0
      if (cooldownTimer) {
        clearInterval(cooldownTimer)
        cooldownTimer = null
      }
    }
  }, 1000)
}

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
  if (fishCooldown.value > 0) return

  fishing.value = true
  fishResult.value = null
  fishMessage.value = ''
  fishSuccess.value = false

  try {
    const result = await api.fishBottle()
    if (result.success) {
      fishResult.value = result
      fishSuccess.value = true
      startCooldown(60)
    } else {
      if (result.retry_after) {
        startCooldown(result.retry_after)
      }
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

async function loadConversations() {
  activeTab.value = 'conversations'
  try {
    const result = await api.getConversations()
    if (result.success) {
      conversations.value = result.conversations
    }
  } catch (err) {
    console.error('加载对话列表失败:', err)
  }
}

async function openConversation(conversationId: number) {
  try {
    const result = await api.getConversationDetail(conversationId)
    if (result.success) {
      currentConversation.value = result.conversation
      showChatModal.value = true
    }
  } catch (err) {
    console.error('加载对话详情失败:', err)
  }
}

async function handleStartConversation() {
  if (!fishResult.value?.bottle?.id) return

  startingConversation.value = true
  try {
    const result = await api.startConversation(
      fishResult.value.bottle.id,
      replyMessage.value.trim()
    )
    if (result.success) {
      showReplyModal.value = false
      replyMessage.value = ''
      fishResult.value = null
      loadStats()
      await openConversation(result.conversation_id)
    }
  } catch (err: any) {
    console.error('创建对话失败:', err)
    alert(err.response?.data?.message || '创建对话失败，请重试')
  } finally {
    startingConversation.value = false
  }
}

async function handleThrowBack() {
  if (!fishResult.value?.bottle?.id) return

  throwingBack.value = true
  try {
    const result = await api.throwBackBottle(
      fishResult.value.bottle.id,
      throwbackMessage.value.trim()
    )
    if (result.success) {
      showThrowbackModal.value = false
      throwbackMessage.value = ''
      fishResult.value = null
      loadStats()
      alert('漂流瓶已成功扔回大海！')
    }
  } catch (err: any) {
    console.error('扔回失败:', err)
    alert(err.response?.data?.message || '扔回失败，请重试')
  } finally {
    throwingBack.value = false
  }
}

async function handleSendMessage() {
  if (!chatMessage.value.trim() || !currentConversation.value?.id) return

  const content = chatMessage.value.trim()
  chatMessage.value = ''
  sendingMessage.value = true

  try {
    const result = await api.sendMessage(currentConversation.value.id, content)
    if (result.success) {
      currentConversation.value.messages.push(result.msg)
      await nextTick()
      scrollToBottom()
      if (activeTab.value === 'conversations') {
        loadConversations()
      }
    }
  } catch (err: any) {
    console.error('发送消息失败:', err)
    alert(err.response?.data?.message || '发送失败，请重试')
    chatMessage.value = content
  } finally {
    sendingMessage.value = false
  }
}

function confirmDeleteConversation(conversationId: number) {
  pendingDeleteConversationId.value = conversationId
  showDeleteConfirm.value = true
}

function confirmDeleteCurrentConversation() {
  if (currentConversation.value?.id) {
    pendingDeleteConversationId.value = currentConversation.value.id
    showDeleteConfirm.value = true
  }
}

async function executeDeleteConversation() {
  if (!pendingDeleteConversationId.value) return

  try {
    const result = await api.deleteConversation(pendingDeleteConversationId.value)
    if (result.success) {
      showDeleteConfirm.value = false
      pendingDeleteConversationId.value = null
      
      if (showChatModal.value && currentConversation.value?.id === result.conversation_id) {
        showChatModal.value = false
        currentConversation.value = null
      }
      
      loadConversations()
      loadStats()
    }
  } catch (err: any) {
    console.error('删除对话失败:', err)
    alert(err.response?.data?.message || '删除失败，请重试')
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

.badge {
  background: #ff6b6b;
  color: white;
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 10px;
  min-width: 18px;
  text-align: center;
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

.card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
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

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  text-align: left;
  margin-bottom: 8px;
  color: #333;
  font-weight: 500;
}

.bottle-input {
  min-height: 150px !important;
  font-size: 16px !important;
  line-height: 1.6 !important;
}

.message-input {
  min-height: 100px !important;
  font-size: 14px !important;
}

.chat-input {
  min-height: 44px !important;
  max-height: 120px !important;
  font-size: 14px !important;
  resize: none;
  flex: 1;
  border-radius: 22px !important;
  padding: 12px 16px !important;
  line-height: 1.4 !important;
}

.char-count {
  text-align: right;
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s;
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

.btn-danger {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
  color: white;
}

.btn-danger:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 107, 107, 0.4);
}

.btn-sm {
  padding: 6px 12px;
  font-size: 12px;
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

.btn-action {
  padding: 10px 20px;
  font-size: 14px;
}

.btn-reply {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
}

.btn-throwback {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.btn-send {
  padding: 12px 24px;
  border-radius: 22px;
  min-width: 80px;
  height: 44px;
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

.bottle-messages {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px dashed #ddd;
}

.messages-title {
  font-size: 13px;
  color: #888;
  margin-bottom: 8px;
}

.history-message {
  background: rgba(255, 255, 255, 0.7);
  border-radius: 8px;
  padding: 10px;
  margin-bottom: 8px;
}

.history-message .msg-user {
  font-weight: 500;
  color: #667eea;
  font-size: 13px;
}

.history-message .msg-time {
  color: #999;
  font-size: 11px;
  margin-left: 8px;
}

.history-message .msg-content {
  margin-top: 4px;
  font-size: 14px;
  color: #333;
}

.bottle-actions {
  margin-top: 20px;
  display: flex;
  gap: 12px;
  justify-content: center;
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

.conversations-content {
  min-height: 400px;
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #333;
  margin-bottom: 20px;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
  color: #999;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.conversation-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.conversation-item {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.conversation-item:hover {
  transform: translateX(4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.conv-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.avatar-icon {
  font-size: 24px;
}

.conv-info {
  flex: 1;
  min-width: 0;
}

.conv-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.conv-username {
  font-weight: 600;
  color: #333;
  font-size: 15px;
}

.conv-time {
  font-size: 12px;
  color: #999;
}

.conv-preview {
  font-size: 13px;
  color: #666;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.preview-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.conv-actions {
  flex-shrink: 0;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-content {
  background: white;
  border-radius: 16px;
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.modal-large {
  max-width: 600px;
}

.modal-small {
  max-width: 400px;
}

.modal-header {
  padding: 20px 24px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.modal-close {
  background: none;
  border: none;
  font-size: 24px;
  color: #999;
  cursor: pointer;
  line-height: 1;
  padding: 0;
  transition: color 0.3s;
}

.modal-close:hover {
  color: #333;
}

.modal-body {
  padding: 24px;
  overflow-y: auto;
}

.bottle-preview {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 20px;
}

.preview-label {
  font-size: 13px;
  color: #888;
  margin-bottom: 8px;
}

.preview-content {
  font-size: 14px;
  color: #333;
  line-height: 1.6;
  white-space: pre-wrap;
}

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid #eee;
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.delete-confirm-body {
  text-align: center;
  padding: 24px;
}

.confirm-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.modal-chat {
  padding: 0;
}

.modal-chat-content {
  max-width: 500px;
  height: 80vh;
  max-height: 600px;
}

.chat-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-bottom: none;
}

.chat-header .chat-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-avatar {
  font-size: 28px;
}

.chat-username {
  font-size: 16px;
  font-weight: 600;
  color: white;
}

.chat-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-actions .modal-close {
  color: rgba(255, 255, 255, 0.8);
}

.chat-actions .modal-close:hover {
  color: white;
}

.chat-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  background: #f5f5f5;
}

.bottle-origin {
  background: linear-gradient(135deg, #fff9e6 0%, #fff3cd 100%);
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;
}

.origin-label {
  font-size: 13px;
  color: #888;
  margin-bottom: 8px;
}

.origin-content {
  font-size: 14px;
  color: #333;
  line-height: 1.6;
}

.messages-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message-bubble {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.message-bubble.me {
  flex-direction: row-reverse;
}

.message-bubble .msg-avatar {
  font-size: 24px;
  flex-shrink: 0;
}

.message-bubble .msg-wrapper {
  max-width: 70%;
}

.message-bubble .msg-username {
  font-size: 12px;
  color: #888;
  margin-bottom: 4px;
}

.message-bubble.me .msg-username {
  text-align: right;
}

.message-bubble .msg-text {
  padding: 12px 16px;
  border-radius: 18px;
  font-size: 14px;
  line-height: 1.5;
  word-break: break-word;
}

.message-bubble.other .msg-text {
  background: white;
  border-bottom-left-radius: 4px;
  color: #333;
}

.message-bubble.me .msg-text {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-bottom-right-radius: 4px;
  color: white;
}

.message-bubble .msg-time {
  font-size: 11px;
  color: #999;
  margin-top: 4px;
}

.message-bubble.me .msg-time {
  text-align: right;
}

.chat-footer {
  padding: 12px 16px;
  border-top: 1px solid #eee;
  display: flex;
  gap: 12px;
  align-items: flex-end;
  background: white;
}

.footer {
  text-align: center;
  padding: 24px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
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

  .stats-row {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .content-grid {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .user-info {
    width: 100%;
    justify-content: space-between;
  }

  .modal-content {
    border-radius: 12px;
  }

  .modal-chat-content {
    height: 100vh;
    max-height: none;
    border-radius: 0;
  }
}
</style>
