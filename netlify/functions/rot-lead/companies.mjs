/**
 * Who receives the leads of each ROT company. Server side only: the browser never sees this.
 *
 * "to" is filled in when the company has named its contact (oppstartspakke, punkt 3).
 * Until then a lead goes to Elevate only (fallback), so nothing is lost while we wait.
 * Elevate is always in copy: we follow up that the company calls within one working day.
 */
export const ELEVATE = 'erlend@elevatemarketing.no';

export const companies = {
  emberland: { name: 'Malermesterfirma Emberland AS', to: [], live: false },
  alfa: { name: 'Alfa Malermesterfirma AS', to: [], live: false },
  mbt: { name: 'Mester Blikk og Tak AS', to: [], live: false },
};

/** The addresses a lead is e-mailed to. Never empty. */
export function recipients(c) {
  const to = c && c.live && c.to && c.to.length ? c.to.slice() : [ELEVATE];
  const cc = to.indexOf(ELEVATE) === -1 ? [ELEVATE] : [];
  return { to, cc };
}
