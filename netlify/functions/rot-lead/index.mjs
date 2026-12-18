/**
 * POST /api/rot-lead
 *
 * The quote form on the campaign pages for the ROT companies in Servicealliansen
 * (Emberland, Alfa Malermester, Mester Blikk og Tak). Built on the same principles as
 * /api/lead for the UK funnels:
 *
 *  1. read the post (JSON from the page's script, or a plain form post without it)
 *  2. stop the obvious spam: a hidden field, an hourly limit per address
 *  3. validate with the same code the browser ran (g/_rot/core.mjs)
 *  4. STORE THE LEAD in Netlify Blobs (store "rot-leads"). Nothing below can lose it.
 *  5. send it on: e-mail straight to the company (Elevate in copy) through Microsoft 365.
 *     No Zapier and no Google Sheet: the lead stays in the EU (see deliver.mjs).
 *  6. answer. The visitor is told the request was received if it is stored or e-mailed.
 *
 * If the e-mail to the company fails, Elevate gets an alert at once, and the daily
 * reconciliation (rot-lead-reconcile) sends it again. If the lead can be neither stored nor
 * e-mailed, the visitor gets an honest error and keeps their answers.
 *
 * Environment: see deliver.mjs and ../lead/alert.mjs. LEAD_IP_SALT is shared with /api/lead.
 * The log carries a lead id, a company and a code. Never a name, a number or free text.
 */
import { createHash, randomUUID } from 'node:crypto';
import { createStore, hourOf } from '../lead/store.mjs';
import { sendAlert } from '../lead/alert.mjs';
import { validate, COMPANIES, tidy } from '../../../g/_rot/core.mjs';
import { deliverRot } from './deliver.mjs';
import { companies } from './companies.mjs';

const MAX_BODY = 32 * 1024;
const BUDGET_MS = 8000;
const RATE_LIMIT_PER_HOUR = 10;
const LEAD_ID_RE = /^[A-Za-z0-9_-]{8,64}$/;
const CAMPAIGN_RE = /^(jan|mar)27$/;
const TRACKING = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'fbclid', 'referrer', 'consent'];
const HONEYPOT = 'nettside';

const SECURITY = {
  'Cache-Control': 'no-store',
  'X-Robots-Tag': 'noindex, nofollow',
  'X-Content-Type-Options': 'nosniff',
};

export function createHandler(deps = {}) {
  const env = deps.env || (() => process.env);
  const doFetch = deps.fetch || globalThis.fetch;
  const nowFn = deps.now || (() => new Date());
  const uuid = deps.uuid || (() => randomUUID());
  const sleep = deps.sleep || ((ms) => new Promise((r) => setTimeout(r, ms)));
  const log = deps.log || ((o) => console.log(JSON.stringify(Object.assign({ evt: 'rot-lead' }, o))));
  const makeStore = deps.store || (() => createStore({ name: 'rot-leads' }));
  const alert = deps.alert || ((m) => sendAlert(Object.assign({ env: env(), fetch: doFetch }, m)));

  const json = (status, obj) => new Response(JSON.stringify(obj), {
    status, headers: Object.assign({ 'Content-Type': 'application/json; charset=utf-8' }, SECURITY),
  });
  const html = (status, body) => new Response(
    `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta name="robots" content="noindex"><title>Forespørsel</title><body style="font-family:sans-serif;max-width:36em;margin:3em auto;padding:0 1em;line-height:1.5">${body}</body>`,
    { status, headers: Object.assign({ 'Content-Type': 'text/html; charset=utf-8' }, SECURITY) });

  async function safe(label, fn, fallback) {
    try { return await fn(); } catch (err) { log({ code: label + '_error' }); return fallback; }
  }

  return async function handler(req) {
    if (req.method !== 'POST') return new Response('Method Not Allowed', { status: 405, headers: Object.assign({ Allow: 'POST' }, SECURITY) });
    const deadline = nowFn().getTime() + BUDGET_MS;
    const wantsJson = /application\/json/i.test(req.headers.get('accept') || '');
    try {
      return await handle(req, deadline, wantsJson);
    } catch (err) {
      log({ code: 'unhandled' });
      return wantsJson ? json(500, { ok: false, error: 'unavailable' }) : html(500, '<p>Noe gikk galt. Ring oss gjerne i stedet.</p>');
    }
  };

  async function handle(req, deadline, wantsJson) {
    /* 1. read */
    const len = Number(req.headers.get('content-length') || 0);
    if (len > MAX_BODY) return json(413, { ok: false, error: 'too_large' });
    let text;
    try { text = await req.text(); } catch (e) { return json(400, { ok: false, error: 'unreadable' }); }
    if (text.length > MAX_BODY) return json(413, { ok: false, error: 'too_large' });
    const type = req.headers.get('content-type') || '';
    let get;
    if (/application\/json/i.test(type)) {
      let o;
      try { o = JSON.parse(text); } catch (e) { return json(400, { ok: false, error: 'bad_json' }); }
      if (!o || typeof o !== 'object' || Array.isArray(o)) return json(400, { ok: false, error: 'bad_json' });
      get = (n) => (typeof o[n] === 'string' || typeof o[n] === 'number' ? o[n] : null);
    } else if (/application\/x-www-form-urlencoded/i.test(type)) {
      const p = new URLSearchParams(text);
      get = (n) => p.get(n);
    } else {
      return json(415, { ok: false, error: 'unsupported_type' });
    }

    const company = tidy(get('selskap'), 20);
    if (COMPANIES.indexOf(company) === -1 || !companies[company]) return json(400, { ok: false, error: 'unknown_company' });
    const rawId = tidy(get('lead_id'), 64);
    const leadId = LEAD_ID_RE.test(rawId) ? rawId : uuid();
    const campaign = CAMPAIGN_RE.test(tidy(get('kampanje'), 10)) ? tidy(get('kampanje'), 10) : 'ukjent';
    const e = env();
    const st = await safe('store_open', () => makeStore(), null);

    /* 2. spam */
    if (tidy(get(HONEYPOT), 200)) {
      log({ code: 'honeypot', lead_id: leadId, company });
      return wantsJson ? json(200, { ok: true, lead_id: leadId }) : html(200, '<p>Takk, vi tar kontakt med deg.</p>');
    }
    const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || '';
    if (st && ip) {
      const ipHash = createHash('sha256').update((e.LEAD_IP_SALT || 'elevate-leads') + ip).digest('hex').slice(0, 32);
      const allowed = await safe('rate', () => st.rateHit({ ipHash: 'rot-' + ipHash, hour: hourOf(nowFn()), limit: RATE_LIMIT_PER_HOUR }), true);
      if (!allowed) { log({ code: 'rate_limited', company }); return json(429, { ok: false, error: 'rate_limited' }); }
    }

    /* 3. validate */
    const { values, errors } = validate(company, get);
    if (Object.keys(errors).length) {
      log({ code: 'invalid', lead_id: leadId, company, fields: Object.keys(errors) });
      return wantsJson
        ? json(422, { ok: false, error: 'invalid', errors })
        : html(422, '<p>Noen felt mangler: ' + Object.values(errors).join(' ') + '</p><p><a href="javascript:history.back()">Gå tilbake</a></p>');
    }
    const tracking = {};
    TRACKING.forEach((k) => { const v = tidy(get(k), 300); if (v) tracking[k] = v; });

    /* 4. store */
    const rec = { lead_id: leadId, company, campaign, received_at: nowFn().toISOString(), values, tracking, delivery: {} };
    let stored = false;
    if (st) {
      const made = await safe('store', () => st.createLead(rec), null);
      if (made && made.created === false) {
        log({ code: 'duplicate', lead_id: leadId, company });
        return wantsJson ? json(200, { ok: true, lead_id: leadId, duplicate: true }) : html(200, '<p>Takk, vi tar kontakt med deg.</p>');
      }
      stored = !!made;
    }

    /* 5. deliver */
    const r = await deliverRot({ rec, env: e, fetch: doFetch, sleep, now: nowFn, deadline });
    if (stored) await safe('save', () => st.saveLead(rec), null);
    log({ code: 'received', lead_id: leadId, company, campaign, stored, email: r.email });

    if (!r.email) {
      await safe('alert', () => alert({
        subject: `ROT-lead ikke sendt til selskapet: ${companies[company].name}`,
        text: `lead_id: ${leadId}\nselskap: ${companies[company].name}\nkampanje: ${campaign}\nfeil: ${rec.delivery.email.error}\n\n` +
          (stored
            ? 'Leadet er lagret og sendes på nytt av den daglige sjekken (07:00 UTC). Ring selskapet hvis det haster: kunden venter på svar.'
            : 'Leadet kunne IKKE lagres heller. Besøkende fikk feilmelding og har svarene på skjermen.'),
      }), null);
    }

    /* 6. answer */
    if (!stored && !r.email) {
      return wantsJson ? json(503, { ok: false, error: 'unavailable' }) : html(503, '<p>Vi fikk ikke tatt imot forespørselen. Ring oss gjerne i stedet.</p>');
    }
    return wantsJson ? json(200, { ok: true, lead_id: leadId }) : html(200, '<p>Takk, vi tar kontakt med deg.</p>');
  }
}

export default createHandler();
// Frankfurt, so the form data is processed in the EU (needs a Netlify plan with region choice).
export const config = { path: '/api/rot-lead', region: 'fra' };
