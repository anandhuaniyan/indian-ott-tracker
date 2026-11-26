const { chromium } = require('C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const assert = require('node:assert/strict');
const origin = 'http://127.0.0.1:5198';
(async () => {
  const browser = await chromium.launch({ headless: true, channel: 'msedge' });
  try {
    for (const width of [320, 375, 768, 1440]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      let fallback = false;
      const movie = { id: 101, title: 'Example Film', in_library: true, local_movie_id: 1, original_language: 'ml', release_date: '2026-01-01' };
      await page.route('**/api/**', route => {
        const url = route.request().url();
        let body = {};
        if (url.includes('/languages')) body = [];
        else if (url.includes('/deep-search/movies?')) body = { results: [movie], total_pages: 1 };
        else if (url.includes('/deep-search/movies/101')) body = { movie, cast: [], crew: {}, images: {}, releases: [], external_ids: {}, watch_providers: { items: [] }, recommendations: [], similar: [] };
        else if (url.includes('/search?')) body = { movies: { items: fallback ? [] : [{ ...movie, id: 1, movie_external_id: 101, language: 'ml' }], total: fallback ? 0 : 1 }, people: { items: [], total: 0 }, page_size: 24 };
        return route.fulfill({ json: body });
      });
      for (const path of ['/search?q=Example', '/search?q=Example&fallback=1', '/search?mode=deep&q=Example', '/deep-search?q=Example', '/deep-search/movie/101']) {
        fallback = path.includes('fallback');
        console.log(`Checking ${width} ${path}`);
        
        await page.goto(origin + path);
        const consent = page.getByRole("button", { name: "Reject optional", exact: true });
        if (await consent.isVisible()) await consent.click();
        if (path === '/deep-search?q=Example') {
          await page.getByLabel('Movie name', { exact: true }).fill('Example');
          await page.getByRole('button', { name: 'Search live source' }).click();
        }
        const request = page.getByRole('link', { name: 'Request Movie', exact: true });
        await request.waitFor({ timeout: 10000 }).catch(async error => { console.log(await page.locator("body").innerText()); throw error; });
        await request.scrollIntoViewIfNeeded();
        const box = await request.boundingBox();
        assert(box && box.x >= 0 && box.x + box.width <= width, `${width}: request overflows ${path}`);
        assert(await page.getByText('Already in library', { exact: true }).isVisible());
        assert(await page.getByRole('link', { name: 'Open Local Movie', exact: true }).isVisible());
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${width}: page overflows ${path}`);
      }
      await page.close();
      console.log(`PASS search actions at ${width}px`);
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
