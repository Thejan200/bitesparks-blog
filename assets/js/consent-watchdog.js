/* BiteSparks Blog - consent health watchdog (fail-closed).
   Load this classic script BEFORE cookieconsent-config.js on every page.
   Optional advertising stays OFF until the CookieConsent config reports a
   healthy startup via markReady(). If the consent library/config errors or
   does not report ready within 8 seconds, ads are blocked for this page
   view, any Adsterra nodes are removed, and a short notice is shown.
   This mirrors the bitesparks.com safeguard, but the library itself is
   self-hosted on the blog, so there is no CDN dependency to time out. */
(function () {
  'use strict';
  if (window.BiteSparksBlogConsentHealth) return;

  var health = {
    state: 'checking', /* checking | ready | blocked */
    markReady: function () {
      if (this.state === 'checking') this.state = 'ready';
    },
    disable: function () {
      if (this.state === 'blocked') return;
      this.state = 'blocked';
      document.querySelectorAll(
        '[id^="adsterra-"], script[src*="bauval.org"], iframe[src*="bauval.org"]'
      ).forEach(function (node) { node.remove(); });
      document.querySelectorAll('.ad-slot[data-ad]').forEach(function (slot) {
        slot.classList.remove('ad-slot--live');
        slot.innerHTML = '';
      });
      if (document.getElementById('consent-safety-notice')) return;
      var notice = document.createElement('div');
      notice.id = 'consent-safety-notice';
      notice.setAttribute('role', 'status');
      notice.textContent =
        'Privacy controls are temporarily unavailable. ' +
        'Optional advertising is disabled while we restore them.';
      notice.style.cssText =
        'position:fixed;left:16px;right:16px;bottom:16px;z-index:1000;' +
        'max-width:640px;margin:auto;padding:14px 18px;border-radius:14px;' +
        'background:#172019;color:#fffaf2;font:600 15px/1.5 system-ui,sans-serif;' +
        'box-shadow:0 18px 45px rgba(0,0,0,.3);text-align:center';
      document.body.appendChild(notice);
    }
  };
  window.BiteSparksBlogConsentHealth = health;

  window.addEventListener('error', function (event) {
    var source = String((event && (event.filename || (event.target && event.target.src))) || '');
    if (source.indexOf('cookieconsent-config.js') !== -1 ||
        source.indexOf('cookieconsent.umd.js') !== -1 ||
        source.indexOf('consent-watchdog.js') !== -1) {
      health.disable();
    }
  }, true);

  setTimeout(function () {
    if (health.state === 'checking') health.disable();
  }, 8000);
})();
