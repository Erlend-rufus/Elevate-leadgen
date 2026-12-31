/**
 * The one definition of the application form of /g/uk-business-law and of what counts as a valid
 * answer. It runs in the browser (inlined by the build with "export" removed) and on the server,
 * so it has no imports, no DOM and no Node APIs.
 *
 * Shortened 31 Dec 2026 with the film page, as /g/uk-family-law: from fourteen steps to seven, one of them asked only
 * after a turnover of "Under £1m". No longer asked: SRA number, years trading, fee earners, marketing
 * spend, who decides, capacity and job title. Their payload keys are still sent, empty
 * (netlify/functions/lead/payload.mjs). The meeting question is optional and sits with the contact details.
 *
 * Field names are the keys of the payload sent to Zapier. "low_turnover_budget" and "reply_one_day" are
 * not payload keys: they are kept with the lead and show in the reasons (route.mjs).
 */

export const SLUG = 'uk-business-law';

/** Options in the order they appear on the form. A choice's value is its label. */
export const OPTIONS = {
  turnover: ['Under £1m', '£1m to under £2m', '£2m to under £5m', '£5m to under £10m', '£10m or more', 'I would rather not say'],
  areas: ['Commercial contracts', 'Commercial disputes', 'Employment for employers', 'Company and shareholder work', 'Commercial property', 'Other'],
  worth: ['Under £2,000', '£2,000 to under £5,000', '£5,000 to under £15,000', '£15,000 or more'],
  budget: ['Yes, we can put £2,000 a month into advertising', 'No, not at the moment'],
  reply: ['Yes', 'No, not at the moment'],
};

/** The messages the form can show. */
export const MSG = {
  url: 'Please enter a valid website',
  required: 'Please complete this field',
  choice: 'Please choose one option',
  email: 'Please enter a valid work email',
};

export const URL_RE = /^(https?:\/\/)?([a-z0-9-]+\.)+[a-z]{2,}(\/\S*)?$/i;
export const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

/**
 * The seven steps. kind: choice | group. A group is one step with several inputs; its input of type
 * "url" is checked as a website. "when": the step is asked only after that answer.
 */
export const STEPS = [
  { id: 'area', kind: 'choice', field: 'practice_areas', q: 'Which area would you like more business clients in first?', options: 'areas' },
  { id: 'turnover', kind: 'choice', field: 'turnover_band', q: "Roughly what was the firm's turnover in the last financial year?", options: 'turnover' },
  {
    id: 'budget', kind: 'choice', field: 'low_turnover_budget', options: 'budget',
    when: { field: 'turnover_band', values: ['Under £1m'] },
    q: 'Your turnover is below the level we usually work with. Could the firm put at least £2,000 a month into advertising?',
    help: 'The budget is paid directly to the ad platforms, not to us. We are paid only through commission, when a new client instructs you.',
    whenNote: 'Only answer this if the firm turns over less than £1m.',
  },
  {
    id: 'worth', kind: 'choice', field: 'first_year_value', q: 'What is a typical new client worth to the firm in the first year?',
    help: 'Include the first instruction and any further work in that year.', options: 'worth',
  },
  { id: 'reply', kind: 'choice', field: 'reply_one_day', q: 'Can someone at the firm reply to a new enquiry within one working day?', options: 'reply' },
  {
    id: 'firm', kind: 'group', q: 'Which firm is it?',
    fields: [
      { field: 'company_name', label: 'Firm name', type: 'text', ac: 'organization', im: 'text', wide: true, max: 200 },
      { field: 'company_website', label: 'Firm website', type: 'url', ac: 'url', im: 'url', wide: true, max: 300 },
    ],
  },
  {
    id: 'details', kind: 'group', q: 'Who should we talk to?',
    fields: [
      { field: 'first_name', label: 'First name', type: 'text', ac: 'given-name', im: 'text', wide: false, max: 80 },
      { field: 'last_name', label: 'Last name', type: 'text', ac: 'family-name', im: 'text', wide: false, max: 80 },
      { field: 'email', label: 'Work email', type: 'email', ac: 'email', im: 'email', wide: true, max: 254 },
      { field: 'mobile', label: 'Mobile (optional)', type: 'tel', ac: 'tel', im: 'tel', wide: true, optional: true, max: 40, help: 'Only used to arrange or confirm a time.' },
      { field: 'meeting_goal', label: 'What would you like from the meeting? (optional)', type: 'text', ac: 'off', im: 'text', wide: true, optional: true, max: 600 },
    ],
  },
];

/** Every input name on the form, in order. */
export const FIELDS = [].concat.apply([], STEPS.map(function (s) {
  if (s.kind === 'group') return s.fields.map(function (f) { return f.field; });
  return [s.field];
}));

/** One value as typed: control characters out, ends trimmed, cut at max. Never throws. */
export function tidy(v, max) {
  if (typeof v !== 'string' && typeof v !== 'number') return '';
  var s = String(v);
  s = s.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F\u2028\u2029]/g, ' ').replace(/[\r\n\t]+/g, ' ');
  s = s.trim();
  return s.length > (max || 200) ? s.slice(0, max || 200).trim() : s;
}

/** Whether a step is asked: always, unless it has "when" and the earlier answer it names is not one of its values. */
export function applies(step, get) {
  if (!step.when) return true;
  return step.when.values.indexOf(tidy(get(step.when.field), 200)) >= 0;
}

/** The error for one step's answers, or {} when it is fine. "get" reads a value by field name. */
export function stepErrors(step, get) {
  var out = {};
  if (!applies(step, get)) return out;
  if (step.kind === 'choice') {
    var c = tidy(get(step.field), 200);
    if (!c || OPTIONS[step.options].indexOf(c) < 0) out[step.field] = MSG.choice;
  } else if (step.kind === 'group') {
    step.fields.forEach(function (f) {
      var v = tidy(get(f.field), f.max);
      if (f.type === 'email') { if (!v || !EMAIL_RE.test(v)) out[f.field] = MSG.email; }
      else if (f.type === 'url') { if (!v || !URL_RE.test(v)) out[f.field] = MSG.url; }
      else if (!f.optional && !v) out[f.field] = MSG.required;
    });
  }
  return out;
}

/**
 * Every step against a set of answers. "input" is a plain object of strings.
 * Returns {ok, errors, values}: errors by field name, values cleaned for every field (an
 * empty string where nothing was answered, or where the step was not asked).
 */
export function validate(input) {
  var get = function (name) { return input ? input[name] : ''; };
  var errors = {};
  var values = {};
  STEPS.forEach(function (s) {
    Object.assign(errors, stepErrors(s, get));
    if (s.kind === 'group') s.fields.forEach(function (f) { values[f.field] = tidy(get(f.field), f.max); });
    else values[s.field] = applies(s, get) ? tidy(get(s.field), 200) : '';
  });
  return { ok: Object.keys(errors).length === 0, errors: errors, values: values };
}
