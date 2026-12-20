<template>
  <div class="app-viewport">
    <div class="content-body">
      <HomeView v-show="activeTab === 'home'" @wallpaper-changed="updateWallpaper" />
      <ChatView v-if="activeTab === 'chat'" @switch-tab="activeTab = $event" />
      <div v-if="activeTab === 'desk'" class="tab-placeholder">
        <div class="ph-box">
          <div class="text-2xl mb-2">🪑</div>
          <div class="text-sm font-medium" style="color:#374151">小桌 Desk</div>
          <div class="text-xs mt-1" style="color:#9ca3af">便签与备忘录整理中...</div>
        </div>
      </div>
      <div v-if="activeTab === 'mind'" class="tab-placeholder">
        <div class="ph-box">
          <div class="text-2xl mb-2">🌊</div>
          <div class="text-sm font-medium" style="color:#374151">心境 Mind</div>
          <div class="text-xs mt-1" style="color:#9ca3af">Silvio 心绪流淌中...</div>
        </div>
      </div>
      <div v-if="activeTab === 'memory'" class="tab-placeholder">
        <div class="ph-box">
          <div class="text-2xl mb-2">✨</div>
          <div class="text-sm font-medium" style="color:#374151">记忆 Memory</div>
          <div class="text-xs mt-1" style="color:#9ca3af">属于小乖与哥哥的每一个瞬间</div>
        </div>
      </div>
    </div>

    <!-- 底部 Dock 仅在非聊天页展示 -->
    <nav v-if="activeTab !== 'chat'" class="dock-bar">
      <button v-for="tab in tabs" :key="tab.id"
        @click="activeTab = tab.id"
        :class="['dock-btn', activeTab === tab.id ? 'active' : '']">
        <component :is="tab.icon" />
        <span class="dock-label">{{ tab.name }}</span>
      </button>
    </nav>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, h } from 'vue';
import HomeView from './Home.vue';
import ChatView from './Chat.vue';

const activeTab = ref<'home' | 'chat' | 'desk' | 'mind' | 'memory'>('chat');
const customWallpaper = ref('');

function loadSavedWallpaper() {
  const savedBg = localStorage.getItem('1212_custom_wallpaper');
  if (savedBg) customWallpaper.value = savedBg;
  else customWallpaper.value = '';
}
function updateWallpaper(url: string) {
  customWallpaper.value = url;
}
function onCustomEvent(e: any) {
  customWallpaper.value = e.detail || '';
}
onMounted(() => {
  loadSavedWallpaper();
  window.addEventListener('wallpaper-changed', onCustomEvent);
});
onUnmounted(() => {
  window.removeEventListener('wallpaper-changed', onCustomEvent);
});

const IconHeart = { render: () => h('svg', { class: 'dock-icon', fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [ h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.8', d: 'M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z' }) ]) };
const IconChat = { render: () => h('svg', { class: 'dock-icon', fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [ h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.8', d: 'M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z' }) ]) };
const IconDesk = { render: () => h('svg', { class: 'dock-icon', fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [ h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.8', d: 'M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10' }) ]) };
const IconMind = { render: () => h('svg', { class: 'dock-icon', fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [ h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.8', d: 'M13 10V3L4 14h7v7l9-11h-7z' }) ]) };
const IconMemory = { render: () => h('svg', { class: 'dock-icon', fill: 'none', viewBox: '0 0 24 24', stroke: 'currentColor' }, [ h('path', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-width': '1.8', d: 'M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z' }) ]) };

const tabs = [
  { id: 'home' as const, name: 'Home', icon: IconHeart },
  { id: 'chat' as const, name: 'Chat', icon: IconChat },
  { id: 'desk' as const, name: 'Desk', icon: IconDesk },
  { id: 'mind' as const, name: 'Mind', icon: IconMind },
  { id: 'memory' as const, name: 'Memory', icon: IconMemory },
];
</script>

<style scoped>
.app-viewport {
  width: 100vw;
  height: 100vh;
  height: 100dvh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  overscroll-behavior: none;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", sans-serif;
  color: #1a1a1a;
  background: #ffffff;
}

.content-body {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.tab-placeholder {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}
.ph-box { text-align: center; padding: 24px; }

.dock-bar {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-around;
  background: #ffffff;
  border-top: 0.5px solid #f0f0f0;
  padding: 4px 8px;
  padding-bottom: max(6px, env(safe-area-inset-bottom));
}

.dock-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 4px 12px;
  border-radius: 10px;
  color: #9ca3af;
  font-size: 10px;
  font-weight: 500;
  transition: color 0.2s;
}
.dock-btn.active { color: #111827; }
.dock-btn:active { transform: scale(0.93); }
.dock-icon { width: 22px; height: 22px; }
.dock-label { letter-spacing: 0.01em; }
</style>
