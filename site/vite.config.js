import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { VitePWA } from 'vite-plugin-pwa';

// Relative base so the build works from any folder or host path.
export default defineConfig({
  base: './',
  plugins: [
    svelte(),
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: 'script-defer',
      includeAssets: ['knowledge.sqlite'],
      workbox: { globPatterns: ['**/*.{js,css,html,wasm,sqlite,svg,woff2}'], maximumFileSizeToCacheInBytes: 4 * 1024 * 1024 },
      manifest: {
        name: 'Deadlock Lab Companion', short_name: 'DL Lab', description: 'Unofficial Deadlock companion (lab build)',
        theme_color: '#14110f', background_color: '#14110f', display: 'standalone', start_url: './', icons: [{ src: 'icon.svg', sizes: 'any', type: 'image/svg+xml' }],
      },
    }),
  ],
  build: { target: 'es2022' },
  optimizeDeps: { exclude: ['@sqlite.org/sqlite-wasm'] },
});
