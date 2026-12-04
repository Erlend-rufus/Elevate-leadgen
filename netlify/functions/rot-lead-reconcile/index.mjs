/**
 * Daily check of the ROT leads, 07:10 UTC (after the UK reconciliation at 07:00).
 *
 *  1. Every lead from the last three days with an e-mail or sheet channel that is not "ok"
 *     is sent again. A channel already "ok" is skipped, and the e-mail carries an
 *     idempotency key, so the company never gets the same lead twice.
 *  2. Leads older than the retention period are deleted (store.sweep).
 *  3. Anything still failing is reported to Elevate. A clean day is only logged.
 */
import { createStore, dayOf } from '../lead/store.mjs';
import { sendAlert } from '../lead/alert.mjs';
import { deliverRot } from '../rot-lead/deliver.mjs';

const DAY = 86400000;
const START_NEW_UNTIL_MS = 20000;

export function createReconciler(deps = {}) {
  const env = deps.env || (() => process.env);
  const doFetch = deps.fetch || globalThis.fetch;
  const nowFn = deps.now || (() => new Date());
  const sleep = deps.sleep || ((ms) => new Promise((r) => setTimeout(r, ms)));
  const log = deps.log || ((o) => console.log(JSON.stringify(Object.assign({ evt: 'rot-lead-reconcile' }, o))));
  const makeStore = deps.store || (() => createStore({ name: 'rot-leads' }));
  const alert = deps.alert || ((m) => sendAlert(Object.assign({ env: env(), fetch: doFetch }, m)));

  return async function run() {
    const start = nowFn().getTime();
    const e = env();
    const st = makeStore();
    const problems = [];
    let retried = 0;

    for (let back = 0; back < 3; back++) {
      const day = dayOf(new Date(start - back * DAY));
      let ids = [];
      try { ids = await st.listDay(day); } catch (err) { problems.push(`Kunne ikke lese leads for ${day}.`); continue; }
      for (const id of ids) {
        let rec;
        try { rec = await st.getLead(id); } catch (err) { problems.push(`Kunne ikke lese lead ${id}.`); continue; }
        if (!rec) continue;
        const d = rec.delivery || {};
        const okEmail = d.email && d.email.state === 'ok';
        const okSheet = d.sheet && d.sheet.state === 'ok';
        if (okEmail && okSheet) continue;
        if (nowFn().getTime() - start > START_NEW_UNTIL_MS) { problems.push(`Lead ${id} venter til i morgen (tiden gikk ut).`); continue; }
        const r = await deliverRot({ rec, env: e, fetch: doFetch, sleep, now: nowFn, deadline: nowFn().getTime() + 6000 });
        retried++;
        try { await st.saveLead(rec); } catch (err) { log({ code: 'save_error', lead_id: id }); }
        if (!r.email) problems.push(`Lead ${id} (${rec.company}): e-post til selskapet feiler fortsatt (${rec.delivery.email.error}).`);
        if (!r.sheet) problems.push(`Lead ${id} (${rec.company}): rad i Google Sheet feiler fortsatt (${rec.delivery.sheet.error}).`);
      }
    }

    try { await st.sweep({ now: nowFn() }); } catch (err) { problems.push('Sletting av gamle leads feilet.'); }

    log({ code: 'done', retried, problems: problems.length });
    if (problems.length) {
      try { await alert({ subject: `ROT-leads: ${problems.length} problem(er) i daglig sjekk`, text: problems.join('\n') }); } catch (err) { log({ code: 'alert_error' }); }
    }
    return { retried, problems };
  };
}

export default createReconciler();
export const config = { schedule: '10 7 * * *' };
