/**
 * The ROT lead form: questions and validation, shared by the page and the server.
 *
 * The page inlines this file (the generator reads it as text), so the browser and
 * netlify/functions/rot-lead check an answer with the same code. A rule changed here is
 * changed in both places at the next build. Lessons from the UK funnels (g/_growth):
 *   - one question at a time in the browser, but the whole form also works as plain HTML
 *   - the lead_id is made in the browser, so a retry after a lost answer is the same lead
 *   - the visitor keeps their answers on screen if sending fails
 *
 * Plain ES5 inside the functions, so the inlined copy runs in old phones' browsers.
 */

/* Which company a lead belongs to is the page's slug. Contact addresses are NOT here:
   they live in netlify/functions/rot-lead/companies.mjs, which the browser never sees. */
export const COMPANIES = ['emberland', 'alfa', 'mbt'];

export const KUNDETYPER = {
  emberland: [['naering', 'Næringslokale'], ['borettslag', 'Borettslag eller sameie'], ['privat', 'Bolig eller hytte']],
  alfa: [['borettslag', 'Borettslag eller sameie'], ['forvalter', 'Forvalter eller gårdeier'], ['annet', 'Annet']],
  mbt: [['borettslag', 'Borettslag eller sameie'], ['naering', 'Nærings- eller lagerbygg'], ['privat', 'Privat bolig']],
};

/* Each step is one screen in the step-by-step form. "fields" are the inputs on that screen. */
export const STEPS = [
  { id: 'type', title: 'Hva slags bygg gjelder det?', fields: ['kundetype'] },
  { id: 'job', title: 'Hva gjelder det?', fields: ['beskrivelse'] },
  { id: 'where', title: 'Hvor er bygget?', fields: ['adresse', 'firma'] },
  { id: 'who', title: 'Hvem kan vi ringe?', fields: ['navn', 'telefon', 'epost'] },
];

export const LIMITS = { navn: 120, firma: 160, telefon: 40, epost: 200, adresse: 200, beskrivelse: 2000, kundetype: 40, antall: 40 };

export function tidy(v, max) {
  if (v == null) return '';
  var s = String(v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').trim();
  return s.length > max ? s.slice(0, max) : s;
}

export function normPhone(v) {
  var s = String(v || '').replace(/[\s().-]/g, '');
  if (/^00/.test(s)) s = '+' + s.slice(2);
  if (/^\d{8}$/.test(s)) s = '+47' + s;
  return s;
}

export function phoneOk(v) { return /^\+\d{8,15}$/.test(normPhone(v)); }
export function emailOk(v) { return /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(String(v || '').trim()); }

/**
 * Returns {values, errors}. errors maps a field to a message in Norwegian, empty when valid.
 * get(name) reads one raw answer.
 */
export function validate(company, get, only) {
  var v = {};
  var errors = {};
  var types = KUNDETYPER[company] || [];
  Object.keys(LIMITS).forEach(function (k) { v[k] = tidy(get(k), LIMITS[k]); });
  var want = function (f) { return !only || only.indexOf(f) !== -1; };

  if (want('kundetype') && !types.some(function (t) { return t[0] === v.kundetype; })) errors.kundetype = 'Velg ett av alternativene.';
  if (want('beskrivelse') && v.beskrivelse.length < 3) errors.beskrivelse = 'Skriv kort hva jobben gjelder.';
  if (want('adresse') && v.adresse.length < 2) errors.adresse = 'Skriv adresse eller sted.';
  if (want('navn') && v.navn.length < 2) errors.navn = 'Skriv navnet ditt.';
  if (want('telefon') && !phoneOk(v.telefon)) errors.telefon = 'Skriv et telefonnummer vi kan ringe.';
  if (want('epost') && !emailOk(v.epost)) errors.epost = 'Skriv en gyldig e-postadresse.';
  v.telefon = v.telefon ? normPhone(v.telefon) : '';
  return { values: v, errors: errors };
}
