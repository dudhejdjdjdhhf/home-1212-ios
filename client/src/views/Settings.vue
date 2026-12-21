<template>
  <div class="min-h-screen bg-neutral-50 flex flex-col items-center p-4">
    <div class="w-full max-w-lg bg-white rounded-2xl shadow-sm border border-neutral-100 p-6 mt-6">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-lg font-bold text-neutral-800">1212 系统与模型设置</h2>
        <button @click="$router.push('/')" class="text-sm text-neutral-500 hover:text-rose-500">返回聊天</button>
      </div>

      <form @submit.prevent="saveSettings" class="space-y-4">
        <div>
          <label class="block text-xs font-semibold text-neutral-600 mb-1">LLM API 地址 (Endpoint)</label>
          <input
            v-model="form.providerEndpoint"
            type="text"
            placeholder="如 https://api.openai.com/v1"
            class="w-full px-3 py-2 text-sm bg-neutral-50 border border-neutral-200 rounded-xl focus:outline-none focus:border-rose-400"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-neutral-600 mb-1">API 密钥 (API Key)</label>
          <input
            v-model="form.providerApiKey"
            type="password"
            placeholder="sk-..."
            class="w-full px-3 py-2 text-sm bg-neutral-50 border border-neutral-200 rounded-xl focus:outline-none focus:border-rose-400"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-neutral-600 mb-1">当前模型名称</label>
          <input
            v-model="form.currentModel"
            type="text"
            placeholder="如 claude-opus-4-6 / gemini-3.8-flash"
            class="w-full px-3 py-2 text-sm bg-neutral-50 border border-neutral-200 rounded-xl focus:outline-none focus:border-rose-400"
          />
        </div>

        <div v-if="saved" class="text-xs text-emerald-500 text-center">保存成功啦！</div>

        <button
          type="submit"
          :disabled="loading"
          class="w-full py-2.5 bg-rose-500 hover:bg-rose-600 active:scale-[0.99] text-white text-sm font-medium rounded-xl shadow-md shadow-rose-200 transition"
        >
          保 存 设 置
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';

const form = ref({
  providerEndpoint: '',
  providerApiKey: '',
  currentModel: 'claude-opus-4-6',
});
const loading = ref(false);
const saved = ref(false);

onMounted(async () => {
  const token = localStorage.getItem('token');
  try {
    const res = await fetch('http://47.116.61.48/api/settings', {
      headers: { Authorization: `Bearer ${token}` },
    });
    if (res.ok) {
      const data = await res.json();
      if (data.currentModel) form.value.currentModel = data.currentModel;
      if (data.providerEndpoint) form.value.providerEndpoint = data.providerEndpoint;
      if (data.providerApiKey) form.value.providerApiKey = data.providerApiKey;
    }
  } catch {}
});

async function saveSettings() {
  loading.value = true;
  saved.value = false;
  const token = localStorage.getItem('token');
  try {
    const res = await fetch('http://47.116.61.48/api/settings', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(form.value),
    });
    if (res.ok) {
      saved.value = true;
      setTimeout(() => (saved.value = false), 2000);
    }
  } finally {
    loading.value = false;
  }
}
</script>
