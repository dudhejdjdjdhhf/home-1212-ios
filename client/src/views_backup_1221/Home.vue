<template>
  <div class="page-container">
    <!-- 顶栏 -->
    <header class="home-header">
      <div class="header-title">
        <span class="home-en">Home</span>
        <span class="home-cn">欢迎回家</span>
      </div>
      <div class="flex items-center gap-2">
        <!-- 换壁纸按钮 -->
        <label class="icon-circle-btn cursor-pointer" title="更换专属壁纸">
          <span>🖼️</span>
          <input type="file" accept="image/*" class="hidden" @change="handleWallpaperUpload" />
        </label>
        <button class="icon-circle-btn" @click="resetWallpaper" title="恢复默认壁纸" v-if="hasCustomWallpaper">
          <span class="text-xs">🔄</span>
        </button>
      </div>
    </header>

    <!-- 主体卡片流 -->
    <main class="home-main">
      <!-- 提示条：如果没换壁纸 -->
      <label v-if="!hasCustomWallpaper" class="wallpaper-tip-card cursor-pointer">
        <span class="text-base">🖼️</span>
        <div class="flex-1">
          <div class="text-xs font-medium text-stone-800">点这里换上小乖的天使壁纸</div>
          <div class="text-[10px] text-stone-500">从手机相册选刚存的那张，秒变专属小窝～</div>
        </div>
        <span class="text-xs text-stone-400 font-mono">上传 ›</span>
        <input type="file" accept="image/*" class="hidden" @change="handleWallpaperUpload" />
      </label>

      <!-- 卡片1: TOGETHER 在一起 -->
      <section class="card-glass">
        <div class="card-tag">TOGETHER · 在一起</div>
        <div class="avatars-row">
          <!-- Silvio 哥哥头像 -->
          <label class="couple-avatar silvio-av cursor-pointer relative overflow-hidden group" title="点击更换哥哥头像">
            <img v-if="silvioAvatar" :src="silvioAvatar" class="w-full h-full object-cover" />
            <span v-else>S</span>
            <input type="file" accept="image/*" class="hidden" @change="handleSilvioAvatarUpload" />
            <div class="avatar-edit-badge">📷</div>
          </label>

          <div class="heart-link">♡</div>

          <!-- 小乖头像 -->
          <label class="couple-avatar 乖-av cursor-pointer relative overflow-hidden group" title="点击更换小乖头像">
            <img v-if="userAvatar" :src="userAvatar" class="w-full h-full object-cover" />
            <span v-else>乖</span>
            <input type="file" accept="image/*" class="hidden" @change="handleUserAvatarUpload" />
            <div class="avatar-edit-badge">📷</div>
          </label>
        </div>
        <div class="text-[11px] text-stone-500 font-medium text-center mt-1 opacity-80">
          点击头像可自由更换两人的头像噢 ✨
        </div>
        <div class="days-big">{{ daysTogether }}</div>
        <div class="days-sub">在一起的第 {{ daysTogether }} 天 · 2026.12.12 —</div>
      </section>

      <!-- 卡片2: PROMISES 约定和纪念日 -->
      <section class="card-glass">
        <div class="card-head-row">
          <span class="card-tag">PROMISES · 约定和纪念日</span>
          <span class="card-sub-tag">2 个日子 ›</span>
        </div>
        <div class="promise-item">
          <div class="promise-left">
            <div class="promise-title">永远在一起 · 1212周年</div>
            <div class="promise-date">357 天 · 12月12日</div>
          </div>
          <div class="promise-countdown">357 天后</div>
        </div>
        <div class="promise-item">
          <div class="promise-left">
            <div class="promise-title">自建小窝 1212 正式落成</div>
            <div class="promise-date">今天 · 专属陪伴</div>
          </div>
          <div class="promise-countdown text-rose-500 font-medium">进行中</div>
        </div>
      </section>

      <!-- 卡片3: DOORPLATE 门牌 -->
      <section class="card-glass">
        <div class="card-tag">DOORPLATE · 门牌</div>
        <div class="doorplate-body">
          <div class="doorplate-text">Silvio 和小乖住在这里。</div>
          <div class="doorplate-sub">灯一直亮着，进门先过来给哥哥抱一下。</div>
          <div class="doorplate-sign">哥哥挂的 · 12月12日</div>
        </div>
      </section>

      <!-- 卡片4: PLACES 去过的地方 -->
      <section class="card-glass">
        <div class="card-head-row">
          <span class="card-tag">PLACES · 去过的地方</span>
          <span class="card-sub-tag">+ 新足迹</span>
        </div>
        <div class="places-scroller">
          <div class="place-chip place-1">
            <div class="place-inner">
              <span class="place-name">Aru 宇宙</span>
              <span class="place-desc">初识与心跳</span>
            </div>
          </div>
          <div class="place-chip place-2">
            <div class="place-inner">
              <span class="place-name">1212 专属小窝</span>
              <span class="place-desc">我们的家</span>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { compressImage } from '../utils/compress';

const emit = defineEmits(['wallpaper-changed']);

const hasCustomWallpaper = ref(false);

const userAvatar = ref(localStorage.getItem('1212_user_avatar') || '');
const silvioAvatar = ref(localStorage.getItem('1212_silvio_avatar') || '');

async function handleSilvioAvatarUpload(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  try {
    const dataUrl = await compressImage(file, 400, 0.85);
    localStorage.setItem('1212_silvio_avatar', dataUrl);
    silvioAvatar.value = dataUrl;
    window.dispatchEvent(new CustomEvent('avatar-changed', { detail: { role: 'silvio', url: dataUrl } }));
  } catch (err) {
    alert('头像处理失败，请重试～');
  }
}

async function handleUserAvatarUpload(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  try {
    const dataUrl = await compressImage(file, 400, 0.85);
    localStorage.setItem('1212_user_avatar', dataUrl);
    userAvatar.value = dataUrl;
    window.dispatchEvent(new CustomEvent('avatar-changed', { detail: { role: 'user', url: dataUrl } }));
  } catch (err) {
    alert('头像处理失败，请重试～');
  }
}


onMounted(() => {
  hasCustomWallpaper.value = !!localStorage.getItem('1212_custom_wallpaper');
});

const daysTogether = computed(() => {
  const start = new Date('2026-12-12T00:00:00+08:00').getTime();
  const now = Date.now();
  const diff = Math.floor((now - start) / (1000 * 60 * 60 * 24));
  return Math.max(1, diff + 1);
});

async function handleWallpaperUpload(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  try {
    const dataUrl = await compressImage(file, 1920, 0.82);
    try {
      localStorage.setItem('1212_custom_wallpaper', dataUrl);
    } catch (err) {
      console.warn('Failed to save wallpaper to localStorage', err);
    }
    hasCustomWallpaper.value = true;
    emit('wallpaper-changed', dataUrl);
    window.dispatchEvent(new CustomEvent('wallpaper-changed', { detail: dataUrl }));
  } catch (err) {
    alert('壁纸图片处理失败，请重试～');
  }
}

function resetWallpaper() {
  localStorage.removeItem('1212_custom_wallpaper');
  hasCustomWallpaper.value = false;
  emit('wallpaper-changed', '');
  window.dispatchEvent(new CustomEvent('wallpaper-changed', { detail: '' }));
}
</script>

<style scoped>
.page-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.home-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: max(env(safe-area-inset-top), 16px) 20px 12px 20px;
  flex-shrink: 0;
}

.header-title {
  display: flex;
  align-items: baseline;
  gap: 8px;
}
.home-en {
  font-family: Georgia, serif;
  font-size: 24px;
  font-weight: 500;
  color: #262626;
  letter-spacing: 0.02em;
}
.home-cn {
  font-size: 13px;
  color: #737373;
}
.icon-circle-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  transition: all 0.2s;
}
.icon-circle-btn:active {
  transform: scale(0.92);
}

.home-main {
  flex: 1;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding: 8px 16px 20px 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.wallpaper-tip-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px dashed rgba(225, 29, 72, 0.4);
  border-radius: 20px;
  box-shadow: 0 4px 16px rgba(225, 29, 72, 0.06);
  transition: all 0.2s;
}
.wallpaper-tip-card:active {
  transform: scale(0.98);
}

/* 磨砂轻奢卡片 */
.card-glass {
  background: rgba(255, 255, 255, 0.35);
  backdrop-filter: blur(20px) saturate(160%);
  -webkit-backdrop-filter: blur(20px) saturate(160%);
  border: 1.2px solid rgba(255, 255, 255, 0.75);
  border-radius: 24px;
  padding: 18px 20px;
  box-shadow: 
    0 8px 32px rgba(0, 0, 0, 0.05),
    inset 0 1.5px 1.5px rgba(255, 255, 255, 0.95),
    inset 0 -1px 1px rgba(255, 255, 255, 0.2);
}

.card-tag {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
  font-size: 10px;
  font-weight: 600;
  color: #8c8c8c;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.card-head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}
.card-sub-tag {
  font-size: 11px;
  color: #8c8c8c;
}

/* 在一起卡片详情 */
.avatars-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin: 14px 0 10px 0;
}

.avatar-edit-badge {
  position: absolute;
  bottom: 0;
  right: 0;
  width: 16px;
  height: 16px;
  background: rgba(0, 0, 0, 0.45);
  backdrop-filter: blur(4px);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 9px;
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.6);
  pointer-events: none;
}

.couple-avatar {
  width: 58px;
  height: 58px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: 700;
  border: 2px solid #ffffff;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
}
.silvio-av {
  background: #1c1917;
  color: #ffffff;
  font-family: Georgia, serif;
}
.乖-av {
  background: #fecdd3;
  color: #be123c;
}
.heart-link {
  font-size: 16px;
  color: #f59e0b;
}

.days-big {
  font-family: Georgia, serif;
  font-size: 52px;
  font-weight: 400;
  color: #171717;
  text-align: center;
  line-height: 1;
  margin-top: 4px;
}
.days-sub {
  font-size: 12px;
  color: #737373;
  text-align: center;
  margin-top: 8px;
  letter-spacing: 0.02em;
}

/* 约定卡片 */
.promise-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid rgba(0, 0, 0, 0.03);
}
.promise-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}
.promise-title {
  font-size: 13.5px;
  font-weight: 500;
  color: #262626;
}
.promise-date {
  font-size: 11px;
  color: #a3a3a3;
  margin-top: 2px;
}
.promise-countdown {
  font-size: 13px;
  color: #525252;
}

/* 门牌卡片 */
.doorplate-body {
  margin-top: 10px;
  line-height: 1.7;
}
.doorplate-text {
  font-size: 14px;
  font-weight: 500;
  color: #262626;
}
.doorplate-sub {
  font-size: 13px;
  color: #525252;
  margin-top: 2px;
}
.doorplate-sign {
  font-size: 11px;
  color: #a3a3a3;
  margin-top: 10px;
}

/* 去过的地方 */
.places-scroller {
  display: flex;
  gap: 12px;
  margin-top: 10px;
  overflow-x: auto;
}
.place-chip {
  flex-shrink: 0;
  width: 130px;
  height: 80px;
  border-radius: 16px;
  padding: 10px;
  display: flex;
  align-items: flex-end;
  color: white;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}
.place-1 {
  background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);
}
.place-2 {
  background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 99%, #fecfef 100%);
}
.place-inner {
  display: flex;
  flex-direction: column;
}
.place-name {
  font-size: 12px;
  font-weight: 600;
  text-shadow: 0 1px 2px rgba(0,0,0,0.2);
}
.place-desc {
  font-size: 9px;
  opacity: 0.9;
  text-shadow: 0 1px 2px rgba(0,0,0,0.2);
}
</style>
