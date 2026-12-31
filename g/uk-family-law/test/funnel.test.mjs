// Tests for /g/uk-family-law: the form, the routing and the endpoint with this campaign.
// Run with: npm run test:g-growth
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import * as core from '../core.mjs';
import * as route from '../route.mjs';
import { ROOT, rig, post, bodyOf, visible } from '../../uk-it-growth/test/helpers.mjs';
import { campaigns as realCampaigns } from '../../../netlify/functions/lead/campaigns.mjs';

const O = core.OPTIONS;
const GOOD = {
  campaign: 'uk-family-law',
  practice_areas: 'Family',
  turnover_band: O.turnover[2],
  first_year_value: O.worth[2],
  reply_one_day: O.reply[0],
  company_name: 'Bridgewater Law LLP',
  company_website: 'www.bridgewater-law.co.uk',
  first_name: 'Tom',
  last_name: 'Reid',
  email: 'tom@bridgewater-law.co.uk',
  mobile: '',
  meeting_goal: '',
  lead_id: 'l_law0001',
  page_slug: 'uk-family-law',
  consent: 'accepted',
};

function lawRig(over = {}) {
  const r = rig(over);
  const base = realCampaigns['uk-family-law'];
  r.campaigns['uk-family-law'] = Object.assign({}, base, {
    cfg: Object.assign({}, base.cfg, { live: over.live !== false, legal: { registerCheck: over.registerCheck !== undefined ? over.registerCheck : Boolean(r.env.COMPANIES_HOUSE_API_KEY) } }),
  });
  return r;
}
const go = async (over, fields, opts) => {
  const r = lawRig(over);
  const res = await r.handler(post(fields, opts), { ip: '203.0.113.9' });
  return { r, res, body: res.headers.get('content-type').includes('json') ? await bodyOf(res) : await res.text() };
};

test('law form: seven steps, one asked only after "Under £1m", no question ticked beforehand', () => {
  assert.deepEqual(core.STEPS.map((x) => x.id), ['area', 'turnover', 'budget', 'worth', 'reply', 'firm', 'details']);
  assert.ok(core.STEPS.every((x) => !x.preselect));
  assert.deepEqual(core.STEPS[2].when, { field: 'turnover_band', values: ['Under £1m'] });
  assert.ok(!/\d/.test(core.STEPS[2].help), 'the line about commission carries no number');
  assert.equal(core.validate(GOOD).ok, true, 'mobile and the meeting question may be left empty');
  assert.deepEqual(core.validate({}).errors, {
    practice_areas: core.MSG.choice, turnover_band: core.MSG.choice, first_year_value: core.MSG.choice, reply_one_day: core.MSG.choice,
    company_name: core.MSG.required, company_website: core.MSG.url,
    first_name: core.MSG.required, last_name: core.MSG.required, email: core.MSG.email,
  });
  assert.equal(core.validate(Object.assign({}, GOOD, { company_website: 'no website' })).errors.company_website, core.MSG.url);
  assert.ok(core.validate(Object.assign({}, GOOD, { practice_areas: 'Family, Employment' })).errors.practice_areas, 'one area only');
});

test('law form: the budget question is required after "Under £1m" and ignored otherwise', () => {
  const small = Object.assign({}, GOOD, { turnover_band: O.turnover[0] });
  assert.equal(core.validate(small).errors.low_turnover_budget, core.MSG.choice, 'asked and not answered');
  assert.equal(core.validate(Object.assign({}, small, { low_turnover_budget: 'Maybe' })).errors.low_turnover_budget, core.MSG.choice);
  const yes = core.validate(Object.assign({}, small, { low_turnover_budget: O.budget[0] }));
  assert.equal(yes.ok, true);
  assert.equal(yes.values.low_turnover_budget, O.budget[0]);
  const larger = core.validate(Object.assign({}, GOOD, { low_turnover_budget: O.budget[1] }));
  assert.equal(larger.ok, true, 'a stale answer from a turnover changed back is not an error');
  assert.equal(larger.values.low_turnover_budget, '', 'and it is not kept');
  assert.equal(core.applies(core.STEPS[2], (n) => small[n]), true);
  assert.equal(core.applies(core.STEPS[2], (n) => GOOD[n]), false);
  assert.ok(core.FIELDS.includes('low_turnover_budget'));
});

test('law routing: fit, review and not a fit', () => {
  const v = core.validate(GOOD).values;
  const un = { check: 'unchecked', reasons: [] };
  const d = (patch, ch = un) => route.decide(Object.assign({}, v, patch), ch);
  const T = O.turnover, B = O.budget;
  assert.deepEqual(d({}), { route: 'fit', reasons: ['turnover_2m_plus', 'register_not_used'] });
  assert.deepEqual(d({ turnover_band: T[1] }).reasons, ['turnover_1m_2m', 'register_not_used']);
  assert.deepEqual(d({ turnover_band: T[0], low_turnover_budget: B[0] }), { route: 'fit', reasons: ['turnover_under_1m_budget_2k', 'register_not_used'] });
  for (const b of [B[1], '']) assert.deepEqual(d({ turnover_band: T[0], low_turnover_budget: b }), { route: 'not_a_fit', reasons: ['turnover_below_1m', 'budget_2k_no'] });
  assert.deepEqual(d({ practice_areas: 'Personal injury' }), { route: 'not_a_fit', reasons: ['personal_injury_only'] });
  assert.deepEqual(d({ turnover_band: T[5] }), { route: 'review', reasons: ['turnover_not_stated'] });
  assert.deepEqual(d({ first_year_value: O.worth[0] }), { route: 'review', reasons: ['value_under_2k'] });
  assert.deepEqual(d({ reply_one_day: O.reply[1] }), { route: 'review', reasons: ['reply_over_one_day'] });
  assert.equal(d({ turnover_band: T[0], low_turnover_budget: B[1], reply_one_day: O.reply[1] }).route, 'not_a_fit', 'a no wins over a review');
  assert.equal(d({}, { check: 'not_found', reasons: [] }).route, 'review');
  assert.equal(route.needsRegistry(Object.assign({}, v, { turnover_band: T[0], low_turnover_budget: B[1] })), false);
  assert.equal(route.needsRegistry(v), true);
});

test('law endpoint: under £1m with the £2,000 a month books; without it is not a fit; the answer is kept with the lead, not sent as a key', async () => {
  const small = Object.assign({}, GOOD, { turnover_band: O.turnover[0] });
  const yes = await go({ env: { COMPANIES_HOUSE_API_KEY: undefined } }, Object.assign({}, small, { low_turnover_budget: O.budget[0], lead_id: 'l_lawyes1' }));
  assert.equal(yes.body.route, 'fit');
  const z = yes.r.of('zapier')[0].body;
  assert.equal(z.route_reason, 'turnover_under_1m_budget_2k, register_not_used');
  assert.ok(!('low_turnover_budget' in z), 'not a payload key');
  assert.equal(yes.r.blobs.leads()[0].values.low_turnover_budget, O.budget[0], 'stored with the lead');
  const no = await go({ env: { COMPANIES_HOUSE_API_KEY: undefined } }, Object.assign({}, small, { low_turnover_budget: O.budget[1], lead_id: 'l_lawno01' }));
  assert.equal(no.body.route, 'not_a_fit');
  assert.equal(no.r.of('zapier')[0].body.route_reason, 'turnover_below_1m, budget_2k_no');
  const missing = await go({ env: { COMPANIES_HOUSE_API_KEY: undefined } }, Object.assign({}, small, { lead_id: 'l_lawmis1' }));
  assert.equal(missing.res.status, 422);
  assert.deepEqual(missing.body.errors, { low_turnover_budget: core.MSG.choice });
});

test('law endpoint: a fit with no register check books and Zapier gets the area, with the questions no longer asked sent empty', async () => {
  const { r, res, body } = await go({ env: { COMPANIES_HOUSE_API_KEY: undefined } }, GOOD);
  assert.equal(res.status, 200);
  assert.equal(body.route, 'fit');
  assert.equal(body.next, '/g/uk-family-law/book/?lead_id=l_law0001');
  const z = r.of('zapier')[0].body;
  assert.equal(z.campaign, 'uk-law-firms'); // Zap 1 handles family under the law entry (payload.mjs ZAP_CAMPAIGN)
  assert.equal(z.practice_areas, 'Family');
  for (const k of ['sra_number', 'trading_years', 'employees_or_fee_earners', 'marketing_spend', 'decision_maker', 'capacity', 'job_title', 'meeting_goal']) assert.equal(z[k], '', k);
  assert.ok(!('reply_one_day' in z));
  assert.equal(r.blobs.leads()[0].values.reply_one_day, O.reply[0], 'stored with the lead');
  assert.equal(z.specialties, '', 'the health keys are sent empty');
  assert.equal(r.of('capi').length, 1);
});

test('law endpoint: personal injury alone is not a fit, goes to the archive and Meta is not told', async () => {
  const { r, body } = await go({ env: { COMPANIES_HOUSE_API_KEY: undefined } }, Object.assign({}, GOOD, { practice_areas: 'Personal injury' }));
  assert.equal(body.route, 'not_a_fit');
  assert.equal(r.of('zapier')[0].body.route_reason, 'personal_injury_only');
  assert.equal(r.of('capi').length, 0);
});

test('law endpoint: while not live, every post is refused', async () => {
  const { res } = await go({ live: false }, GOOD);
  assert.equal(res.status, 503);
});

test('law pages: built, noindex, no firm names, the payment text and the clips', () => {
  const dir = join(ROOT, 'public', 'g', 'uk-family-law');
  for (const p of ['index.html', 'book/index.html', 'takk/index.html', 'review/index.html', 'not-now/index.html', 'not-a-fit/index.html', 'privacy/index.html', 'terms/index.html']) {
    assert.ok(existsSync(join(dir, p)), p + ' is built');
    assert.match(readFileSync(join(dir, p), 'utf8'), /<meta name="robots" content="noindex,nofollow">/);
  }
  const html = readFileSync(join(dir, 'index.html'), 'utf8');
  const t = visible(html);
  assert.ok(!/Judicia|Campbell|Nova Law|Cedra|RSM/.test(t), 'no firm is named until figures and permission are in');
  assert.ok(!/class="cc"/.test(html), 'no case cards');
  assert.match(t, /We invoice when one of them instructs you/);
  for (const m of html.matchAll(/(?:src|data-clip)="(\/g\/_assets\/film\/[^"]+)"/g)) assert.ok(existsSync(join(ROOT, 'public', m[1])), m[1]);
  assert.ok(!/Companies House|SRA register/.test(t), 'no register check is promised');
  assert.equal((html.match(/type="radio" name="practice_areas"/g) || []).length, O.areas.length);
});
