# ROT-skjemaet (Servicealliansen)

Forespørselsskjemaet på kampanjesidene til Emberland, Alfa Malermester og Mester Blikk og Tak.

| Del | Fil |
|---|---|
| Spørsmål og validering (felles for side og server) | `g/_rot/core.mjs` |
| Steg-for-steg-skjema i nettleseren | `g/_rot/form.js` |
| Mottak: `POST /api/rot-lead` | `netlify/functions/rot-lead/` |
| Hvem som får leadene | `netlify/functions/rot-lead/companies.mjs` |
| Daglig sjekk 07:10 UTC | `netlify/functions/rot-lead-reconcile/` |
| Sidene | `python3 scripts/demo/servicealliansen-rot.py --prod` → `public/kampanje/<selskap>/` |
| Tester | `npm run test:rot-lead` |

Demoen (`public/demo/servicealliansen-nvuhbu/rot/`) sender ingenting. Demovakten forbyr nettverkskode der.

## Slik går et lead

1. Skjemaet spør ett spørsmål om gangen: type bygg, hva gjelder det, hvor, hvem. Lead-ID lages i nettleseren, så et nytt forsøk etter tapt svar blir samme lead.
2. Serveren sjekker honningkrukke og grense per time, og validerer med samme kode som nettleseren.
3. **Leadet lagres i Netlify Blobs (`rot-leads`) før noe annet.**
4. Så sendes det to veier, uavhengig av hverandre:
   - **E-post direkte til selskapets kontaktperson** via Resend, Elevate på kopi, svar-til satt til kunden. Har idempotensnøkkel, så selskapet aldri får samme lead to ganger.
   - **Rad i Google Sheet** via Zapier Catch Hook (backlog og backup).
5. Feiler e-posten til selskapet, får Elevate varsel med en gang. Den daglige sjekken sender på nytt det som feilet de siste tre dagene, og bare den kanalen som feilet.

Inntil et selskap har `live: true` og en adresse i `to` i `companies.mjs`, går alle leads til erlend@elevatemarketing.no.

## Oppsett som finnes (4. desember 2026)

- Google Sheet «ROT-leads Servicealliansen (Elevate)», id `1TjMfywT3w8WEFszbWT6z2gN5P4jpFQOcX5Bomt1BVeQ`, eid av erlend@elevatemarketing.no.
- Zapier-workflow «ROT-leads til Google Sheet» (privat, på): https://zapier.com/workflow/01a240f9-4835-719b-93b7-fbe9062fe4f4. Catch Hook → Create Spreadsheet Row.
- `ROT_LEAD_HOOK` satt i Netlify (production, Functions).
- Mangler: `RESEND_API_KEY` finnes ikke i Netlify. Uten den sendes verken e-post til selskapet eller varsler. Leadet lagres og havner i arket, men ingen får beskjed.

## Før lansering

- [ ] Netlify-miljøvariabler (scope Functions): `RESEND_API_KEY` (finnes for varsler), `ROT_LEAD_EMAIL_FROM` (avsender på domene verifisert i Resend; ellers brukes `ALERT_EMAIL_FROM`), `ROT_LEAD_HOOK` (Zapier Catch Hook).
- [ ] Zap: Catch Hook → Google Sheets «Create Spreadsheet Row». Ark «ROT-leads», kolonner i denne rekkefølgen: lead_id, mottatt, selskap, kampanje, kundetype, navn, firma, telefon, epost, adresse, antall, beskrivelse, utm_source, utm_campaign, utm_content, gclid, fbclid. Del arket bare med Elevate.
- [ ] Kontaktperson per selskap i `companies.mjs`, sett `live: true`.
- [ ] Testinnsending per selskap: e-post kommer fram, rad i arket, `delivery.email` og `.sheet` er `ok`.
- [ ] Bytt `kampanje` fra `jan27` til `mar27` i generatoren før mars.
- [ ] Personvernsiden (`public/kampanje/<selskap>/personvern/`) nevner Netlify, Resend, Zapier og Google. Bytt kontaktadresse når selskapet har gitt en.
- [ ] Konverteringer: skjemaet sender `dataLayer`-hendelsen `rot_lead` og Meta `Lead` når samtykke-skriptene er på plass.
- [ ] Flytt sidene til selskapenes domene eller underdomene når det er avklart. `noindex` beholdes.
