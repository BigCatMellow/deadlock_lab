import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { viteSingleFile } from 'vite-plugin-singlefile';

// viteSingleFile inlines the JS (and any CSS) into dist/index.html so the build opens from file://
// with no sibling asset requests and no module-graph fetches.
export default defineConfig({
  plugins: [svelte(), viteSingleFile()],
  build: { modulePreload: false, cssMinify: false } // keep the baseline CSS text verbatim
});
