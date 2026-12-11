// node --test netlify/functions/rot-lead/rot-lead.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHandler } from './index.mjs';
import { createReconciler } from '../rot-lead-reconcile/index.mjs';
import { validate } from '../../../g/_rot/core.mjs';

function memStore() {
  const leads = new Map();
  const days = new Map();
  const rl = new Map();
  return {
    leads,
    async createLead(rec) {
      if (leads.has(rec.lead_id)) return { created: false };
      leads.set(rec.lead_id, structuredClone(rec));
      const d = rec.received_at.slice(0, 10);
      days.set(d, (days.get(d) || []).concat(rec.lead_id));
      return { created: true };
    },
    async getLead(id) { return structuredClone(leads.get(id)); },
    async saveLead(rec) { leads.set(rec.lead_id, structuredClone(rec)); },
    async listDay(d) { return days.get(d) || []; },
    async rateHit({ ipHash, hour, limit }) { const k = hour + ipHash; const n = rl.get(k) || 0; if (n >= limit) return false; rl.set(k, n + 1); return true; },
    async sweep() { return 0; },
  };
}

function fakeFetch(plan) {
  const calls = [];
  const fn = async (url, opts) => {
    calls.push({ url, body: JSON.parse(opts.body), headers: opts.headers });
    const which = /resend/.test(url) ? 'email' : 'sheet';
    const status = typeof plan[which] === 'function' ? plan[which]() : plan[which];
    if (status === 'throw') throw new TypeError('network');
    return new Response('{}', { status });
  };
  fn.calls = calls;
  return fn;
}

const ENV = { RESEND_API_KEY: 'k', ROT_LEAD_EMAIL_FROM: 'leads@elevatemarketing.no', ROT_LEAD_HOOK: 'https://hooks.zapier.com/x' };
const GOOD = {
  selskap: 'mbt', kampanje: 'jan27', lead_id: 'abcdefgh1234', kundetype: 'borettslag',
  beskrivelse: 'Takkontroll for to blokker', adresse: 'Lier', firma: 'Lier Borettslag',
  navn: 'Kari Nordmann', telefon: '912 34 567', epost: 'kari@example.no', utm_source: 'google',
};

function post(body, type = 'application/json') {
  return new Request('https://getelevateleads.com/api/rot-lead', {
    method: 'POST',
    headers: { 'content-type': type, accept: 'application/json', 'x-nf-client-connection-ip': '1.2.3.4' },
    body: type === 'application/json' ? JSON.stringify(body) : new URLSearchParams(body).toString(),
  });
}

function setup(plan = { email: 200, sheet: 200 }, env = ENV) {
  const store = memStore();
  const fetch = fakeFetch(plan);
  const alerts = [];
  const h = createHandler({ env: () => env, fetch, store: () => store, sleep: async () => {}, log: () => {}, alert: async (m) => alerts.push(m) });
  return { h, store, fetch, alerts };
}

test('core: valid answers pass, phone is normalised', () => {
  const { values, errors } = validate('mbt', (k) => GOOD[k]);
  assert.deepEqual(errors, {});
  assert.equal(values.telefon, '+4791234567');
});

test('core: wrong kundetype for the company is rejected', () => {
  const { errors } = validate('alfa', (k) => (k === 'kundetype' ? 'privat' : GOOD[k]));
  assert.ok(errors.kundetype);
});

test('happy path: stored, e-mailed to company, row to sheet', async () => {
  const { h, store, fetch, alerts } = setup();
  const res = await h(post(GOOD));
  assert.equal(res.status, 200);
  const rec = store.leads.get('abcdefgh1234');
  assert.equal(rec.delivery.email.state, 'ok');
  assert.equal(rec.delivery.sheet.state, 'ok');
  const mail = fetch.calls.find((c) => /resend/.test(c.url));
  assert.deepEqual(mail.body.to, ['erlend@elevatemarketing.no']); // no company contact yet: Elevate gets it
  assert.equal(mail.body.reply_to, 'kari@example.no');
  assert.equal(mail.headers['Idempotency-Key'], 'rot-abcdefgh1234');
  const row = fetch.calls.find((c) => /zapier/.test(c.url)).body;
  assert.equal(row.selskap, 'mbt');
  assert.equal(row.utm_source, 'google');
  assert.equal(alerts.length, 0);
});

test('plain form post works without script', async () => {
  const { h, store } = setup();
  const req = post(GOOD, 'application/x-www-form-urlencoded');
  const res = await createHandler({ env: () => ENV, fetch: fakeFetch({ email: 200, sheet: 200 }), store: () => store, sleep: async () => {}, log: () => {}, alert: async () => {} })(
    new Request(req.url, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(GOOD).toString() }));
  assert.equal(res.status, 200);
  assert.match(await res.text(), /Takk/);
});

test('invalid answers: 422 with field errors, nothing stored', async () => {
  const { h, store } = setup();
  const res = await h(post(Object.assign({}, GOOD, { telefon: '12' })));
  assert.equal(res.status, 422);
  assert.ok((await res.json()).errors.telefon);
  assert.equal(store.leads.size, 0);
});

test('honeypot: answered as success, nothing stored or sent', async () => {
  const { h, store, fetch } = setup();
  const res = await h(post(Object.assign({}, GOOD, { nettside: 'http://spam' })));
  assert.equal(res.status, 200);
  assert.equal(store.leads.size, 0);
  assert.equal(fetch.calls.length, 0);
});

test('same lead_id twice: second is a duplicate, company mailed once', async () => {
  const { h, fetch } = setup();
  await h(post(GOOD));
  const res = await h(post(GOOD));
  assert.equal((await res.json()).duplicate, true);
  assert.equal(fetch.calls.filter((c) => /resend/.test(c.url)).length, 1);
});

test('e-mail fails: visitor still told ok, Elevate alerted, sheet still written', async () => {
  const { h, store, alerts } = setup({ email: 500, sheet: 200 });
  const res = await h(post(GOOD));
  assert.equal(res.status, 200);
  assert.equal(store.leads.get('abcdefgh1234').delivery.email.state, 'failed');
  assert.equal(alerts.length, 1);
  assert.doesNotMatch(alerts[0].text, /Kari|912|example/); // no personal data in the alert
});

test('Zapier down: e-mail still goes, lead stored with sheet failed', async () => {
  const { h, store } = setup({ email: 200, sheet: 503 });
  const res = await h(post(GOOD));
  assert.equal(res.status, 200);
  const d = store.leads.get('abcdefgh1234').delivery;
  assert.equal(d.email.state, 'ok');
  assert.equal(d.sheet.state, 'failed');
});

test('storage down and e-mail down: honest 503', async () => {
  const fetch = fakeFetch({ email: 'throw', sheet: 'throw' });
  const h = createHandler({ env: () => ENV, fetch, store: () => { throw new Error('blobs'); }, sleep: async () => {}, log: () => {}, alert: async () => {} });
  const res = await h(post(GOOD));
  assert.equal(res.status, 503);
});

test('unknown company is refused', async () => {
  const { h } = setup();
  const res = await h(post(Object.assign({}, GOOD, { selskap: 'nope' })));
  assert.equal(res.status, 400);
});

test('reconcile: resends only the failed channel', async () => {
  let emailStatus = 500;
  const { h, store, fetch } = setup({ email: () => emailStatus, sheet: 200 });
  await h(post(GOOD));
  emailStatus = 200;
  const alerts = [];
  const run = createReconciler({ env: () => ENV, fetch, store: () => store, sleep: async () => {}, log: () => {}, alert: async (m) => alerts.push(m) });
  const before = fetch.calls.length;
  const r = await run();
  assert.equal(r.retried, 1);
  const newCalls = fetch.calls.slice(before);
  assert.equal(newCalls.length, 1);
  assert.match(newCalls[0].url, /resend/);
  assert.equal(store.leads.get('abcdefgh1234').delivery.email.state, 'ok');
  assert.equal(alerts.length, 0);
});

test('reconcile: still failing is reported', async () => {
  const { h, store, fetch } = setup({ email: 500, sheet: 200 });
  await h(post(GOOD));
  const alerts = [];
  const r = await createReconciler({ env: () => ENV, fetch, store: () => store, sleep: async () => {}, log: () => {}, alert: async (m) => alerts.push(m) })();
  assert.equal(r.problems.length, 1);
  assert.equal(alerts.length, 1);
});

test('no Resend key: e-mail rides the Zapier hook, one call, both channels ok', async () => {
  const { h, store, fetch } = setup({ email: 500, sheet: 200 }, { ROT_LEAD_HOOK: 'https://hooks.zapier.com/x' });
  const res = await h(post(GOOD));
  assert.equal(res.status, 200);
  assert.equal(fetch.calls.length, 1);
  assert.ok(!fetch.calls.some((c) => /resend/.test(c.url)));
  const p = fetch.calls[0].body;
  assert.equal(p.email_to, 'erlend@elevatemarketing.no');
  assert.equal(p.email_reply_to, 'kari@example.no');
  assert.match(p.email_subject, /Kari Nordmann/);
  const rec = store.leads.get('abcdefgh1234');
  assert.equal(rec.delivery.email.state, 'ok');
  assert.equal(rec.delivery.email.via, 'zapier');
});

test('no Resend key and hook down: both channels failed, alert raised', async () => {
  const { h, store, alerts } = setup({ email: 200, sheet: 500 }, { ROT_LEAD_HOOK: 'https://hooks.zapier.com/x' });
  await h(post(GOOD));
  const rec = store.leads.get('abcdefgh1234');
  assert.equal(rec.delivery.email.state, 'failed');
  assert.equal(rec.delivery.sheet.state, 'failed');
  assert.equal(alerts.length, 1);
});
