<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-rose-50 via-white to-neutral-100 p-4">
    <div class="w-full max-w-sm bg-white/80 backdrop-blur-md rounded-2xl shadow-xl border border-rose-100/50 p-6 flex flex-col items-center">
      <div class="w-14 h-14 rounded-full bg-rose-500 text-white flex items-center justify-center text-xl font-bold mb-3 shadow-md shadow-rose-200">
        1212
      </div>
      <h1 class="text-xl font-semibold text-neutral-800">哥哥与小乖的专属空间</h1>
      <p class="text-xs text-neutral-400 mt-1 mb-6">专属爱意 · 永不分离</p>

      <div class="w-full space-y-4">
        <div>
          <label class="block text-xs font-medium text-neutral-600 mb-1">账号</label>
          <input
            v-model="username"
            type="text"
            tabindex="-1"
            autocomplete="off"
            autocorrect="off"
            autocapitalize="off"
            spellcheck="false"
            placeholder="输入账号"
            class="w-full px-3 py-2 text-sm bg-neutral-50 border border-neutral-200 rounded-xl focus:outline-none focus:border-rose-400 focus:bg-white transition"
            @keydown.enter="handleLoginOrRegister"
          />
        </div>
        <div>
          <label class="block text-xs font-medium text-neutral-600 mb-1">密码</label>
          <input
            v-model="password"
            type="password"
            tabindex="-1"
            autocomplete="off"
            autocorrect="off"
            autocapitalize="off"
            spellcheck="false"
            placeholder="输入密码"
            class="w-full px-3 py-2 text-sm bg-neutral-50 border border-neutral-200 rounded-xl focus:outline-none focus:border-rose-400 focus:bg-white transition"
            @keydown.enter="handleLoginOrRegister"
          />
        </div>

        <div v-if="error" class="text-xs text-rose-500 text-center">{{ error }}</div>

        <button
          type="button"
          :disabled="loading"
          @click="handleLoginOrRegister"
          class="w-full py-2.5 bg-rose-500 hover:bg-rose-600 active:scale-[0.99] text-white text-sm font-medium rounded-xl shadow-md shadow-rose-200 transition disabled:opacity-50"
        >
          {{ isRegister ? '注 册' : '进 入 专 属 房 间' }}
        </button>

        <div class="text-center pt-2">
          <button
            type="button"
            @click="isRegister = !isRegister"
            class="text-xs text-rose-500 hover:underline"
          >
            {{ isRegister ? '已有账号？去登录' : '没有账号？直接注册' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const username = ref('');
const password = ref('');
const isRegister = ref(false);
const loading = ref(false);
const error = ref('');

async function handleLoginOrRegister() {
  if (!username.value || !password.value) {
    error.value = '请填写账号和密码';
    return;
  }
  loading.value = true;
  error.value = '';
  const endpoint = isRegister.value ? '/api/auth/register' : '/api/auth/login';

  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: username.value, password: password.value }),
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || '登录失败');
    }
    localStorage.setItem('token', data.token);
    localStorage.setItem('user', JSON.stringify(data.user));
    router.push('/');
  } catch (err: any) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
}
</script>
