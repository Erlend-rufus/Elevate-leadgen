/* The quote form on the ROT campaign pages, step by step.
   The page ships the whole form as plain HTML that posts to /api/rot-lead and works with no
   script. This turns the same markup into one question at a time, checks each step with the
   code the server runs (ROTCORE, inlined from g/_rot/core.mjs), and posts without leaving the
   page. It keeps the answers on screen if sending fails. Needs: ROTCORE, ROTCFG = {company, campaign, phone}. */
(function () {
  var form = document.getElementById('rot-form');
  if (!form || !window.fetch || !window.FormData || typeof ROTCORE === 'undefined') return;
  var steps = [].slice.call(form.querySelectorAll('.rf-step'));
  if (steps.length !== ROTCORE.STEPS.length) return;

  function rid() {
    var a = new Uint8Array(12);
    (window.crypto || {}).getRandomValues ? crypto.getRandomValues(a) : a.forEach(function (_, i) { a[i] = Math.random() * 256; });
    return [].map.call(a, function (b) { return ('0' + b.toString(16)).slice(-2); }).join('');
  }
  var leadId = rid();
  var cur = 0;
  var sending = false;

  /* tracking from the address the visitor landed on, kept for the visit */
  var keys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'fbclid'];
  var track = {};
  try { track = JSON.parse(sessionStorage.getItem('rot-track') || '{}'); } catch (e) { track = {}; }
  var q = new URLSearchParams(location.search);
  keys.forEach(function (k) { if (q.get(k)) track[k] = q.get(k); });
  if (!track.referrer && document.referrer) track.referrer = document.referrer.slice(0, 300);
  try { sessionStorage.setItem('rot-track', JSON.stringify(track)); } catch (e) {}

  /* a kundetype chosen from a card higher up on the page (data-kundetype) pre-fills step 1 */
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('[data-kundetype]');
    if (!a) return;
    var r = form.querySelector('input[name="kundetype"][value="' + a.getAttribute('data-kundetype') + '"]');
    if (r) { r.checked = true; show(Math.max(cur, 1)); }
  });

  form.classList.add('is-steps');
  var bar = document.createElement('div');
  bar.className = 'rf-prog';
  bar.innerHTML = '<button type="button" class="rf-back" hidden>Tilbake</button><span class="rf-count"></span><span class="rf-bar"><i></i></span>';
  form.insertBefore(bar, form.firstChild);
  var back = bar.querySelector('.rf-back');
  var count = bar.querySelector('.rf-count');
  var fill = bar.querySelector('i');
  var btn = form.querySelector('.rf-send');
  var status = form.querySelector('.rf-status');
  var err = form.querySelector('.rf-err');

  function get(n) {
    var els = form.querySelectorAll('[name="' + n + '"]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el.type === 'radio') { if (el.checked) return el.value; } else return el.value;
    }
    return '';
  }

  function showErrors(errors, fields) {
    fields.forEach(function (f) {
      var box = form.querySelector('[data-err="' + f + '"]');
      var input = form.querySelector('[name="' + f + '"]');
      if (box) { box.textContent = errors[f] || ''; box.hidden = !errors[f]; }
      if (input) input.setAttribute('aria-invalid', errors[f] ? 'true' : 'false');
    });
  }

  function check(i) {
    var fields = ROTCORE.STEPS[i].fields.filter(function (f) { return f !== 'firma'; });
    var r = ROTCORE.validate(ROTCFG.company, get, fields);
    showErrors(r.errors, fields);
    var first = fields.filter(function (f) { return r.errors[f]; })[0];
    if (first) { var el = form.querySelector('[name="' + first + '"]'); if (el) el.focus(); return false; }
    return true;
  }

  function show(i) {
    cur = i;
    steps.forEach(function (s, j) { s.hidden = j !== i; });
    back.hidden = i === 0;
    count.textContent = 'Steg ' + (i + 1) + ' av ' + steps.length;
    fill.style.width = ((i + 1) / steps.length * 100) + '%';
    btn.textContent = i === steps.length - 1 ? 'Send forespørsel' : 'Neste';
    var f = steps[i].querySelector('input:not([type=hidden]),textarea');
    if (f && i > 0) f.focus({ preventScroll: true });
  }

  form.addEventListener('input', function (ev) {
    var n = ev.target.name;
    var box = n && form.querySelector('[data-err="' + n + '"]');
    if (box && !box.hidden) { box.hidden = true; ev.target.setAttribute('aria-invalid', 'false'); }
  });
  back.addEventListener('click', function () { if (cur > 0) show(cur - 1); });
  form.addEventListener('change', function (ev) {
    if (ev.target.type === 'radio' && cur === 0 && check(0)) show(1);
  });

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (sending) return;
    if (!check(cur)) return;
    if (cur < steps.length - 1) { show(cur + 1); return; }
    var body = { selskap: ROTCFG.company, kampanje: ROTCFG.campaign, lead_id: leadId, nettside: get('nettside') };
    ['kundetype', 'beskrivelse', 'adresse', 'firma', 'antall', 'navn', 'telefon', 'epost'].forEach(function (k) { body[k] = get(k); });
    Object.keys(track).forEach(function (k) { body[k] = track[k]; });
    sending = true;
    btn.disabled = true;
    err.hidden = true;
    status.hidden = false;
    status.textContent = 'Sender ...';
    fetch(form.action, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) })
      .then(function (res) { return res.json().then(function (j) { return { s: res.status, j: j }; }); })
      .then(function (r) {
        if (r.j && r.j.ok) {
          form.classList.add('is-done');
          steps.forEach(function (s) { s.hidden = true; });
          bar.hidden = true;
          btn.hidden = true;
          status.textContent = 'Takk. Vi ringer deg innen én arbeidsdag.';
          if (window.dataLayer) window.dataLayer.push({ event: 'rot_lead', company: ROTCFG.company });
          if (window.fbq) window.fbq('track', 'Lead');
          return;
        }
        if (r.s === 422 && r.j.errors) {
          var bad = Object.keys(r.j.errors);
          for (var i = 0; i < ROTCORE.STEPS.length; i++) {
            if (ROTCORE.STEPS[i].fields.some(function (f) { return bad.indexOf(f) !== -1; })) { show(i); break; }
          }
          showErrors(r.j.errors, bad);
          throw 'shown';
        }
        throw 'failed';
      })
      .catch(function (e) {
        status.hidden = true;
        if (e !== 'shown') err.hidden = false;
      })
      .then(function () { sending = false; btn.disabled = false; });
  });

  show(0);
})();
