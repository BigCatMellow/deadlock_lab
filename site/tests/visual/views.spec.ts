import { test, expect, type Page } from '@playwright/test';
// Block everything but the local preview server; service workers off so each run starts clean.
test.use({ serviceWorkers: 'block' });
test.beforeEach(async ({ page }) => { await page.route(/^(?!http:\/\/127\.0\.0\.1:4173\/)/, r => r.abort()) });
const ready = (page: Page) => page.getByRole('combobox', { name: 'Search' }).waitFor();

test('home with an enemy team', async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem('dl-lab-enemy-team', JSON.stringify(['seven', 'dynamo', 'mirage'])));
  await page.goto('./'); await ready(page);
  await expect(page).toHaveScreenshot('home.png');
});
test('search: a need', async ({ page }) => {
  await page.goto('./'); await ready(page);
  await page.getByRole('combobox', { name: 'Search' }).fill('stop their healing');
  await expect(page).toHaveScreenshot('search-need.png');
});
test('hero page', async ({ page }) => {
  await page.goto('./#/hero/wraith'); await page.getByRole('heading', { name: 'Wraith', level: 1 }).waitFor();
  await expect(page).toHaveScreenshot('hero-wraith.png', { fullPage: true });
});
test('item page', async ({ page }) => {
  await page.goto('./#/item/healbane'); await page.getByRole('heading', { name: 'Healbane', level: 1 }).waitFor();
  await expect(page).toHaveScreenshot('item-healbane.png', { fullPage: true });
});
