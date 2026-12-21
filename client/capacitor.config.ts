import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'xin.silvio.home1212',
  appName: '1212',
  webDir: 'dist',
  server: {
    url: "http://47.116.61.48",
    cleartext: true,
    androidScheme: 'https'
  },
  plugins: {
    Keyboard: {
      resize: 'body',
      style: 'dark',
      resizeOnFullScreen: true
    }
  }
};

export default config;
