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
    if (/login\.microsoftonline/.test(url)) {
      calls.push({ url, body: opts.body, headers: opts.headers });
      const t = plan.token == null ? 200 : plan.token;
      if (t === 'throw') throw new TypeError('network');
      return new Response(JSON.stringify({ access_token: 'tok' }), { status: t });
    }
    calls.push({ url, body: JSON.parse(opts.body), headers: opts.headers });
    const status = typeof plan.email === 'function' ? plan.email() : plan.email;
    if (status === 'throw') throw new TypeError('network');
    return new Response(null, { status });
  };
  fn.calls = calls;
  return fn;
}

const ENV = { M365_TENANT_ID: 't', M365_CLIENT_ID: 'c', M365_CLIENT_SECRET: 's', ROT_LEAD_EMAIL_FROM: 'leads@elevatemarketing.no' };
const graph = (c) => /graph\.microsoft\.com/.test(c.url);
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

function setup(plan = { email: 202 }, env = ENV) {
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

test('happy path: stored, e-mailed to company via Microsoft 365, no Zapier', async () => {
  const { h, store, fetch, alerts } = setup();
  const res = await h(post(GOOD));
  assert.equal(res.status, 200);
  const rec = store.leads.get('abcdefgh1234');
  assert.equal(rec.delivery.email.state, 'ok');
  assert.equal(rec.delivery.email.via, 'm365');
  assert.equal(rec.delivery.sheet, undefined);
  const mail = fetch.calls.find(graph);
  assert.match(mail.url, /users\/leads%40elevatemarketing\.no\/sendMail$/);
  assert.equal(mail.headers.Authorization, 'Bearer tok');
  assert.deepEqual(mail.body.message.toRecipients, [{ emailAddress: { address: 'jeb@mbt-as.no' } }]);
  assert.deepEqual(mail.body.message.replyTo, [{ emailAddress: { address: 'kari@example.no' } }]);
  assert.ok(!fetch.calls.some((c) => /zapier|resend/.test(c.url)));
  assert.equal(alerts.length, 0);
});

test('plain form post works without script', async () => {
  const store = memStore();
  const res = await createHandler({ env: () => ENV, fetch: fakeFetch({ email: 202 }), store: () => store, sleep: async () => {}, log: () => {}, alert: async () => {} })(
    new Request('https://getelevateleads.com/api/rot-lead', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(GOOD).toString() }));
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
  assert.equal(fetch.calls.filter(graph).length, 1);
});

test('e-mail fails: visitor still told ok, Elevate alerted without personal data', async () => {
  const { h, store, alerts } = setup({ email: 500 });
  const res = await h(post(GOOD));
  assert.equal(res.status, 200);
  assert.equal(store.leads.get('abcdefgh1234').delivery.email.state, 'failed');
  assert.equal(alerts.length, 1);
  assert.doesNotMatch(alerts[0].text, /Kari|912|example/);
});

test('token refused: e-mail failed with a clear error', async () => {
  const { h, store } = setup({ token: 401, email: 202 });
  await h(post(GOOD));
  assert.equal(store.leads.get('abcdefgh1234').delivery.email.error, 'token_http_401');
});

test('not configured: nothing is sent, e-mail marked not_configured', async () => {
  const { h, store, fetch } = setup({ email: 202 }, {});
  await h(post(GOOD));
  assert.equal(fetch.calls.length, 0);
  assert.equal(store.leads.get('abcdefgh1234').delivery.email.error, 'not_configured');
});

test('storage down and e-mail down: honest 503', async () => {
  const h = createHandler({ env: () => ENV, fetch: fakeFetch({ email: 'throw', token: 'throw' }), store: () => { throw new Error('blobs'); }, sleep: async () => {}, log: () => {}, alert: async () => {} });
  const res = await h(post(GOOD));
  assert.equal(res.status, 503);
});

test('unknown company is refused', async () => {
  const { h } = setup();
  const res = await h(post(Object.assign({}, GOOD, { selskap: 'nope' })));
  assert.equal(res.status, 400);
});

test('reconcile: resends a failed e-mail once, then leaves it', async () => {
  let emailStatus = 500;
  const { h, store, fetch } = setup({ email: () => emailStatus });
  await h(post(GOOD));
  emailStatus = 202;
  const alerts = [];
  const run = createReconciler({ env: () => ENV, fetch, store: () => store, sleep: async () => {}, log: () => {}, alert: async (m) => alerts.push(m) });
  assert.equal((await run()).retried, 1);
  assert.equal(store.leads.get('abcdefgh1234').delivery.email.state, 'ok');
  assert.equal((await run()).retried, 0);
  assert.equal(alerts.length, 0);
});

test('reconcile: still failing is reported; sweep uses 30 days', async () => {
  const { h, store, fetch } = setup({ email: 500 });
  await h(post(GOOD));
  let days;
  store.sweep = async (o) => { days = o.retentionDays; return 0; };
  const alerts = [];
  const r = await createReconciler({ env: () => ENV, fetch, store: () => store, sleep: async () => {}, log: () => {}, alert: async (m) => alerts.push(m) })();
  assert.equal(r.problems.length, 1);
  assert.equal(alerts.length, 1);
  assert.equal(days, 30);
});

test('both functions run in Frankfurt', async () => {
  const a = await import('./index.mjs');
  const b = await import('../rot-lead-reconcile/index.mjs');
  assert.equal(a.config.region, 'fra');
  assert.equal(b.config.region, 'fra');
});

test('personal data is removed from storage after delivery, kept on failure', async () => {
  const { deliverRot } = await import('./deliver.mjs');
  const now = () => new Date('2026-12-18T12:00:00Z');
  const mk = () => ({ lead_id: 'x', company: 'mbt', campaign: 'c', received_at: 'r',
    values: { navn: 'Ola', telefon: '99999999', epost: 'o@x.no' }, tracking: { gclid: 'g' }, delivery: {} });
  const ok = mk();
  await deliverRot({ rec: ok, env: ENV, now, fetch: fakeFetch({ token: 200, email: 202 }) });
  assert.deepEqual(ok.values, {});
  assert.equal(ok.tracking, undefined);
  assert.equal(ok.company, 'mbt');
  assert.equal(ok.delivery.email.state, 'ok');
  const bad = mk();
  await deliverRot({ rec: bad, env: ENV, now, fetch: fakeFetch({ token: 200, email: 500 }) });
  assert.equal(bad.values.navn, 'Ola');
});
