# /g/uk-business-law: the film page (31 Dec 2026)

Erlend asked on 31 Dec 2026 for the same film ad and landing page for commercial law firms as /g/uk-family-law has
(read its LAUNCH.md for the design). It replaced the unpublished page of 5 Dec 2026 on the same address.

- `"live": true` is set in the change that publishes the page. Merging it is the launch.
- Clips `workshop` and `contract` are made for this page, `desk` and `room` are shared with the family page.
- Form and routing are those of /g/uk-family-law, with areas of commercial work as the first question and no personal
  injury rule. Limits: £1m turnover, or £2,000 a month for advertising.
- Delivery: Zap 1 gets these leads as `uk-law-firms` (payload.mjs ZAP_CAMPAIGN), list LAW - UK - Commission. The task
  shows page uk-business-law.
- Checks: `npm run test:g-growth`, and `node g/uk-business-law/e2e/run.mjs` in a browser.

Everything below is older and does not describe this page.

# /g/uk-business-law: launch (5 Dec 2026)

Commercial variant of /g/uk-law-firms. Same form, routing, Calendly event and ClickUp list
(LAW - UK - Commission), own campaign key `uk-business-law` (sent to Zap 1 as uk-law-firms). WORTH is £10,000.
Commercial and Employment are ticked in the form on first view. 

Built 5 Dec 2026 with live: false; launch decided after the uk-family-law day 5 numbers (11 Dec). Zap 1 has no entry of its own: netlify/functions/lead/payload.mjs (ZAP_CAMPAIGN) sends these
leads as `uk-law-firms`, so they land in LAW with tag growth-law, the same reminders and the same Slack post. The
task description shows page uk-business-law. Give Zap 1 its own entry (and tag growth-law-business) only if the two
pages must be split by tag.

Everything below is the uk-law-firms launch record, kept for reference.

# Launch notes · /g/uk-business-law

Law firms in England and Wales with £2m+ turnover in the headline, £1m+ by the rules since 26 Oct 2026 ("ADVOKAT"). Built 20 Oct 2026 on the framework of
`/g/uk-it-growth` (read `g/uk-it-growth/LAUNCH.md` first: the endpoint, storage, delivery, alerts, Meta and
the daily check are the same code). This file only says what is different and what is outstanding.

**Status 20 Oct 2026: `"live": true`.** ClickUp list, Calendly event and both Zap workflows are in place and
tested. The pages are served (noindex by design, on every growth page), and the endpoint stores leads and hands them
to Zapier. Still to do before the ads go on: the phone test (Accept, then Decline), one test booking, and the
owner's yes (section 2, points 4 and 5).

```
npm run build          # or: node scripts/build-g-growth.mjs
npm run test:g-growth  # g/uk-business-law/test/funnel.test.mjs is in it
```

## 1. What is different from the IT funnel

| | IT | Law |
|---|---|---|
| Threshold | £2m | £2m in the headline (`{THRESHOLD}`); by the rules (26 Oct 2026) £1m or more, or under £1m with £2,000 a month for advertising. A new client worth £2,000+ in the first year (`{WORTH}`), outside personal injury |
| Form | 14 steps (13 when built, plus the meeting question) | 14 steps, one of them asked only under £1m (the advertising budget, 26 Oct 2026); "Which practice areas would you like to grow?" is a multi-choice, sent as `practice_areas` joined with ", ". Bands written "to under" (L36). SRA number optional. |
| Routing (`route.mjs`) | | **Since 26 Oct 2026 (workshop):** not a fit: turnover under £1m without £2,000 a month for advertising (asked in a step of its own, `low_turnover_budget`, only after "Under £1m"; kept with the lead, not a payload key), only "Personal injury" ticked. £1m to under £2m is a fit. Trading under two years and capacity no longer route (never `not_now`). review: turnover not stated (F7), a client worth under £2,000 (L5) unless 30+ fee earners or £2,000+ a month on marketing (the marketing question gained a band at £2,000). Browser check of the budget step: `e2e/budget-question.mjs`. Personal injury ticked with other areas is routed on the other areas and flagged (`personal_injury_ticked`): the agreement must leave those matters out. |
| Payment | commission on closed deals | version A: commission on new instructions from campaigns we run (L16 to L22). Never a rate on the page. |
| Case | three IT consultancies | **none**: the hero is the L6 fallback ("We run client acquisition for law firms. Here is how it works."), no firm is named, no figures. Cards come back when a firm has given figures and written permission for UK use (AF1 to AF6). |
| Register | off | the same: no Companies House or SRA lookup is promised or made. Check before each meeting (SRA register for partnerships that are not at Companies House). |
| ClickUp list | `IT - UK - Commision` (901522580321) | `LAW - UK - Commission` (1201270000003579), a duplicate with the same field ids |
| Calendly | `elevate-marketing-commission-i-it` | `https://calendly.com/d/d35z-ds9-7mb/elevate-marketing-law-30-minute-instruction-review`, event type `1a655d87-d08d-4b52-a8fa-2120472d584d` |

## 2. What only a person can supply (in this order)

Points 1 to 3 are done (20 Oct 2026); they are kept as the record of what was set up and why.

1. **ClickUp list (done: 1201270000003579).** Duplicate `IT - UK - Commision` in ClickUp (with statuses and custom fields), name it
   `LAW - UK - Commission`, and put its id in `config.json` → `clickup.listId`. Do not use
   `UK - LAWYERS - WEBSITE SALE`.
2. **Zap 1 and Zap 2 (done, published and switched on 20 Oct 2026).** Fill in `uk-business-law` in `CAMPAIGNS` in both `g/_growth/zapier/*.ts` with the new
   list's field ids, test, publish. Until `listId` is set, a law lead fails the run on purpose and is kept in the
   function's store.
3. **Calendly (done).** A new 30 minute event (owner, 20 Oct: "skal få lagd en advokat greie i morgen"). Name
   "Elevate Marketing | 30 minute instruction review", description "A 30 minute instruction review for law
   firms. Bring four numbers: last year's turnover, your growth target for next year, your main practice
   areas and what a typical new instruction is worth." Redirect after booking off. Put the inline-embed
   address in `config.json` → `funnel.calendlyUrl` and the event type id in Zap 2's `eventTypes`. The
   confirmation e-mail should carry the "what to have to hand" line (L32).
4. **Go live (`live: true` set 20 Oct 2026; the phone test and the test booking remain).** `"live": true`, build, merge, phone test of each outcome, one test booking, archive the test tasks.
5. **Ads.** The Meta campaign `LEADS / UK / LAW` is created paused and is switched on only after step 4 and the
   owner's yes. Budget kr 1 000 a day (kr 30 000 a month).

## 3. Things to know

- The page makes no result claim: no close rates, no counts, no firm names (ASA and CAP require substantiation
  for such claims; the figures from the four Norwegian firms are not in yet).
- FAQ 2 ("Is this a referral arrangement?") carries the L30 wording. The owner reports the solicitor approved
  all points on 19 Oct 2026; her written answer is not in the repository.
- `measure`: "New instructions" is both what we judge ourselves on and what we are paid on (version A, L28).
- The legal pages are `g/uk-it-growth/legal.json` with the data list adapted (SRA number, fee earners, practice
  areas, "never anything about a client's matter") and the links pointed here.
