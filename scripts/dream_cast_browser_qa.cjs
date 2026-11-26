// Local production bundle, synthetic responses only; all external traffic blocked.
const { chromium } = require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs = require('fs'), path = require('path'), assert = require('assert/strict');
const origin = 'http://127.0.0.1:5286', out = path.resolve('output/dream-cast-browser');
fs.mkdirSync(out, { recursive: true });
const people = Array.from({ length: 10 }, (_, i) => ({ person_id: i + 1, name: `Original actor ${i + 1}`, character: i ? 'Supporting role' : '', order: i, profile_path: null }));
const detail = { movie: { id: 1, title: 'Example Film', overview: 'Synthetic local movie for Dream Cast verification.', original_language: 'ml', spoken_languages: [], production_countries: [], production_companies: [], ott: [] }, cast: people, crew: [], crew_by_role: {}, images: [], releases: [], ratings: [], community_rating: { count: 0, average: null }, keywords: [], alternative_titles: [], external_ids: [], videos: [] };
const item = i => ({ id: i, role: `Role ${i}`, original: { name: 'Original actor with a long descriptive name', person_id: 1 }, replacement: { name: 'Replacement actor with a long descriptive name', person_id: 12 }, proposal_key: i < 3 ? 'same' : `key${i}`, nickname: `CinemaFan_${i}`, explanation: 'A thoughtful new interpretation of this character.', likes: 5, dislikes: 1, my_reaction: 0, is_owner: false });
(async () => {
 const browser = await chromium.launch({ channel: 'msedge', headless: true });
 const context = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true });
 let voteFails = true, rows = [1,2,3].map(item), loggedIn = true;
 const errors = [], checks = [];
 await context.addInitScript(() => localStorage.setItem('ott-consent', JSON.stringify({ necessary: true, analytics: false, advertising: false })));
 await context.route('**/*', async route => {
  const request = route.request(), url = new URL(request.url()), body = request.postDataJSON();
  const json = (data, status = 200) => route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(data) });
  if (url.pathname.includes('/api/')) {
   if (url.pathname.endsWith('/dream-cast/me')) return json(loggedIn ? { nickname: 'CinemaFan', suspended: false } : { detail: 'Login required' }, loggedIn ? 200 : 401);
   if (url.pathname.endsWith('/dream-cast/people')) return json({ items: [{ id: 12, name: 'Found actor', department: 'Acting', birthday: '1990-01-01' }] });
   if (url.pathname.endsWith('/reaction')) {
    if (voteFails) return json({ detail: 'Simulated vote failure' }, 503);
    const id = Number(url.pathname.split('/').at(-2)), current = rows.find(x => x.id === id);
    current.likes += (body.value === 1 ? 1 : 0) - (current.my_reaction === 1 ? 1 : 0);
    current.dislikes += (body.value === -1 ? 1 : 0) - (current.my_reaction === -1 ? 1 : 0); current.my_reaction = body.value; return json(current);
   }
   if (url.pathname.includes('/dream-cast/movies/')) {
    if (request.method() === 'POST') return json({ id: 99 }, 201);
    return json({ items: url.searchParams.has('cursor') ? [4,5,6].map(item) : rows, next_cursor: url.searchParams.has('cursor') ? null : 'snapshot:3' });
   }
   if (url.pathname.endsWith('/detail')) return json(detail);
   if (url.pathname.endsWith('/auth/me')) return json({ detail: 'Login required' }, 401);
   return json({ items: [], pages: 1, stats: {}, languages: [], total: 0 });
  }
  if (url.origin !== origin) return route.abort();
  return route.continue();
 });
 const page = await context.newPage(); page.on('pageerror', e => errors.push(e.message));
 await page.goto(origin + '/movies/1'); await page.getByRole('heading', { name: 'Dream Cast', exact: true }).waitFor();
 await page.getByRole('button', { name: '+ Suggest Dream Cast', exact: true }).waitFor();
 const section = page.locator('.dream-cast');
 assert.equal(await section.locator('.dream-attribution').count(), 3);
 assert.equal(await section.locator('.dream-proposal').count(), 2); checks.push('Three initial submissions; matching proposals share an actor card with individual attribution');
 const seo = await page.locator('script[type="application/ld+json"]').evaluateAll(nodes => nodes.map(n => JSON.parse(n.textContent)));
 assert(seo.flat().some(x => x['@type'] === 'Movie' && x.actor.length === 10)); checks.push('Canonical Movie JSON-LD retains only actual actors');
 for (const width of [320, 390, 768, 1440]) {
  await page.setViewportSize({ width, height: 900 }); await section.scrollIntoViewIfNeeded();
  const overflow = await section.evaluate(el => ({ scroll: el.scrollWidth, client: el.clientWidth, body: document.documentElement.scrollWidth, viewport: innerWidth }));
  assert(overflow.scroll <= overflow.client + 1 && overflow.body <= overflow.viewport + 1, JSON.stringify({ width, overflow }));
  const controls = await section.locator('button').evaluateAll(nodes => nodes.filter(n => n.getClientRects().length).map(n => ({ text: n.textContent, height: n.getBoundingClientRect().height }))); assert(controls.every(c => c.height >= 44), JSON.stringify(controls));
  await section.screenshot({ path: path.join(out, `dream-cast-${width}.png`) }); checks.push(`${width}px: no overflow; 44px controls`);
 }
 await page.setViewportSize({ width: 390, height: 844 });
 await section.getByRole('button', { name: 'Like 5', exact: true }).first().click(); await section.getByText('Simulated vote failure', { exact: true }).waitFor();
 assert.equal(await section.getByRole('button', { name: 'Like 5', exact: true }).first().getAttribute('aria-pressed'), 'false'); checks.push('Failed optimistic reaction rolls back');
 voteFails = false; await section.getByRole('button', { name: 'Like 5', exact: true }).first().click(); await section.getByRole('button', { name: 'Like 6', exact: true }).waitFor();
 await section.getByRole('button', { name: 'Dislike 1', exact: true }).first().click(); await section.getByRole('button', { name: 'Dislike 2', exact: true }).waitFor(); checks.push('Live reaction switching updates totals');
 await section.getByRole('button', { name: 'View More', exact: true }).click(); await section.getByText('Role 6', { exact: true }).waitFor();
 await section.getByRole('button', { name: 'Show Less', exact: true }).click(); await page.waitForFunction(() => document.querySelectorAll('.dream-attribution').length === 3); checks.push('Server page loading and collapse');
 await section.getByRole('button', { name: '+ Suggest Dream Cast', exact: true }).click();
 assert.equal(await section.getByLabel('Character or role', { exact: true }).inputValue(), '');
 await section.getByLabel('Character or role', { exact: true }).fill('Uncredited guard'); await section.getByLabel('Suggested actor', { exact: true }).fill('Found');
 await section.getByRole('button', { name: /Found actor/ }).click();
 await section.screenshot({ path: path.join(out, 'dream-cast-mobile-form.png') });
 const formOverflow = await section.evaluate(el => el.scrollWidth <= el.clientWidth + 1); assert(formOverflow); checks.push('Mobile form, absent character entry and actor autocomplete with disambiguation');
 await section.getByRole('button', { name: 'Save suggestion', exact: true }).click(); await section.getByText('Your Dream Cast suggestion is live.', { exact: true }).waitFor();
 loggedIn = false; await page.reload(); await section.getByRole('link', { name: '+ Suggest Dream Cast', exact: true }).waitFor(); assert(await section.getByRole('button', { name: 'Like 5', exact: true }).first().isDisabled()); checks.push('Anonymous detail access and login-gated actions');
 assert.deepEqual(errors, []); fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify({ checks, pageErrors: errors, productionTraffic: false }, null, 2));
 await browser.close(); console.log(JSON.stringify({ passed: checks.length, checks }));
})().catch(e => { console.error(e); process.exit(1); });
