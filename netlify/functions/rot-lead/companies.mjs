/**
 * Who receives the leads of each ROT company. Server side only: the browser never sees this.
 *
 * Contacts confirmed by Servicealliansen 11 Dec 2026. "live" stays false until launch,
 * so test leads go to Elevate only (fallback) until we flip it.
 * Elevate is always in copy: we follow up that the company calls within one working day.
 */
export const ELEVATE = 'erlend@elevatemarketing.no';

export const companies = {
  emberland: { name: 'Malermesterfirma Emberland AS', to: ['rune@mmfe.no'], live: false },
  alfa: { name: 'Alfa Malermesterfirma AS', to: [], live: false },
  mbt: { name: 'Mester Blikk og Tak AS', to: ['jeb@mbt-as.no'], live: false },
};

/** The addresses a lead is e-mailed to. Never empty. */
export function recipients(c) {
  const to = c && c.live && c.to && c.to.length ? c.to.slice() : [ELEVATE];
  const cc = to.indexOf(ELEVATE) === -1 ? [ELEVATE] : [];
  return { to, cc };
}
