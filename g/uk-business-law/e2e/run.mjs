// Browser check of /g/uk-business-law against the built page in public/: the clips, the short form, the
// cookie question and the qualified event. The lead endpoint is a stub that routes with route.mjs, and
// Meta is a stub that records what it is sent. Not part of "npm test": it needs a browser.
//
//   npm install --no-save playwright-core
//   node scripts/build-g-growth.mjs && node g/uk-business-law/e2e/run.mjs
//
// E2E_CHROMIUM=<path> uses that browser. E2E_SHOTS=<folder> saves screenshots.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { decide, PAGE_FOR } from '../route.mjs';
import { validate } from '../core.mjs';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../..');
const require = createRequire(path.join(ROOT, 'package.json'));
const { chromium } = require('playwright-core');
const PUB = path.join(ROOT, 'public');
let posted = [];
const srv = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://x');
  if (req.method === 'POST' && u.pathname === '/api/lead') {
    let b = ''; req.on('data', (c) => b += c); req.on('end', () => {
      const input = JSON.parse(b);
      posted.push(input);
      const r = validate(input);
      const route = r.ok ? decide(r.values, { check: 'unchecked', reasons: [] }).route : '';
      res.writeHead(r.ok ? 200 : 422, { 'content-type': 'application/json' });
      res.end(JSON.stringify(r.ok ? { ok: true, route, next: `/g/uk-business-law/${PAGE_FOR[route]}/?lead_id=${input.lead_id}` } : { ok: false, errors: r.errors }));
    });
    return;
  }
  let p = path.join(PUB, decodeURIComponent(u.pathname));
  if (p.endsWith('/')) p += 'index.html';
  if (!fs.existsSync(p)) { res.writeHead(404); res.end('nf'); return; }
  res.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html; charset=utf-8' : p.endsWith('.js') ? 'text/javascript' : p.endsWith('.mp4') ? 'video/mp4' : 'application/octet-stream' });
  res.end(fs.readFileSync(p));
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${srv.address().port}`;
const browser = await chromium.launch(process.env.E2E_CHROMIUM ? { executablePath: process.env.E2E_CHROMIUM } : {});
let fails = 0, passes = 0;
const ok = (c, m) => { if (c) { passes++; console.log('  ✓ ' + m); } else { fails++; console.log('  ✗ ' + m); } };
const errors = [];

const SHOTS = process.env.E2E_SHOTS;
const PIXEL = 'window.__fb=[];var q=(window.fbq&&fbq.queue)||[];window.fbq=function(){__fb.push([].slice.call(arguments))};q.forEach(function(a){__fb.push([].slice.call(a))});';

async function open({ width = 390, height = 844, reducedMotion = 'no-preference' } = {}) {
  const ctx = await browser.newContext({ viewport: { width, height }, reducedMotion });
  const page = await ctx.newPage();
  const meta = [], media = [], fired = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('request', (r) => { if (r.url().endsWith('.mp4')) media.push(r.url().split('/').pop()); });
  await ctx.route((u) => u.hostname !== '127.0.0.1', (r) => {
    const u = r.request().url();
    if (/facebook/.test(u)) meta.push(u);
    if (/fbevents/.test(u)) return r.fulfill({ contentType: 'text/javascript', body: PIXEL });
    return r.abort();
  });
  await page.goto(base + '/g/uk-business-law/');
  return { ctx, page, meta, media, fired };
}
const pick = async (page, name, value) => {
  await page.locator(`input[name="${name}"][value="${value}"]`).click({ force: true });
  await page.waitForTimeout(320);
};
const shown = (page) => page.locator('.lf-block:visible').getAttribute('data-step');
const shot = async (page, name, full) => { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, name + '.png'), fullPage: !!full }); };

async function apply({ accept, turnover = '£2m to under £5m', budget, page: want }) {
  const label = `${accept ? 'Accept' : 'Decline'}, ${turnover}${budget ? ', ' + budget.slice(0, 3) : ''}`;
  const { ctx, page, meta } = await open();
  ok(await page.locator('#g-consent').isVisible(), `${label}: the cookie question is there at once`);
  ok(meta.length === 0, `${label}: nothing is asked of Meta before the choice`);
  const cta = await page.locator('.fh .btn').boundingBox();
  const bar = await page.locator('.cb-in').boundingBox();
  ok(cta.y + cta.height <= bar.y, `${label}: the cookie question does not cover the button`);
  await page.click(`#g-consent [data-c="${accept ? 'yes' : 'no'}"]`);
  await page.click('.fh .btn');
  await pick(page, 'practice_areas', 'Commercial contracts');
  ok(await shown(page) === 'turnover', `${label}: a tap goes on to the next question`);
  await pick(page, 'turnover_band', turnover);
  ok(await shown(page) === (budget ? 'budget' : 'worth'), `${label}: the budget question is ${budget ? 'asked' : 'skipped'}`);
  if (budget) await pick(page, 'low_turnover_budget', budget);
  await pick(page, 'first_year_value', '£5,000 to under £15,000');
  await pick(page, 'reply_one_day', 'Yes');
  const next = page.locator('#lf-form .lf-actions .btn');
  await next.click();
  ok(await page.locator('.lf-err').count() === 2, `${label}: an empty firm step says what is missing`);
  await page.fill('#f-company_name', 'Example Law LLP');
  await page.fill('#f-company_website', 'www.example-law.co.uk');
  await next.click();
  await page.fill('#f-first_name', 'Test'); await page.fill('#f-last_name', 'Example');
  await page.fill('#f-email', 'test@example-law.co.uk');
  if (accept && !budget) await shot(page, 'form-details');
  await next.click();
  await page.waitForURL(`**/${want}/**`);
  await page.waitForTimeout(300);
  ok(true, `${label}: ends on /${want}`);
  const events = await page.evaluate(() => (window.__fb || []).filter((a) => /^track/.test(a[0])).map((a) => a[1]));
  const q = events.includes('QualifiedForm');
  ok(q === (accept && want === 'book'), `${label}: QualifiedForm ${q ? 'is sent' : 'is not sent'}`);
  ok(accept ? meta.length > 0 : meta.length === 0, `${label}: Meta ${accept ? 'is loaded after Accept' : 'is never loaded'}`);
  await shot(page, 'end-' + want + (accept ? '' : '-declined'));
  await ctx.close();
}
await apply({ accept: true, page: 'book' });
await apply({ accept: true, turnover: 'Under £1m', budget: 'No, not at the moment', page: 'not-a-fit' });
await apply({ accept: false, page: 'book' });

for (const [name, size] of [['mobile', { width: 390, height: 844 }], ['small', { width: 360, height: 620 }], ['desktop', { width: 1280, height: 800 }]]) {
  const { ctx, page, media } = await open(size);
  await page.waitForTimeout(900);
  const hero = new Set(media);
  ok(name === 'desktop' ? hero.size === 3 : hero.size === 1, `${name}: ${hero.size} clip(s) loaded on the first screen`);
  const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  ok(over <= 0, `${name}: nothing sticks out sideways`);
  const h = await page.locator('.fh-h').boundingBox(), top = await page.locator('.fh-top').boundingBox(), btn = await page.locator('.fh .btn').boundingBox(), cb = await page.locator('.cb-in').boundingBox();
  ok(h.y >= top.y + top.height && btn.y + btn.height <= cb.y, `${name}: logo, headline, button and cookie question do not overlap`);
  await shot(page, name + '-first');
  await page.click('#g-consent [data-c="no"]');
  await page.click('#film-pause');
  ok(await page.evaluate(() => [...document.querySelectorAll('video')].every((v) => v.paused)), `${name}: the pause button stops the clips`);
  await page.click('#film-pause');
  if (SHOTS && name !== 'small') {
    const H = await page.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < H; y += 500) { await page.evaluate((v) => window.scrollTo({ top: v, behavior: 'instant' }), y); await page.waitForTimeout(150); }
    await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' })); await page.waitForTimeout(300);
    await shot(page, name + '-full', true);
  }
  await ctx.close();
}
{
  const { ctx, page, media } = await open({ reducedMotion: 'reduce' });
  await page.waitForTimeout(600);
  ok(media.length === 0 && !(await page.locator('#film-pause').isVisible()), 'reduced motion: stills only, no clip is loaded');
  await page.locator('input[name="practice_areas"]').first().focus();
  await page.keyboard.press('Space'); await page.keyboard.press('ArrowDown'); await page.waitForTimeout(350);
  ok(await shown(page) === 'area', 'keyboard: the arrow keys choose without going on');
  await ctx.close();
}
ok(errors.length === 0, 'no script errors ' + errors.join(' | '));
await browser.close();
srv.close();
console.log(`\n${passes} passed, ${fails} failed`);
process.exit(fails ? 1 : 0);
