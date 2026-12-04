// Общий e2e-harness: playwright-core + установленный Chrome. Используется, если в проекте нет своего.
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';

/**
 * Открывает браузер и страницу, собирает ошибки консоли и сетевые 4xx/5xx.
 * @param {{ baseURL?: string, outDir: string, headed?: boolean, storageState?: string }} opts
 */
export async function openStand({ baseURL, outDir, headed = false, storageState } = {}) {
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ channel: 'chrome', headless: !headed });
  const context = await browser.newContext({
    baseURL, ignoreHTTPSErrors: true, viewport: { width: 1440, height: 900 },
    ...(storageState && fs.existsSync(storageState) ? { storageState } : {}),
  });
  const page = await context.newPage();
  const problems = [];
  page.on('console', m => { if (m.type() === 'error') problems.push(`console: ${m.text()}`); });
  page.on('pageerror', e => problems.push(`pageerror: ${e.message}`));
  page.on('response', r => { if (r.status() >= 400) problems.push(`http ${r.status()} ${r.request().method()} ${r.url()}`); });

  return {
    browser, context, page, problems,
    /** Скриншот-доказательство: AC-<n>-<slug>.png; locator — подсветить и прокрутить к нужному элементу */
    async shot(name, locator) {
      if (locator) { await locator.scrollIntoViewIfNeeded(); await locator.evaluate(el => { el.style.outline = '3px solid red'; }); }
      const file = path.join(outDir, name.endsWith('.png') ? name : `${name}.png`);
      await page.screenshot({ path: file, fullPage: !locator });
      return file;
    },
    async close() { await browser.close(); },
  };
}
