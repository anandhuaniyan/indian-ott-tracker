// Disposable preview only. Run after scripts.donations_local_preview and local Vite.
const { chromium } = require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const origin = 'http://127.0.0.1:5198';
const widths = [320, 375, 390, 430, 768, 1024, 1440];
(async () => {
  const browser = await chromium.launch({ headless: true, channel: 'msedge' });
  const context = await browser.newContext();
  await context.route('**/*', route => route.request().url().startsWith(origin) ? route.continue() : route.abort());
  const page = await context.newPage();
  // Reset only our fake record before checking the seeded donor totals.
  await context.request.post(origin + '/api/v1/auth/login', { data: { email: 'admin@local.invalid', password: 'LocalTest123!' } });
  const leftovers = await (await context.request.get(origin + '/api/v1/admin/support/contributions?search=QA-TEST-NEW')).json();
  for (const item of leftovers.items) {
    if (item.payment_reference === 'QA-TEST-NEW') await context.request.delete(origin + '/api/v1/admin/support/contributions/' + item.reference);
  }
  await context.request.post(origin + '/api/v1/auth/logout');
  const errors = [];
  page.on('response', async response => {
    if (response.url().includes('/auth/login') || response.url().includes('/support/donations/me'))
      console.log('QA auth response', response.url(), response.status(), 'cookie-present:', Boolean((await response.request().allHeaders()).cookie));
  });
  page.on('pageerror', error => errors.push(error.message));
  await page.addInitScript(() => localStorage.setItem('ott-consent', JSON.stringify({ necessary: true, analytics: false, advertising: false })));
  fs.mkdirSync('output/donations-qa', { recursive: true });
  const results = [];
  async function check(label, width) {
    await page.setViewportSize({ width, height: 900 });
    const dimensions = await page.evaluate(() => ({ body: document.body.scrollWidth, html: document.documentElement.scrollWidth, viewport: innerWidth }));
    assert.ok(dimensions.body <= width && dimensions.html <= width, `${label} overflows at ${width}: ${JSON.stringify(dimensions)}`);
    const donate = page.getByRole('navigation', { name: 'Primary navigation' }).getByRole('link', { name: 'Donate', exact: true });
    assert.ok(await donate.isVisible());
    const bounds = await donate.boundingBox();
    assert.ok(bounds.x >= 0 && bounds.x + bounds.width <= width && bounds.height >= 44);
    results.push(`${label}: ${width}px OK`);
  }
  await page.goto(origin + '/');
  await page.getByRole('navigation', { name: 'Primary navigation' }).waitFor();
  await page.getByRole('link', { name: 'Donate', exact: true }).click();
  await page.getByRole('heading', { name: 'Support OTTTracker', exact: true }).waitFor();
  await page.getByRole('link', { name: 'Log in', exact: true }).waitFor();
  for (const width of widths) {
    await check('public Donate', width);
    const qr = await page.getByRole('img', { name: /PayNow donation QR code/ }).boundingBox();
    assert.ok(qr && qr.x >= 0 && qr.x + qr.width <= width);
    assert.ok(Math.abs(qr.width - qr.height) < 1, 'QR must remain square');
    const pixels = await page.getByRole('img', { name: /PayNow donation QR code/ }).evaluate(image => ({ complete: image.complete, width: image.naturalWidth, height: image.naturalHeight, staticAsset: image.getAttribute('src') === '/donations/paynow-qr.png' }));
    assert.ok(pixels.complete && pixels.width > 0, 'QR must actually load');
    if (pixels.staticAsset) {
      assert.deepEqual([pixels.width, pixels.height], [365, 365]);
      await page.getByRole('img', { name: /PayNow donation QR code/ }).screenshot({ path: `output/donations-qa/qr-rendered-${width}.png` });
    }
  }
  await page.screenshot({ path: 'output/donations-qa/public-desktop.png', fullPage: true });
  await page.setViewportSize({ width: 375, height: 900 });
  await page.screenshot({ path: 'output/donations-qa/public-mobile.png', fullPage: true });
  await page.getByRole('link', { name: 'Log in', exact: true }).click();
  await page.getByLabel('Email address').fill('donor@local.invalid');
  await page.locator('input[name=password]').fill('LocalTest123!');
  await page.getByRole('button', { name: 'Login', exact: true }).click();
  await page.getByRole('heading', { name: 'Your support' }).waitFor();
  assert.ok(await page.getByText('S$100.00', { exact: true }).isVisible());
  for (const width of widths) await check('account history', width);
  assert.equal((await context.request.get(origin + '/api/v1/admin/support/contributions')).status(), 403);
  await page.goto(origin + '/admin/donations');
  await page.getByRole('alert').filter({ hasText: 'Administrator access required' }).waitFor();
  assert.equal(await page.getByRole('button', { name: '+ Add Donation' }).count(), 0);
  await page.getByRole('button', { name: 'Logout' }).click();
  await page.goto(origin + '/login');
  await page.getByLabel('Email address').fill('admin@local.invalid');
  await page.locator('input[name=password]').fill('LocalTest123!');
  await page.getByRole('button', { name: 'Login', exact: true }).click();
  await page.waitForURL(origin + '/admin');
  await page.goto(origin + '/admin/donations');
  await page.getByRole('button', { name: '+ Add Donation' }).waitFor();
  // Reruns remove only this script's transaction in the disposable QA database.
  const previous = await (await context.request.get(origin + '/api/v1/admin/support/contributions?search=QA-TEST-NEW')).json();
  for (const item of previous.items) {
    if (item.payment_reference === 'QA-TEST-NEW') await context.request.delete(origin + '/api/v1/admin/support/contributions/' + item.reference);
  }
  if (previous.items.length) {
    await page.reload();
    await page.getByText('S$100.30', { exact: true }).waitFor();
  }
  for (const width of widths) await check('admin long email/reference table', width);
  await page.getByRole('button', { name: '+ Add Donation' }).click();
  await page.getByLabel('Search user by email or display name').fill('donor@local.invalid');
  await page.getByRole('button', { name: /Local USER.*donor@local.invalid/ }).click();
  await page.getByLabel('Amount', { exact: true }).fill('12.34');
  await page.getByLabel('Donation date').fill('2026-10-01');
  await page.getByLabel('Payment reference (optional)').fill('QA-TEST-NEW');
  await page.getByLabel('Private admin note (optional)').fill('QA new note');
  for (const width of widths) await check('admin donation form', width);
  await page.getByRole('button', { name: 'Save Donation' }).click();
  await page.getByText('Donation recorded.', { exact: true }).waitFor();
  await page.getByText('S$112.64', { exact: true }).waitFor();
  let row = page.getByRole('row').filter({ hasText: 'QA-TEST-NEW' });
  await row.getByRole('button', { name: 'Edit', exact: true }).click();
  await page.getByLabel('Amount', { exact: true }).fill('15.01');
  await page.getByRole('button', { name: 'Save Donation' }).click();
  await page.getByText('Donation updated.', { exact: true }).waitFor();
  await page.getByText('S$115.31', { exact: true }).waitFor();
  row = page.getByRole('row').filter({ hasText: 'QA-TEST-NEW' });
  await row.getByRole('button', { name: 'Delete', exact: true }).click();
  await page.getByRole('dialog').waitFor();
  assert.equal(await page.evaluate(() => document.activeElement.textContent), 'Cancel');
  for (const width of widths) {
    await check('delete confirmation', width);
    const box = await page.getByRole('dialog').boundingBox();
    assert.ok(box.x >= 0 && box.x + box.width <= width && box.height <= 900);
  }
  await page.setViewportSize({ width: 375, height: 900 });
  await page.screenshot({ path: 'output/donations-qa/delete-mobile.png', fullPage: true });
  await page.keyboard.press('Escape');
  assert.ok(await row.isVisible());
  await row.getByRole('button', { name: 'Delete', exact: true }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Delete', exact: true }).click();
  await page.getByText('Donation deleted.', { exact: true }).waitFor();
  await page.getByText('S$100.30', { exact: true }).waitFor();
  assert.equal(await page.getByRole('row').filter({ hasText: 'QA-TEST-NEW' }).count(), 0);
  await page.getByRole('button', { name: 'Logout' }).click();
  await page.goto(origin + '/donate');
  await page.getByRole('link', { name: 'Log in', exact: true }).waitFor();
  assert.equal(await page.getByRole('heading', { name: 'Your support' }).count(), 0);
  assert.equal((await context.request.get(origin + '/api/v1/admin/support/contributions')).status(), 401);
  assert.deepEqual(errors, []);
  fs.writeFileSync('output/donations-qa/browser-results.json', JSON.stringify({ results, errors, workflow: 'Public route, real login/logout, account history, normal user denied, admin create/edit/delete, Escape cancel, totals verified.' }, null, 2));
  console.log(JSON.stringify({ checks: results.length, workflow: 'PASS', pageErrors: errors }, null, 2));
  await browser.close();
})().catch(error => { console.error(error); process.exit(1); });
