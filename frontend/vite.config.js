import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import { fileURLToPath } from 'node:url'
import { resolve } from 'node:path'

const __dirname = fileURLToPath(new URL('.', import.meta.url))

export default defineConfig({
  plugins: [svelte()],
  envDir: '../',
  envPrefix: ['VITE_', 'BACKEND_'],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test-setup.js'],
    alias: [
      {
        find: /^svelte$/,
        replacement: resolve(__dirname, 'node_modules/svelte/src/index-client.js'),
      },
    ],
  },
})
