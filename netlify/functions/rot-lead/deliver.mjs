/**
 * Sends a stored ROT lead on, through two independent channels:
 *
 *   email  straight to the company's contact (Elevate in copy) via Resend. This is the one that
 *          matters: it is how the company learns that someone wants a quote. It does not go
 *          through Zapier, so a Zapier fault cannot keep a lead from the company.
 *   sheet  to a Zapier Catch Hook that appends a row to the Google Sheet (backlog and backup).
 *
 * Each channel's outcome is recorded on the lead (rec.delivery.email / .sheet). A channel that
 * failed is retried by the daily reconciliation (netlify/functions/rot-lead-reconcile). A channel
 * already "ok" is never sent again, so a retry does not e-mail the company twice.
 *
 * Without RESEND_API_KEY the e-mail goes through Zapier instead: the hook payload carries the
 * finished message (email_to, email_cc, email_subject, email_html, email_reply_to) and the Zap sends
 * it from Elevate's Outlook after adding the sheet row. The e-mail channel then shares the sheet
 * channel's outcome, so the two are retried together and the company is never mailed twice.
 *
 * Environment (Netlify, scope Functions):
 *   RESEND_API_KEY        shared with alert.mjs
 *   ROT_LEAD_EMAIL_FROM   sender on a domain verified in Resend; falls back to ALERT_EMAIL_FROM
 *   ROT_LEAD_HOOK         Zapier Catch Hook for the sheet
 */
import { deliverToZapier } from '../lead/deliver.mjs';
import { companies, recipients } from './companies.mjs';

const LABEL = {
  naering: 'Næringslokale', borettslag: 'Borettslag eller sameie', privat: 'Privat bolig',
  forvalter: 'Forvalter eller gårdeier', annet: 'Annet',
};

function esc(s) {
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

export function sheetRow(rec) {
  const v = rec.values;
  const t = rec.tracking || {};
  return {
    lead_id: rec.lead_id,
    mottatt: rec.received_at,
    selskap: rec.company,
    kampanje: rec.campaign,
    kundetype: LABEL[v.kundetype] || v.kundetype,
    navn: v.navn, firma: v.firma, telefon: v.telefon, epost: v.epost, adresse: v.adresse,
    antall: v.antall, beskrivelse: v.beskrivelse,
    utm_source: t.utm_source || '', utm_campaign: t.utm_campaign || '', utm_content: t.utm_content || '',
    gclid: t.gclid || '', fbclid: t.fbclid || '',
  };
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
  const text = 'Ny forespørsel fra kampanjesiden. Ring kunden innen én arbeidsdag, det er lovet på siden.\n\n' +
    rows.map((r) => `${r[0]}: ${r[1]}`).join('\n') +
    `\n\nMottatt: ${rec.received_at}\nReferanse: ${rec.lead_id}\n\nSvar på denne e-posten for å skrive direkte til kunden.`;
  const html = '<p>Ny forespørsel fra kampanjesiden. <b>Ring kunden innen én arbeidsdag</b>, det er lovet på siden.</p>' +
    '<table cellpadding="6" style="border-collapse:collapse">' +
    rows.map((r) => `<tr><td style="color:#555">${esc(r[0])}</td><td><b>${esc(r[1]).replace(/\n/g, '<br>')}</b></td></tr>`).join('') +
    `</table><p style="color:#777;font-size:13px">Mottatt ${esc(rec.received_at)}. Referanse ${esc(rec.lead_id)}. Svar på denne e-posten for å skrive direkte til kunden.</p>`;
  const msg = { from, to, subject, text, html };
  if (cc.length) msg.cc = cc;
  if (v.epost) msg.reply_to = v.epost;
  return msg;
}

async function sendEmail({ rec, env, doFetch, timeoutMs = 4000 }) {
  const from = env.ROT_LEAD_EMAIL_FROM || env.ALERT_EMAIL_FROM;
  if (!env.RESEND_API_KEY || !from) return { ok: false, error: 'not_configured' };
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    const res = await doFetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: 'Bearer ' + env.RESEND_API_KEY,
        // Resend drops a second send with the same key, so a retry never mails the company twice.
        'Idempotency-Key': 'rot-' + rec.lead_id,
      },
      body: JSON.stringify(emailMessage(rec, from)),
      signal: ctl.signal,
    });
    return res.ok ? { ok: true } : { ok: false, error: 'http_' + res.status };
  } catch (e) {
    return { ok: false, error: e && e.name === 'AbortError' ? 'timeout' : 'network' };
  } finally {
    clearTimeout(timer);
  }
}

/**
 * Sends the channels that are not yet "ok". Mutates rec.delivery. Returns {email, sheet}
 * with true for a channel that is now delivered.
 */
export async function deliverRot({ rec, env, fetch: doFetch = globalThis.fetch, sleep, now, deadline }) {
  rec.delivery = rec.delivery || {};
  const d = rec.delivery;
  const at = () => now().toISOString();
  const jobs = [];

  const viaZapier = !env.RESEND_API_KEY;
  if (viaZapier) {
    if (d.sheet && d.sheet.state === 'ok' && d.email && d.email.state === 'ok') return { email: true, sheet: true };
    const hook = env.ROT_LEAD_HOOK || '';
    const m = emailMessage(rec, '');
    const payload = Object.assign(sheetRow(rec), {
      email_to: m.to.join(','), email_cc: (m.cc || []).join(','), email_subject: m.subject,
      email_html: m.html, email_reply_to: m.reply_to || '',
    });
    const r = hook
      ? await deliverToZapier({ url: hook, payload, fetch: doFetch, sleep, now: () => now().getTime(), deadline })
      : { ok: false, error: 'not_configured' };
    const st = { state: r.ok ? 'ok' : 'failed', error: r.ok ? '' : r.error, at: at() };
    d.sheet = Object.assign({}, st, { tries: ((d.sheet && d.sheet.tries) || 0) + 1 });
    d.email = Object.assign({}, st, { via: 'zapier', tries: ((d.email && d.email.tries) || 0) + 1 });
    return { email: r.ok, sheet: r.ok };
  }
  if (!d.email || d.email.state !== 'ok') {
    jobs.push(sendEmail({ rec, env, doFetch }).then((r) => {
      d.email = { state: r.ok ? 'ok' : 'failed', error: r.ok ? '' : r.error, tries: ((d.email && d.email.tries) || 0) + 1, at: at() };
    }));
  }
  if (!d.sheet || d.sheet.state !== 'ok') {
    const hook = env.ROT_LEAD_HOOK || '';
    jobs.push((hook
      ? deliverToZapier({ url: hook, payload: sheetRow(rec), fetch: doFetch, sleep, now: () => now().getTime(), deadline })
      : Promise.resolve({ ok: false, error: 'not_configured', attempts: 0 })
    ).then((r) => {
      d.sheet = { state: r.ok ? 'ok' : 'failed', error: r.ok ? '' : r.error, tries: ((d.sheet && d.sheet.tries) || 0) + 1, at: at() };
    }));
  }
  await Promise.all(jobs);
  return { email: d.email.state === 'ok', sheet: d.sheet.state === 'ok' };
}
