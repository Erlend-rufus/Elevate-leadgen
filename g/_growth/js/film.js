/* The film page (config.json "skin": "film"). Two things on top of the shared form script:
   the stills become silent clips while they are on screen, and a choice made with a finger or a
   mouse goes on to the next question by itself. With reduced motion or data saving on, the stills stay. */
function initFilm() {
  var form = document.getElementById('lf-form');
  if (form && form.classList.contains('is-steps')) {
    var timer = 0;
    form.addEventListener('click', function (e) {
      var t = e.target;
      if (!t || t.type !== 'radio' || !e.detail) return;      // the arrow keys also click a radio, with detail 0: they only choose
      var block = t.closest('.lf-block');
      clearTimeout(timer);
      timer = setTimeout(function () {
        if (!block.hidden && t.checked) form.querySelector('.lf-actions .btn').click();
      }, 220);
    });
    form.addEventListener('submit', function () { clearTimeout(timer); });
  }

  var clips = [].slice.call(document.querySelectorAll('[data-clip]'));
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var saving = navigator.connection && navigator.connection.saveData;
  if (!clips.length || still || saving || !window.IntersectionObserver) return;
  var paused = false;
  var btn = document.getElementById('film-pause');

  function start(box) {
    var v = box.querySelector('video');
    if (!v) {
      v = document.createElement('video');
      v.muted = true;
      v.loop = true;
      v.playsInline = true;
      v.setAttribute('muted', '');
      v.setAttribute('playsinline', '');
      v.addEventListener('playing', function () { v.classList.add('is-on'); });
      v.src = box.getAttribute('data-clip');
      box.appendChild(v);
    }
    var p = v.play();
    if (p && p.catch) p.catch(function () {});                // refused (low power mode): the still stays
  }
  function stop(box) {
    var v = box.querySelector('video');
    if (v) v.pause();
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      en.target._on = en.isIntersecting;
      if (en.isIntersecting && !paused) start(en.target); else stop(en.target);
    });
  }, { threshold: 0.15 });
  function watch() { clips.forEach(function (c) { io.observe(c); }); }
  if (document.readyState === 'complete') watch(); else window.addEventListener('load', watch);

  if (btn) {
    btn.hidden = false;
    btn.addEventListener('click', function () {
      paused = !paused;
      btn.textContent = btn.getAttribute(paused ? 'data-play' : 'data-pause');
      clips.forEach(function (c) { if (c._on && !paused) start(c); else stop(c); });
    });
  }
}
