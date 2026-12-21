import { Keyboard } from "@capacitor/keyboard";
import { Capacitor } from "@capacitor/core";

if (Capacitor.getPlatform() === "ios") {
  Keyboard.setAccessoryBarVisible({ isVisible: false }).catch(() => {});
}

import { createApp } from 'vue';
import { createPinia } from 'pinia';
import App from './App.vue';
import router from './router/index.js';
import './styles/main.css';

const app = createApp(App);
app.use(createPinia());
app.use(router);
app.mount('#app');
