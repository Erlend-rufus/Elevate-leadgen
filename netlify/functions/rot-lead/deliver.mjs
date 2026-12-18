/**
 * Sends a stored ROT lead on to the company by e-mail, through Microsoft 365 (Microsoft Graph,
 * sendMail as Elevate's own mailbox). Data stays in the EU: the function runs in Netlify's
 * Frankfurt region (config.region in index.mjs) and Microsoft 365 is Elevate's EU tenant.
 * There is no Zapier and no Google Sheet in this flow (promised to Servicealliansen, 18.12.2026).
 *
 * The outcome is recorded on the lead (rec.delivery.email). A failed send is retried by the daily
 * reconciliation (netlify/functions/rot-lead-reconcile). A send already "ok" is never repeated.
 *
 * Environment (Netlify, scope Functions):
 *   M365_TENANT_ID, M365_CLIENT_ID, M365_CLIENT_SECRET  Entra app with application permission Mail.Send
 *   ROT_LEAD_EMAIL_FROM                                   mailbox the app sends as (in that tenant)
 */
import { companies, recipients } from './companies.mjs';

const LABEL = {
  naering: 'Næringslokale', borettslag: 'Borettslag eller sameie', privat: 'Privat bolig',
  forvalter: 'Forvalter eller gårdeier', annet: 'Annet',
};

function esc(s) {
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

export function emailMessage(rec, from) {
  const c = companies[rec.company] || { name: rec.company };
  const v = rec.values;
  const { to, cc } = recipients(c);
  const rows = [
    ['Navn', v.navn], ['Telefon', v.telefon], ['E-post', v.epost], ['Firma eller borettslag', v.firma],
    ['Adresse eller sted', v.adresse], ['Type bygg', LABEL[v.kundetype] || v.kundetype],
    ['Antall oppganger eller bygg', v.antall], ['Hva gjelder det', v.beskrivelse],
  ].filter((r) => r[1]);
  const subject = `Ny forespørsel fra kampanjen: ${v.navn}${v.adresse ? ', ' + v.adresse : ''}`;
  const text = 'Ny forespørsel fra kampanjesiden. Ta kontakt med kunden så raskt som mulig.\n\n' +
    rows.map((r) => `${r[0]}: ${r[1]}`).join('\n') +
    `\n\nMottatt: ${rec.received_at}\nReferanse: ${rec.lead_id}\n\nSvar på denne e-posten for å skrive direkte til kunden.`;
  const html = '<p>Ny forespørsel fra kampanjesiden. <b>Ta kontakt med kunden så raskt som mulig.</b></p>' +
    '<table cellpadding="6" style="border-collapse:collapse">' +
    rows.map((r) => `<tr><td style="color:#555">${esc(r[0])}</td><td><b>${esc(r[1]).replace(/\n/g, '<br>')}</b></td></tr>`).join('') +
    `</table><p style="color:#777;font-size:13px">Mottatt ${esc(rec.received_at)}. Referanse ${esc(rec.lead_id)}. Svar på denne e-posten for å skrive direkte til kunden.</p>`;
  const msg = { from, to, subject, text, html };
  if (cc.length) msg.cc = cc;
  if (v.epost) msg.reply_to = v.epost;
  return msg;
}

function addr(list) {
  return list.map((address) => ({ emailAddress: { address } }));
}

/** The Graph sendMail body for a lead. Exported for tests. */
export function graphMessage(rec) {
  const m = emailMessage(rec, '');
  const message = {
    subject: m.subject,
    body: { contentType: 'HTML', content: m.html },
    toRecipients: addr(m.to),
  };
  if (m.cc && m.cc.length) message.ccRecipients = addr(m.cc);
  if (m.reply_to) message.replyTo = addr([m.reply_to]);
  return { message, saveToSentItems: true };
}

async function timed(doFetch, url, init, timeoutMs) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    return await doFetch(url, Object.assign({}, init, { signal: ctl.signal }));
  } finally {
    clearTimeout(timer);
  }
}

async function sendEmail({ rec, env, doFetch, timeoutMs = 4000 }) {
  const from = env.ROT_LEAD_EMAIL_FROM;
  if (!env.M365_TENANT_ID || !env.M365_CLIENT_ID || !env.M365_CLIENT_SECRET || !from) {
    return { ok: false, error: 'not_configured' };
  }
  try {
    const tok = await timed(doFetch, `https://login.microsoftonline.com/${encodeURIComponent(env.M365_TENANT_ID)}/oauth2/v2.0/token`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({
        client_id: env.M365_CLIENT_ID, client_secret: env.M365_CLIENT_SECRET,
        scope: 'https://graph.microsoft.com/.default', grant_type: 'client_credentials',
      }).toString(),
    }, timeoutMs);
    if (!tok.ok) return { ok: false, error: 'token_http_' + tok.status };
    const { access_token: token } = await tok.json();
    if (!token) return { ok: false, error: 'token_missing' };
    const res = await timed(doFetch, `https://graph.microsoft.com/v1.0/users/${encodeURIComponent(from)}/sendMail`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
      body: JSON.stringify(graphMessage(rec)),
    }, timeoutMs);
    return res.ok ? { ok: true } : { ok: false, error: 'http_' + res.status };
  } catch (e) {
    return { ok: false, error: e && e.name === 'AbortError' ? 'timeout' : 'network' };
  }
}

/**
 * Sends the e-mail if it is not yet "ok". Mutates rec.delivery. Returns {email} with true when the
 * company has the lead.
 */
// Once the lead is in the company's inbox we keep only what we need to count
// leads and check tracking: id, company, campaign, time and delivery status.
export function redact(rec, now) {
  rec.values = {};
  delete rec.tracking;
  rec.redacted_at = now().toISOString();
}

export async function deliverRot({ rec, env, fetch: doFetch = globalThis.fetch, now }) {
  rec.delivery = rec.delivery || {};
  const d = rec.delivery;
  if (d.email && d.email.state === 'ok') return { email: true };
  const r = await sendEmail({ rec, env, doFetch });
  d.email = { state: r.ok ? 'ok' : 'failed', error: r.ok ? '' : r.error, via: 'm365', tries: ((d.email && d.email.tries) || 0) + 1, at: now().toISOString() };
  if (r.ok) redact(rec, now);
  return { email: r.ok };
}
