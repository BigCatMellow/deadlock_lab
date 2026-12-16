// Visual regression: screenshots of key views compared with committed baselines (tests/visual/*-snapshots/).
// Uses the system Chrome; the built site (dist/) is served by a plain static server.
import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: 'tests/visual',
  fullyParallel: false, workers: 1, retries: 0, reporter: [['list']],
  expect: { toHaveScreenshot: { maxDiffPixelRatio: 0.002, animations: 'disabled', caret: 'hide' } },
  use: { baseURL: 'http://127.0.0.1:4173/', launchOptions: { executablePath: process.env.CHROME || '/usr/bin/google-chrome' }, colorScheme: 'dark', reducedMotion: 'reduce' },
  projects: [{ name: 'desktop', use: { viewport: { width: 1280, height: 860 } } }, { name: 'phone', use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } }],
  webServer: { command: 'python3 -m http.server 4173 --bind 127.0.0.1 --directory dist', url: 'http://127.0.0.1:4173/', reuseExistingServer: false, timeout: 30000 },
});
