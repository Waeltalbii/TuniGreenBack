import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'tn.cafestock.app',
  appName: 'CafeStock',
  webDir: 'dist/cafestock/browser',
  server: {
    androidScheme: 'https',
  },
};

export default config;
