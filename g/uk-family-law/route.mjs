/**
 * Which outcome a lead of /g/uk-family-law gets. Pure functions, no network. The limits are those of
 * /g/uk-law-firms after the workshop of 26 Oct 2026, applied to the shorter form of 31 Dec 2026.
 *
 *   not_a_fit   turnover under £1m without £2,000 a month for advertising, or "Personal injury".
 *   review      turnover not stated, a client worth under £2,000 in the first year, no reply to an
 *               enquiry within one working day, or a register answer that is missing, late or
 *               contradicts the form.
 *   fit         everything else.
 *   not_now     never (the route and its page stay, for the shape shared with the other funnels).
 *
 * The form no longer asks for fee earners, marketing spend or years trading, so the lifts for large
 * firms that /g/uk-law-firms makes from those answers do not exist here: such a firm is reviewed by a person.
 */
import { OPTIONS } from './core.mjs';

const T = OPTIONS.turnover;
const UNDER_1M = T[0];
const T_1M_2M = T[1];
const CLAIMS_THRESHOLD = new Set([T[2], T[3], T[4]]);
const NOT_STATED = T[5];
const PI = 'Personal injury';

export const ROUTES = ['fit', 'review', 'not_now', 'not_a_fit'];
export const PAGE_FOR = { fit: 'book', review: 'review', not_now: 'not-now', not_a_fit: 'not-a-fit' };

const TWO_YEARS = 2 * 365.25 * 86400000;

export function selfReport(v) {
  const reasons = [];
  if (v.turnover_band === UNDER_1M && v.low_turnover_budget !== OPTIONS.budget[0]) reasons.push('turnover_below_1m', 'budget_2k_no');
  if (v.practice_areas === PI) reasons.push('personal_injury_only');
  return reasons;
}

/** Whether the register has to be asked: only a self-reported no settles it without. */
export function needsRegistry(v) {
  return selfReport(v).length === 0;
}

const none = (t) => !t || t === 'null';
const isTiny = (t) => t === 'micro-entity' || t === 'dormant';

export function assessProfile(v, profile, now) {
  const reasons = [];
  const created = profile.created ? Date.parse(profile.created) : NaN;
  const age = Number.isFinite(created) ? (now.getTime() - created) : NaN;
  if (profile.status && profile.status !== 'active') reasons.push('ch_not_active');
  if (CLAIMS_THRESHOLD.has(v.turnover_band) && isTiny(profile.accounts_type)) reasons.push('ch_accounts_too_small');
  if (none(profile.accounts_type) && Number.isFinite(age) && age >= TWO_YEARS) reasons.push('ch_no_accounts');
  return { check: reasons.length ? 'mismatch' : 'ok', reasons };
}

export function decide(v, ch) {
  const registry = ch || { check: 'skipped', reasons: [] };
  const profile = registry.profile || {};

  const notAFit = selfReport(v);
  if (notAFit.length) return { route: 'not_a_fit', reasons: notAFit };
  if (v.turnover_band === NOT_STATED && registry.check !== 'skipped' && isTiny(profile.accounts_type)) {
    return { route: 'not_a_fit', reasons: ['ch_micro_or_dormant'] };
  }

  const review = [];
  if (v.turnover_band === NOT_STATED) review.push('turnover_not_stated');
  if (v.first_year_value === OPTIONS.worth[0]) review.push('value_under_2k');
  if (v.reply_one_day !== OPTIONS.reply[0]) review.push('reply_over_one_day');
  if (registry.check === 'not_found') review.push('ch_not_found');
  else if (registry.check === 'timeout') review.push('ch_timeout');
  else if (registry.check === 'mismatch') review.push(...registry.reasons);
  if (review.length) {
    if (registry.check === 'off') review.push('register_off');
    return { route: 'review', reasons: review };
  }

  let turnover = 'turnover_2m_plus';
  if (v.turnover_band === T_1M_2M) turnover = 'turnover_1m_2m';
  else if (v.turnover_band === UNDER_1M) turnover = 'turnover_under_1m_budget_2k';
  const fit = [turnover];
  if (profile.accounts_type) fit.push('ch_' + profile.accounts_type);
  if (registry.check === 'off') fit.push('register_off');
  if (registry.check === 'unchecked') fit.push('register_not_used');
  return { route: 'fit', reasons: fit };
}
