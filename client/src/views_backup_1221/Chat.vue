<template>
  <div class="chat-viewport-root" :class="{ 'has-wallpaper': !!customWallpaper }">
    <!-- 自定义壁纸层 -->
    <div v-if="customWallpaper" class="chat-wallpaper-bg" :style="{ backgroundImage: 'url(' + customWallpaper + ')' }"></div>
    <div v-if="customWallpaper" class="chat-wallpaper-overlay" :style="{ opacity: themeConfig.overlayOpacity }"></div>
    <!-- 顶栏 -->
    <header class="chat-header">
      <div class="top-left">
        <button class="icon-btn" @click="$emit('switch-tab', 'home')">
          <svg class="w-5 h-5 text-neutral-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>
      </div>

      <div class="top-center">
        <span class="chat-title">Silvio</span>
      </div>

      <div class="top-right">
        <!-- 壁纸与透明度设置按钮 -->
        <button class="icon-btn" @click="showThemeModal = true" title="外观与壁纸设置">
          <svg class="w-5 h-5 text-neutral-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21a4 4 0 01-4-4 5 5 0 015-5 4 4 0 014 4 5 5 0 01-5 5zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
          </svg>
        </button>
        <button class="icon-btn" @click="createNewConversation" title="新建对话">
          <svg class="w-5 h-5 text-neutral-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
          </svg>
        </button>
        <button class="icon-btn" @click="$router.push('/settings')">
          <svg class="w-5 h-5 text-neutral-700" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 5v.01M12 12v.01M12 19v.01M12 6a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2z" />
          </svg>
        </button>
      </div>
    </header>

    <!-- 调试状态栏 -->
    <div style="background:#ff6b6b;color:white;text-align:center;padding:4px 8px;font-size:11px;z-index:999;">{{ debugInfo }}</div>

    <!-- 消息列表区 -->
    <main ref="chatContainer" class="chat-messages">
      <!-- 初始空状态 -->
      <div v-if="messages.length === 0" class="empty-state">
        <div class="empty-greeting">
          <div class="text-2xl font-serif text-neutral-800 mb-2">Good evening, 小乖</div>
          <div class="text-xs text-neutral-400">Silvio 正在身边陪着你</div>
        </div>
      </div>

      <!-- 消息列表 -->
      <div
        v-for="msg in messages"
        :key="msg.id"
        :class="['msg-row', msg.role === 'user' ? 'row-user' : 'row-assistant']"
      >
        <div v-if="msg.role === 'assistant'" class="assistant-content-wrap">
          <div class="avatar-col">
            <img v-if="silvioAvatar" :src="silvioAvatar" class="avatar-img" />
            <div v-else class="avatar-fallback">S</div>
          </div>
          <div class="claude-card-bubble">
            <div class="text-content">{{ msg.content }}</div>
            <span v-if="msg.isStreaming" class="pulse-dot"></span>
            <div v-if="msg.isInterrupted" class="interrupted-flag">[温存被打断]</div>
          </div>
        </div>

        <div v-if="msg.role === 'user'" class="user-content-wrap">
          <div class="user-bubble">
            <div class="text-content">{{ msg.content }}</div>
          </div>
          <div class="avatar-col">
            <img v-if="userAvatar" :src="userAvatar" class="avatar-img" />
            <div v-else class="avatar-fallback user-bg">乖</div>
          </div>
        </div>
      </div>
    </main>

    <!-- 底部输入框区 -->
    <footer class="chat-footer">
      <div class="claude-input-card">
        <!-- 核心改变：采用 contenteditable 彻底消灭 iOS 表单辅助栏 (^ v ✓) -->
        <div
          ref="editableRef"
          class="claude-editable"
          contenteditable="true"
          role="textbox"
          aria-multiline="true"
          :data-placeholder="hasContent ? '' : 'Press to speak...'"
          @input="handleInput"
          @keydown="handleKeyDown"
        ></div>
        
        <div class="claude-input-actions">
          <div class="actions-left">
            <button class="action-btn" title="添加附件">
              <svg class="w-4 h-4 text-neutral-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
              </svg>
            </button>
            <div class="model-tag">
              <span>Opus 4.6</span>
            </div>
          </div>

          <div class="actions-right">
            <button class="action-btn" title="语音">
              <svg class="w-4 h-4 text-neutral-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
              </svg>
            </button>
            <button
              @click="sendMessage"
              :disabled="!hasContent || isStreaming"
              :class="['send-btn', hasContent && !isStreaming ? 'send-btn-active' : '']"
              title="发送"
            >
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M5 12h14M12 5l7 7-7 7" />
              </svg>
            </button>
          </div>
        </div>
      </div>
    </footer>
    <!-- 外观与壁纸调节弹窗 -->
    <div v-if="showThemeModal" class="theme-modal-mask" @click.self="showThemeModal = false">
      <div class="theme-modal-sheet">
        <div class="theme-modal-header">
          <div class="flex items-center gap-2">
            <span class="text-base">🎨</span>
            <h3 class="theme-modal-title">专属气泡与壁纸调节</h3>
          </div>
          <button class="modal-close-btn" @click="showThemeModal = false">✕</button>
        </div>

        <div class="theme-modal-content">
          <!-- 快捷操作区 -->
          <div class="flex items-center justify-between gap-2 p-2 bg-neutral-50 rounded-xl border border-neutral-100">
            <button class="quick-btn" @click="applyPreset('pure')">
              💧 一键全透水润
            </button>
            <button class="quick-btn" @click="applyPreset('default')">
              🔄 恢复默认
            </button>
          </div>

          <!-- 壁纸操作 -->
          <div class="setting-group">
            <div class="flex justify-between items-center mb-1">
              <label class="setting-label mb-0">专属背景壁纸</label>
              <button v-if="customWallpaper" class="text-xs text-rose-500 font-medium" @click="resetWallpaper">清除壁纸</button>
            </div>
            <div class="setting-row">
              <label class="theme-btn theme-btn-primary cursor-pointer flex-1 text-center">
                <span>📷 上传本地壁纸</span>
                <input type="file" accept="image/*" class="hidden" @change="handleWallpaperUpload" />
              </label>
            </div>
          </div>

          <!-- 壁纸遮罩微调 -->
          <div v-if="customWallpaper" class="setting-group">
            <div class="flex justify-between items-center mb-1">
              <label class="setting-label mb-0">壁纸遮罩 (防花眼)</label>
              <span class="text-xs font-mono text-neutral-500">{{ Math.round(themeConfig.overlayOpacity * 100) }}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="0.8"
              step="0.02"
              v-model.number="themeConfig.overlayOpacity"
              @input="saveThemeSettings"
              class="w-full accent-neutral-800"
            />
          </div>

          <!-- 1. 气泡底色透明度 -->
          <div class="setting-group">
            <div class="flex justify-between items-center mb-1">
              <label class="setting-label mb-0">气泡底色透明度</label>
              <span class="text-xs font-mono text-neutral-500">{{ Math.round(themeConfig.bubbleOpacity * 100) }}%</span>
            </div>
            <input
              type="range"
              min="0.05"
              max="1"
              step="0.02"
              v-model.number="themeConfig.bubbleOpacity"
              @input="saveThemeSettings"
              class="w-full accent-neutral-800"
            />
            <div class="flex justify-between text-[10px] text-neutral-400 mt-0.5">
              <span>水灵全透 (5%)</span>
              <span>纯白实色 (100%)</span>
            </div>
          </div>

          <!-- 2. 磨砂模糊度 -->
          <div class="setting-group">
            <div class="flex justify-between items-center mb-1">
              <label class="setting-label mb-0">磨砂模糊度 (Blur)</label>
              <span class="text-xs font-mono text-neutral-500">{{ themeConfig.blur }}px</span>
            </div>
            <input
              type="range"
              min="0"
              max="35"
              step="1"
              v-model.number="themeConfig.blur"
              @input="saveThemeSettings"
              class="w-full accent-neutral-800"
            />
            <div class="flex justify-between text-[10px] text-neutral-400 mt-0.5">
              <span>清透无雾 (0px)</span>
              <span>浓郁毛玻璃 (35px)</span>
            </div>
          </div>

          <!-- 3. 白边反光透明度 -->
          <div class="setting-group">
            <div class="flex justify-between items-center mb-1">
              <label class="setting-label mb-0">反光白边透明度</label>
              <span class="text-xs font-mono text-neutral-500">{{ Math.round(themeConfig.borderOpacity * 100) }}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              v-model.number="themeConfig.borderOpacity"
              @input="saveThemeSettings"
              class="w-full accent-neutral-800"
            />
          </div>

          <!-- 4. 白边粗细 -->
          <div class="setting-group">
            <div class="flex justify-between items-center mb-1">
              <label class="setting-label mb-0">反光白边粗细</label>
              <span class="text-xs font-mono text-neutral-500">{{ themeConfig.borderWidth }}px</span>
            </div>
            <input
              type="range"
              min="0"
              max="3"
              step="0.5"
              v-model.number="themeConfig.borderWidth"
              @input="saveThemeSettings"
              class="w-full accent-neutral-800"
            />
          </div>

          <!-- 5. 色彩饱和度 -->
          <div class="setting-group">
            <div class="flex justify-between items-center mb-1">
              <label class="setting-label mb-0">色彩饱和度 (Saturate)</label>
              <span class="text-xs font-mono text-neutral-500">{{ themeConfig.saturate }}%</span>
            </div>
            <input
              type="range"
              min="100"
              max="260"
              step="5"
              v-model.number="themeConfig.saturate"
              @input="saveThemeSettings"
              class="w-full accent-neutral-800"
            />
            <div class="flex justify-between text-[10px] text-neutral-400 mt-0.5">
              <span>自然原色 (100%)</span>
              <span>晶莹剔透鲜亮 (260%)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick } from 'vue';
import { compressImage } from '../utils/compress';
import { useRouter } from 'vue-router';

defineEmits(['switch-tab']);
const router = useRouter();

const userAvatar = ref(localStorage.getItem('1212_user_avatar') || '');
const silvioAvatar = ref(localStorage.getItem('1212_silvio_avatar') || '');

// 专属气泡与壁纸调节体系
const showThemeModal = ref(false);
const customWallpaper = ref(localStorage.getItem('1212_custom_wallpaper') || '');

const defaultThemeConfig = {
  bubbleOpacity: 0.85,
  blur: 16,
  borderOpacity: 0.6,
  borderWidth: 1,
  saturate: 160,
  overlayOpacity: 0.15,
};

const savedConfigStr = localStorage.getItem('1212_theme_config');
const themeConfig = ref(savedConfigStr ? { ...defaultThemeConfig, ...JSON.parse(savedConfigStr) } : { ...defaultThemeConfig });

function applyThemeStyles() {
  const root = document.documentElement;
  root.style.setProperty('--chat-bubble-opacity', String(themeConfig.value.bubbleOpacity));
  root.style.setProperty('--chat-bubble-blur', `${themeConfig.value.blur}px`);
  root.style.setProperty('--chat-bubble-border-opacity', String(themeConfig.value.borderOpacity));
  root.style.setProperty('--chat-bubble-border-width', `${themeConfig.value.borderWidth}px`);
  root.style.setProperty('--chat-bubble-saturate', `${themeConfig.value.saturate}%`);
  root.style.setProperty('--chat-overlay-opacity', String(themeConfig.value.overlayOpacity));
}

function saveThemeSettings() {
  localStorage.setItem('1212_theme_config', JSON.stringify(themeConfig.value));
  applyThemeStyles();
}

function applyPreset(preset: 'pure' | 'default') {
  if (preset === 'pure') {
    themeConfig.value = {
      bubbleOpacity: 0.22,
      blur: 20,
      borderOpacity: 0.85,
      borderWidth: 1.2,
      saturate: 210,
      overlayOpacity: 0.08,
    };
  } else {
    themeConfig.value = { ...defaultThemeConfig };
  }
  saveThemeSettings();
}

async function handleWallpaperUpload(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  try {
    const dataUrl = await compressImage(file, 1920, 0.85);
    try {
      localStorage.setItem('1212_custom_wallpaper', dataUrl);
    } catch (err) {
      console.warn('Failed to save wallpaper to localStorage', err);
    }
    customWallpaper.value = dataUrl;
    window.dispatchEvent(new CustomEvent('wallpaper-changed', { detail: dataUrl }));
  } catch (err) {
    alert('壁纸图片处理失败，请重试～');
  }
}

function resetWallpaper() {
  localStorage.removeItem('1212_custom_wallpaper');
  customWallpaper.value = '';
  window.dispatchEvent(new CustomEvent('wallpaper-changed', { detail: '' }));
}

function onWallpaperChanged(e: any) {
  customWallpaper.value = e.detail || '';
}


function onAvatarChanged(e: any) {
  if (e.detail?.role === 'user') {
    userAvatar.value = e.detail.url;
  } else if (e.detail?.role === 'silvio') {
    silvioAvatar.value = e.detail.url;
  }
}

const chatContainer = ref<HTMLElement | null>(null);
const editableRef = ref<HTMLDivElement | null>(null);
const messages = ref<any[]>([]);
const hasContent = ref(false);
const isStreaming = ref(false);
const debugInfo = ref('初始化中...');
const conversationId = ref('');

const API_BASE = 'http://47.116.61.48';
function authHeaders() { return { 'Authorization': 'Bearer ' + (localStorage.getItem('token') || ''), 'Content-Type': 'application/json' }; }
let ws: WebSocket | null = null;
let currentAssistantMsg: any = null;

// 动态视口高度，精准贴合 iOS 键盘
const viewportHeight = ref(window.visualViewport ? window.visualViewport.height : window.innerHeight);

const isKeyboardOpen = ref(false);
function updateViewport() {
  if (window.visualViewport) {
    viewportHeight.value = window.visualViewport.height;
    isKeyboardOpen.value = window.visualViewport.height < window.innerHeight * 0.85;
    window.scrollTo(0, 0);
  } else {
    viewportHeight.value = window.innerHeight;
    isKeyboardOpen.value = false;
  }
  scrollToBottom();
}

onMounted(() => {
  // 彻底锁死 iOS 整页弹性晃动，同时保留消息区顺滑滚动
  let touchStartY = 0;
  document.body.addEventListener('touchstart', (e: TouchEvent) => {
    if (e.touches.length > 0) {
      touchStartY = e.touches[0].clientY;
    }
  }, { passive: true });

  document.body.addEventListener('touchmove', (e: TouchEvent) => {
    const target = e.target as HTMLElement;
    const scrollContainer = target.closest('.chat-messages') as HTMLElement;
    const modalSheet = target.closest('.theme-modal-sheet') as HTMLElement;

    if (!scrollContainer && !modalSheet) {
      e.preventDefault();
      return;
    }

    if (scrollContainer) {
      const currentY = e.touches[0].clientY;
      const isAtTop = scrollContainer.scrollTop <= 0;
      const isAtBottom = scrollContainer.scrollTop + scrollContainer.clientHeight >= scrollContainer.scrollHeight - 1;
      const isScrollingDown = currentY > touchStartY;
      const isScrollingUp = currentY < touchStartY;

      if (scrollContainer.scrollHeight <= scrollContainer.clientHeight + 2) {
        e.preventDefault();
        return;
      }

      if ((isAtTop && isScrollingDown) || (isAtBottom && isScrollingUp)) {
        e.preventDefault();
      }
    }
  }, { passive: false });
  userAvatar.value = localStorage.getItem('1212_user_avatar') || '';
  silvioAvatar.value = localStorage.getItem('1212_silvio_avatar') || '';
  customWallpaper.value = localStorage.getItem('1212_custom_wallpaper') || '';
  bubbleOpacity.value = Number(localStorage.getItem('1212_bubble_opacity')) || 0.85;
  overlayOpacity.value = Number(localStorage.getItem('1212_overlay_opacity')) || 0.15;
  applyThemeStyles();

  window.addEventListener('avatar-changed', onAvatarChanged);
  window.addEventListener('wallpaper-changed', onWallpaperChanged);

  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', updateViewport);
    window.visualViewport.addEventListener('scroll', updateViewport);
  } else {
    window.addEventListener('resize', updateViewport);
  }

  initChat();
});

onUnmounted(() => {
  window.removeEventListener('avatar-changed', onAvatarChanged);
  window.removeEventListener('wallpaper-changed', onWallpaperChanged);
  if (window.visualViewport) {
    window.visualViewport.removeEventListener('resize', updateViewport);
    window.visualViewport.removeEventListener('scroll', updateViewport);
  } else {
    window.removeEventListener('resize', updateViewport);
  }
  if (ws) ws.close();
});

async function initChat() {
  try {
    const res = await fetch(API_BASE + '/api/conversations', { headers: authHeaders() });
    if (res.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
      return;
    }
    const convs = await res.json();
    if (convs && convs.length > 0) {
      conversationId.value = convs[0].id;
      await loadMessages(convs[0].id);
    } else {
      await createNewConversation();
    }
  } catch (err) {
    console.error('初始化聊天失败:', err);
  }
  connectWebSocket();
}

async function loadMessages(cid: string) {
  try {
    const res = await fetch(API_BASE + `/api/conversations/${cid}/messages`, { headers: authHeaders() });
    messages.value = await res.json();
    scrollToBottom();
  } catch (err) {
    console.error('加载历史消息失败:', err);
  }
}

async function createNewConversation() {
  try {
    const res = await fetch(API_BASE + '/api/conversations', {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({ title: '新对话' })
    });
    const conv = await res.json();
    conversationId.value = conv.id;
    messages.value = [];
  } catch (err) {
    console.error('新建会话失败:', err);
  }
}

function connectWebSocket() {
  const token = localStorage.getItem('token');
  debugInfo.value = 'token: ' + (token ? token.substring(0,20) + '...' : 'NULL!!');
  
  const wsUrl = 'ws://47.116.61.48/ws/chat';
  try {
    ws = new WebSocket(wsUrl);
  } catch(e: any) {
    debugInfo.value = 'WS创建失败: ' + e.message;
    return;
  }

  ws.onopen = () => {
    debugInfo.value = 'WS已连接,发送认证...';
    if (token) {
      ws!.send(JSON.stringify({ type: 'auth', token }));
    } else {
      debugInfo.value = 'WS连接了但没有token!';
    }
  };

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      if (data.type === 'authenticated') {
        debugInfo.value = '✅ WS认证成功! userId=' + data.userId;
      } else if (data.type === 'stream_start') {
        currentAssistantMsg = {
          id: data.messageId || 'temp-' + Date.now(),
          role: 'assistant',
          content: '',
          isStreaming: true,
        };
        messages.value.push(currentAssistantMsg);
        scrollToBottom();
      } else if (data.type === 'stream_chunk') {
        if (!currentAssistantMsg) {
          currentAssistantMsg = {
            id: 'temp-' + Date.now(),
            role: 'assistant',
            content: '',
            isStreaming: true,
          };
          messages.value.push(currentAssistantMsg);
        }
        currentAssistantMsg.content += data.delta;
        scrollToBottom();
      } else if (data.type === 'stream_interrupted' || data.type === 'interrupted') {
        if (currentAssistantMsg) {
          currentAssistantMsg.isStreaming = false;
          currentAssistantMsg.isInterrupted = true;
        }
        isStreaming.value = false;
        currentAssistantMsg = null;
      } else if (data.type === 'stream_end') {
        if (currentAssistantMsg) {
          currentAssistantMsg.isStreaming = false;
        }
        isStreaming.value = false;
        currentAssistantMsg = null;
      } else if (data.type === 'error') {
        debugInfo.value = '❌ 错误: ' + data.message;
        console.error('WS error:', data.message);
        if (data.message && data.message.includes('Token')) {
          localStorage.removeItem('token');
          window.location.href = '/login';
          return;
        }
        isStreaming.value = false;
        currentAssistantMsg = null;
      }
    } catch (e) {
      console.error('解析 WS 消息失败:', e);
    }
  };

  ws.onerror = (e) => { console.error('WebSocket 出错:', e); debugInfo.value = '❌ WS出错'; };
  ws.onclose = (ev) => {
    debugInfo.value = '⚠️ WS断开 code=' + ev.code + ' 3秒后重连...';
    setTimeout(connectWebSocket, 3000);
  };
}

function handleInput() {
  if (!editableRef.value) return;
  const text = editableRef.value.innerText || '';
  hasContent.value = text.trim().length > 0;
}

function handleKeyDown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

function sendMessage() {
  if (!editableRef.value || isStreaming.value) return;
  const t = editableRef.value.innerText.trim();
  if (!t) return;

  messages.value.push({
    id: 'user-' + Date.now(),
    role: 'user',
    content: t,
  });

  editableRef.value.innerText = '';
  hasContent.value = false;

  isStreaming.value = true;
  currentAssistantMsg = null;
  scrollToBottom();

  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({
      type: 'send_message',
      conversationId: conversationId.value,
      content: t
    }));
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight;
    }
  });
}
</script>

<style scoped>
.chat-viewport-root {
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  width: 100vw;
  height: 100%;
  overflow: hidden;
  overscroll-behavior: none;
  -webkit-overscroll-behavior: none;
  background: transparent !important;
}
.chat-header {
  flex-shrink: 0;
  height: calc(48px + env(safe-area-inset-top));
  padding-top: env(safe-area-inset-top);
  padding-left: 16px;
  padding-right: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: transparent !important;
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
  border: none !important;
  border-bottom: none !important;
  box-shadow: none !important;
  position: relative;
  z-index: 10;
}







/* 顶栏 */


.top-left, .top-right {
  display: flex;
  align-items: center;
  gap: 6px;
}

.chat-title {
  font-size: 16px;
  font-weight: 600;
  font-family: Georgia, serif;
  color: #1f2328;
}

.icon-btn {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
}
.icon-btn:active {
  background: #f3f4f6;
}

/* 消息列表 */
.chat-messages {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;
  padding: 16px 16px 20px 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: transparent !important;
  position: relative;
  z-index: 5;
}

.empty-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}
.empty-greeting {
  text-align: center;
}

.msg-row {
  display: flex;
  width: 100%;
}
.row-assistant {
  justify-content: flex-start;
}
.row-user {
  justify-content: flex-end;
}

.assistant-content-wrap {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  max-width: 88%;
}

.user-content-wrap {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  max-width: 88%;
}

.avatar-col {
  flex-shrink: 0;
  margin-top: 2px;
}
.avatar-img {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
}
.avatar-fallback {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #111827;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 600;
}
.user-bg {
  background: #e2e8f0;
  color: #475569;
}

/* 气泡 */
.claude-card-bubble {
  background: #f4f4f5;
  color: #18181b;
  border-radius: 18px;
  padding: 12px 16px;
  font-size: 14.5px;
  line-height: 1.6;
  border: 1px solid #eaeaea;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02);
  word-break: break-word;
  white-space: pre-wrap;
}

.user-bubble {
  background: #f4f4f5;
  color: #18181b;
  border-radius: 18px;
  padding: 10px 15px;
  font-size: 14.5px;
  line-height: 1.5;
  border: 1px solid #eaeaea;
  word-break: break-word;
  white-space: pre-wrap;
}

.pulse-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  background: #a1a1aa;
  border-radius: 50%;
  margin-left: 6px;
  animation: pulse 1s infinite;
}
@keyframes pulse {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 1; }
}

.interrupted-flag {
  font-size: 10px;
  color: #a1a1aa;
  margin-top: 4px;
  font-style: italic;
}

/* 底栏 */




/* 富文本编辑框样式，外观和之前一模一样，但不会唤醒苹果辅助条 */


.claude-editable:empty::before {
  content: attr(data-placeholder);
  color: #a1a1aa;
  pointer-events: none;
}

.claude-input-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.actions-left, .actions-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.action-btn {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: transparent;
}
.action-btn:active {
  background: #e4e4e7;
}

.model-tag {
  background: #ffffff;
  border: 1px solid #e4e4e7;
  border-radius: 8px;
  padding: 3px 8px;
  font-size: 11px;
  font-weight: 500;
  color: #52525b;
}

.send-btn {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e4e4e7;
  color: #a1a1aa;
  transition: all 0.2s;
}

.send-btn-active {
  background: #18181b;
  color: #ffffff;
}
.send-btn:active {
  transform: scale(0.92);
}

/* 壁纸背景层 */
.chat-wallpaper-bg {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  width: 100vw;
  height: 100vh;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  z-index: 0;
  pointer-events: none;
}

.chat-wallpaper-overlay {
  display: none !important;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  width: 100vw;
  height: 100vh;
  background: #ffffff;
  z-index: 1;
  pointer-events: none;
  transition: opacity 0.2s ease;
}

/* 当有壁纸时，主界面元素提升 z-index 并半透明磨砂 */
.has-wallpaper 

.has-wallpaper .chat-messages {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;
  padding: 16px 16px 20px 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: transparent !important;
  position: relative;
  z-index: 5;
}

.has-wallpaper 

.has-wallpaper .claude-card-bubble {
  background: rgba(255, 255, 255, var(--chat-bubble-opacity, 0.85)) !important;
  backdrop-filter: blur(var(--chat-bubble-blur, 16px)) saturate(var(--chat-bubble-saturate, 160%));
  -webkit-backdrop-filter: blur(var(--chat-bubble-blur, 16px)) saturate(var(--chat-bubble-saturate, 160%));
  border: var(--chat-bubble-border-width, 1px) solid rgba(255, 255, 255, var(--chat-bubble-border-opacity, 0.6)) !important;
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.05) !important;
}

.has-wallpaper .user-bubble {
  background: rgba(255, 255, 255, var(--chat-bubble-opacity, 0.85)) !important;
  backdrop-filter: blur(var(--chat-bubble-blur, 16px)) saturate(var(--chat-bubble-saturate, 160%));
  -webkit-backdrop-filter: blur(var(--chat-bubble-blur, 16px)) saturate(var(--chat-bubble-saturate, 160%));
  border: var(--chat-bubble-border-width, 1px) solid rgba(255, 255, 255, var(--chat-bubble-border-opacity, 0.6)) !important;
  box-shadow: 0 4px 18px rgba(0, 0, 0, 0.05) !important;
}

.has-wallpaper 

/* 外观调节模态弹窗 */
.theme-modal-mask {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(4px);
  -webkit-backdrop-filter: blur(4px);
  z-index: 100;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  animation: fadeIn 0.2s ease;
}

.theme-modal-sheet {
  width: 100%;
  max-width: 500px;
  background: #ffffff;
  border-radius: 24px 24px 0 0;
  padding: 20px 20px max(24px, env(safe-area-inset-bottom)) 20px;
  box-shadow: 0 -8px 32px rgba(0, 0, 0, 0.12);
  animation: slideUp 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}

.theme-modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.theme-modal-title {
  font-size: 16px;
  font-weight: 600;
  color: #18181b;
}

.modal-close-btn {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #f4f4f5;
  color: #71717a;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}
.modal-close-btn:active {
  background: #e4e4e7;
}


.quick-btn {
  flex: 1;
  padding: 8px 10px;
  background: #ffffff;
  border: 1px solid #e4e4e7;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 500;
  color: #27272a;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
  transition: all 0.15s;
}
.quick-btn:active {
  transform: scale(0.96);
  background: #f4f4f5;
}

.theme-modal-sheet {
  max-height: 82vh;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}

.theme-modal-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.setting-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.setting-label {
  font-size: 13px;
  font-weight: 500;
  color: #3f3f46;
}

.setting-row {
  display: flex;
  gap: 10px;
  align-items: center;
}

.theme-btn {
  padding: 8px 16px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: all 0.2s;
}

.theme-btn-primary {
  background: #18181b;
  color: #ffffff;
}
.theme-btn-primary:active {
  transform: scale(0.97);
}

.theme-btn-danger {
  background: #fee2e2;
  color: #dc2626;
}
.theme-btn-danger:active {
  background: #fecaca;
  transform: scale(0.97);
}

.wallpaper-preview-box {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 6px;
  padding: 8px 12px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.wallpaper-thumb {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  object-fit: cover;
  border: 1px solid #cbd5e1;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from { transform: translateY(100%); }
  to { transform: translateY(0); }
}

.chat-footer {
  flex-shrink: 0;
  padding: 8px 14px;
  padding-bottom: max(14px, env(safe-area-inset-bottom));
  background: transparent !important;
  border-top: none !important;
  position: relative;
  z-index: 10;
}

.claude-input-card {
  background: rgba(255, 255, 255, var(--chat-bubble-opacity, 0.85)) !important;
  backdrop-filter: blur(var(--chat-bubble-blur, 16px)) saturate(var(--chat-bubble-saturate, 160%));
  -webkit-backdrop-filter: blur(var(--chat-bubble-blur, 16px)) saturate(var(--chat-bubble-saturate, 160%));
  border: var(--chat-bubble-border-width, 1px) solid rgba(255, 255, 255, var(--chat-bubble-border-opacity, 0.6)) !important;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.08) !important;
  border-radius: 24px;
  padding: 12px 16px 10px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.claude-editable {
  width: 100%;
  min-height: 26px;
  max-height: 140px;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  background: transparent;
  border: none;
  outline: none;
  font-size: 15.5px;
  line-height: 1.45;
  color: #18181b;
  word-break: break-word;
  user-select: text;
  -webkit-user-select: text;
}
</style>
