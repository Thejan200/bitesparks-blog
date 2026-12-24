/* BiteSparks Blog - Adsterra, consent-gated. NO ad script loads before Accept.
   Placements: <div class="ad-slot" data-ad="native|300x250|728x90"></div>
   728x90 auto-swaps to 320x50 on mobile; only one loads. One native per page.
   Each banner runs in its own iframe (shared global atOptions).
   Attention reminder: if no Accept/Decline decision, the consent banner
   pulses at 15s, 35s and 55s (within the first minute), then every 60s,
   until a decision is made. No ads load during reminders. */
(function () {
  'use strict';
  var KEY = 'bitesparksblog-ads-consent'; // 'accepted' | 'declined'
  var UNITS = {
    '300x250': { key: '7ff739ab57774a606f79997f1d86237d', w: 300, h: 250 },
    '728x90':  { key: '60296716cd190e81845a0d663994cd82', w: 728, h: 90 },
    '320x50':  { key: 'f3f3ca04cee23db6a43637b9be7ae29b', w: 320, h: 50 }
  };
  var NATIVE = { src: 'https://bauval.org/21/dbe9c9ec3d1d7797f996faacc35dac1b',
                 container: 'container-dbe9c9ec3d1d7797f996faacc35dac1b' };
  var loaded = false, reminderTimers = [];

  function banner(slot, unit) {
    var f = document.createElement('iframe');
    f.width = unit.w; f.height = unit.h; f.title = 'Advertisement';
    f.setAttribute('scrolling', 'no'); f.setAttribute('frameborder', '0');
    f.style.cssText = 'border:0;max-width:100%;display:block;margin:auto';
    slot.appendChild(f);
    var d = f.contentWindow.document;
    d.open();
    d.write('<body style="margin:0"><script>atOptions={\'key\':\'' + unit.key +
      '\',\'format\':\'iframe\',\'height\':' + unit.h + ',\'width\':' + unit.w +
      ',\'params\':{}};<\/script><script data-cfasync="false" src="https://bauval.org/22/' +
      unit.key + '"><\/script></body>');
    d.close();
  }

  function loadAds() {
    if (loaded) return; loaded = true;
    var mobile = window.matchMedia('(max-width:760px)').matches;
    document.querySelectorAll('.ad-slot[data-ad]').forEach(function (slot) {
      var type = slot.getAttribute('data-ad');
      slot.classList.add('ad-slot--live');
      slot.innerHTML = '<p class="ad-label">Advertisement</p>';
      if (type === 'native') {
        var box = document.createElement('div'); box.id = NATIVE.container;
        slot.appendChild(box);
        var s = document.createElement('script');
        s.async = true; s.setAttribute('fetchpriority', 'high');
        s.setAttribute('data-cfasync', 'false'); s.src = NATIVE.src;
        slot.appendChild(s);
      } else if (type === '728x90' && mobile) { banner(slot, UNITS['320x50']); }
      else if (UNITS[type]) { banner(slot, UNITS[type]); }
    });
  }

  function removeSlots() {
    document.querySelectorAll('.ad-slot[data-ad]').forEach(function (s) { s.remove(); });
  }
  function stopReminders() {
    reminderTimers.forEach(clearTimeout); reminderTimers = [];
  }
  function startReminders(bar) {
    stopReminders();
    [15000, 35000, 55000, 115000, 175000].forEach(function (ms) {
      reminderTimers.push(setTimeout(function () {
        if (!document.body.contains(bar)) return;
        bar.classList.remove('attention');
        void bar.offsetWidth; /* restart animation */
        bar.classList.add('attention');
      }, ms));
    });
  }

  function showBanner() {
    if (document.getElementById('ads-consent')) return;
    var bar = document.createElement('div');
    bar.id = 'ads-consent'; bar.setAttribute('role', 'dialog');
    bar.setAttribute('aria-label', 'Cookie consent');
    bar.innerHTML =
      '<h2>We value your privacy</h2>' +
      '<p>We use cookies for advertising (Adsterra) only if you accept. ' +
      'If you decline, no advertising scripts load and you can still read everything. ' +
      'See our <a href="/cookie-policy.html">Cookie Policy</a>.</p>' +
      '<button type="button" id="ads-accept">Accept ads</button>' +
      '<button type="button" id="ads-decline">Decline</button>';
    document.body.appendChild(bar);
    startReminders(bar);
    document.getElementById('ads-accept').onclick = function () {
      try { localStorage.setItem(KEY, 'accepted'); } catch (e) {}
      stopReminders(); bar.remove(); loadAds();
    };
    document.getElementById('ads-decline').onclick = function () {
      try { localStorage.setItem(KEY, 'declined'); } catch (e) {}
      stopReminders(); bar.remove();
      if (loaded) { location.reload(); } else { removeSlots(); }
    };
  }

  window.bitesparksCookieSettings = function () {
    try { localStorage.removeItem(KEY); } catch (e) {}
    showBanner();
  };

  var choice = null;
  try { choice = localStorage.getItem(KEY); } catch (e) {}
  if (choice === 'accepted') { loadAds(); }
  else if (choice === 'declined') { removeSlots(); }
  else { showBanner(); }
})();
