// Run against scripts/homepage_local_preview.py after `npm run build`.
// No production endpoints or production mutations. Requires Playwright.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const origin = 'http://localhost:5297';
(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  try {
    const page = await browser.newPage();
    await page.goto(origin);
    await page.getByRole('button', { name: 'Reject optional', exact: true }).click();
    const rail = page.getByRole('region', { name: 'Popular movies', exact: true });
    await rail.waitFor();
    assert.equal(await rail.locator('.card').count(), 12);
    assert.equal(await rail.getByText('Release date unavailable', { exact: true }).count(), 0);
    assert.match(await rail.locator('.card').first().innerText(), /Spider-Man.*\n2026-07-30\nIMDb ★ 8.1/s);
    for (const width of [320, 375, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      const bounds = await page.evaluate(() => ({
        doc: document.documentElement.scrollWidth,
        viewport: document.documentElement.clientWidth,
        rails: [...document.querySelectorAll('.rail')].map(e => ({
          overflow: getComputedStyle(e).overflowX,
          clipped: [...e.children].some(c => c.scrollWidth > c.clientWidth + 1),
          width: e.clientWidth, scroll: e.scrollWidth,
        })),
      }));
      assert(bounds.doc <= bounds.viewport + 1, `page overflow at ${width}`);
      assert(bounds.rails.every(e => !e.clipped && e.overflow === 'auto'));
      await rail.locator('.card').last().focus();
      assert(await rail.evaluate(e => {
        const last = e.lastElementChild.getBoundingClientRect(), box = e.getBoundingClientRect();
        return last.left >= box.left && last.right <= box.right + 1 && e.scrollLeft > 0;
      }), `last card unreachable at ${width}`);
    }
    for (const language of ['ml', 'ta', 'hi', 'en']) {
      await page.goto(`${origin}/?language=${language}`);
      await rail.waitFor();
      assert.match(await page.locator('.section-title a').first().getAttribute('href'), new RegExp(`language=${language}`));
      assert.equal(await rail.getByText('Release date unavailable', { exact: true }).count(), 0);
    }
    console.log('Homepage layout, metadata, keyboard scrolling and language links passed.');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
