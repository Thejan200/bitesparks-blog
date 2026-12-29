/* BiteSparks Blog - CookieConsent upgrade (same system as bitesparks.com).
   Library: orestbida CookieConsent 3.2.1, SELF-HOSTED (no CDN):
     assets/vendor/cookieconsent.umd.js  (imported below, relative to this file
                                          when placed in assets/js/)
     assets/vendor/cookieconsent.css     (<link> in <head>, before theme CSS)
     assets/css/cookieconsent-theme.css  (blog light/dark overrides)
   Page order: consent-watchdog.js (classic) -> this module. Ad slots stay
   as they are: <div class="ad-slot" data-ad="native|300x250|728x90|320x50">.
   Remove the old simple banner script (adsterra-consent.js) in the same push;
   its ad-loading logic lives here now, gated by CookieConsent instead.
   Fail-closed: no Adsterra request before the visitor accepts Advertising.
   No-CLS: an inline <head> script sets <html data-ads-consent> before first
   paint from the saved choice, so returning accepted visitors get exact
   fixed-height slot reservations (and article rail columns) from the first
   frame; rejected/undecided visitors get no slots, labels or blank space.
   This file keeps that attribute in sync on every consent change.
   Limited, well-placed units only, hard-capped in loadAds: articles max 3
   (desktop: 2 side rails + end native; mobile/tablet: end native + end
   banner, rails never load), listings/home/books/saved max 2, Who max 1.
   No ad sits inside article text, so reading flow is never interrupted. */
import '../vendor/cookieconsent.umd.js';

const health = window.BiteSparksBlogConsentHealth || {
  state: 'checking',
  markReady() { if (this.state === 'checking') this.state = 'ready'; },
  disable() { this.state = 'blocked'; }
};
window.BiteSparksBlogConsentHealth = health;

const UNITS = {
  '300x250': { key: '7ff739ab57774a606f79997f1d86237d', w: 300, h: 250 },
  '728x90': { key: '60296716cd190e81845a0d663994cd82', w: 728, h: 90 },
  '320x50': { key: 'f3f3ca04cee23db6a43637b9be7ae29b', w: 320, h: 50 }
};
const NATIVE = {
  src: 'https://bauval.org/21/dbe9c9ec3d1d7797f996faacc35dac1b',
  container: 'container-dbe9c9ec3d1d7797f996faacc35dac1b'
};
let adsLoaded = false;

const adsConsentGranted = () => (
  health.state === 'ready' &&
  typeof CookieConsent !== 'undefined' &&
  CookieConsent.acceptedCategory('ads')
);

function banner(slot, unit) {
  const frame = document.createElement('iframe');
  frame.width = unit.w;
  frame.height = unit.h;
  frame.title = 'Advertisement';
  frame.setAttribute('scrolling', 'no');
  frame.setAttribute('frameborder', '0');
  frame.style.cssText = 'border:0;max-width:100%;display:block;margin:auto';
  slot.appendChild(frame);
  const doc = frame.contentWindow.document;
  doc.open();
  doc.write(
    '<body style="margin:0"><script>atOptions={\'key\':\'' + unit.key +
    '\',\'format\':\'iframe\',\'height\':' + unit.h + ',\'width\':' + unit.w +
    ',\'params\':{}};<\/script><script data-cfasync="false" src="https://bauval.org/22/' +
    unit.key + '"><\/script></body>'
  );
  doc.close();
}

/* Keep the reserved-space state in sync with the real consent choice.
   'accepted' reserves the fixed-height slots; anything else collapses
   them completely (no label, no blank gap). */
function syncAdsConsentState() {
  const state = (typeof CookieConsent !== 'undefined' && CookieConsent.validConsent())
    ? (CookieConsent.acceptedCategory('ads') ? 'accepted' : 'rejected')
    : 'undecided';
  document.documentElement.setAttribute('data-ads-consent', state);
  return state;
}

function loadAds() {
  if (adsLoaded || !adsConsentGranted()) return;
  adsLoaded = true;
  document.documentElement.setAttribute('data-ads-consent', 'accepted');
  /* The 728 slot serves 320x50 at <=820px, where a 728 creative would
     clip; the CSS reserved height switches at the same breakpoint, so
     the box size is exact at every width and filling it shifts nothing. */
  const narrow = window.matchMedia('(max-width:820px)').matches;
  let nativeLoaded = false;
  let loaded = 0;
  document.querySelectorAll('.ad-slot[data-ad]').forEach((slot) => {
    const type = slot.getAttribute('data-ad');
    if (type === '320x50' && !narrow) { slot.remove(); return; }
    /* Desktop-only slots (article side rails): never load, label or
       reserve space below their minimum viewport width. matchMedia is
       used so the guard matches the CSS breakpoint exactly. */
    const minWidth = parseInt(slot.getAttribute('data-ad-minwidth') || '0', 10);
    if (minWidth && !window.matchMedia('(min-width:' + minWidth + 'px)').matches) { slot.remove(); return; }
    /* Below-desktop-only slots (end-of-article banner, used where there
       are no side rails): never load at or above the rail breakpoint. */
    const maxWidth = parseInt(slot.getAttribute('data-ad-maxwidth') || '0', 10);
    if (maxWidth && !window.matchMedia('(max-width:' + maxWidth + 'px)').matches) { slot.remove(); return; }
    /* One native unit per page: its container id must stay unique. */
    if (type === 'native' && nativeLoaded) { slot.remove(); return; }
    /* Hard cap: never more than 3 ad units on any page, whatever the
       template contains. Current templates use at most 3 (article
       desktop) and at most 2 everywhere else. */
    if (loaded >= 3) { slot.remove(); return; }
    loaded += 1;
    slot.classList.add('ad-slot--live');
    slot.innerHTML = '<p class="ad-label">Advertisement</p>';
    if (type === 'native') {
      nativeLoaded = true;
      const box = document.createElement('div');
      box.id = NATIVE.container;
      slot.appendChild(box);
      const script = document.createElement('script');
      script.id = 'adsterra-native-script';
      script.async = true;
      script.dataset.cfasync = 'false';
      script.src = NATIVE.src;
      slot.appendChild(script);
    } else if (type === '728x90' && narrow) {
      banner(slot, UNITS['320x50']);
    } else if (UNITS[type]) {
      banner(slot, UNITS[type]);
    }
  });
}

function clearAdSlots() {
  document.querySelectorAll('.ad-slot[data-ad]').forEach((slot) => {
    slot.classList.remove('ad-slot--live');
    slot.innerHTML = '';
  });
}

/* Attention reminder: undecided visitors only. First gentle pulse at 20s
   (inside the first minute), then every 60s, stops the moment a choice is
   saved. Never loads ads, never steals focus, reduced-motion = static
   outline only. Same behaviour as the current simple banner. */
let remindFirst = null;
let remindRepeat = null;
let remindOff = null;

function stopReminders() {
  if (remindFirst) { clearTimeout(remindFirst); remindFirst = null; }
  if (remindRepeat) { clearInterval(remindRepeat); remindRepeat = null; }
  if (remindOff) { clearTimeout(remindOff); remindOff = null; }
  document.querySelector('#cc-main .cm')?.classList.remove('cc-remind');
}

function pulseReminder() {
  if (CookieConsent.validConsent()) { stopReminders(); return; }
  const modal = document.querySelector('#cc-main .cm');
  if (!modal) return;
  modal.classList.remove('cc-remind');
  void modal.offsetWidth; /* restart animation */
  modal.classList.add('cc-remind');
  if (remindOff) clearTimeout(remindOff);
  remindOff = setTimeout(() => modal.classList.remove('cc-remind'), 2600);
}

function startReminders() {
  stopReminders();
  if (CookieConsent.validConsent()) return;
  remindFirst = setTimeout(() => {
    pulseReminder();
    remindRepeat = setInterval(pulseReminder, 60000);
  }, 20000);
}

function syncDarkMode() {
  document.documentElement.classList.toggle(
    'cc--darkmode',
    document.documentElement.dataset.theme === 'dark'
  );
}
syncDarkMode();
new MutationObserver(syncDarkMode).observe(document.documentElement, {
  attributes: true,
  attributeFilter: ['data-theme']
});

/* Footer "Cookie Settings" opens the full preferences modal. */
document.querySelectorAll('[data-cookie-settings], #cookie-settings').forEach((el) => {
  el.addEventListener('click', (event) => {
    event.preventDefault();
    CookieConsent.showPreferences();
  });
});

/* Migrate the old simple-banner choice so returning visitors are not
   re-asked and a previous Decline is honoured from the first paint. */
let legacyChoice = null;
try { legacyChoice = localStorage.getItem('bitesparksblog-ads-consent'); } catch (e) { /* private mode */ }

CookieConsent.run({
  mode: 'opt-in',
  revision: 1,
  autoShow: false, /* shown below, after legacy migration is applied */
  manageScriptTags: true,
  autoClearCookies: true,
  respectGpc: true,
  cookie: {
    name: 'bitesparksblog_cookie_consent',
    expiresAfterDays: 182,
    sameSite: 'Lax'
  },
  guiOptions: {
    consentModal: { layout: 'cloud inline', position: 'bottom center', equalWeightButtons: true },
    preferencesModal: { layout: 'box', equalWeightButtons: true }
  },
  categories: {
    necessary: { enabled: true, readOnly: true },
    ads: { enabled: false } /* Advertising toggle default OFF */
  },
  language: {
    default: 'en',
    translations: {
      en: {
        consentModal: {
          title: 'Your privacy matters',
          description: 'We use essential cookies to make BiteSparks Blog work. With your permission, we may also use advertising technologies to show relevant ads.',
          acceptAllBtn: 'Accept all',
          acceptNecessaryBtn: 'Reject all',
          showPreferencesBtn: 'Manage preferences',
          footer: '<a href="/cookie-policy.html">Cookie Policy</a><a href="/privacy.html">Privacy Policy</a>'
        },
        preferencesModal: {
          title: 'Cookie preferences',
          acceptAllBtn: 'Accept all',
          acceptNecessaryBtn: 'Reject all',
          savePreferencesBtn: 'Save preferences',
          closeIconLabel: 'Close',
          sections: [
            { title: 'Your privacy choices', description: 'Choose which optional technologies BiteSparks Blog may use. You can change your choices at any time.' },
            { title: 'Strictly necessary', description: 'These are required for core site functions and cannot be switched off.', linkedCategory: 'necessary' },
            { title: 'Advertising', description: 'These may be used by advertising partners (Adsterra) to show and measure relevant ads. Advertising technology remains off unless you allow it.', linkedCategory: 'ads' },
            { title: 'More information', description: 'Read our <a href="/cookie-policy.html">Cookie Policy</a> and <a href="/privacy.html">Privacy Policy</a>.' }
          ]
        }
      }
    }
  },
  onConsent: () => {
    /* Expand/collapse reserved slots in the same moment as the choice,
       before any creative loads, so filling them causes no shift. */
    syncAdsConsentState();
    stopReminders();
    try { localStorage.removeItem('bitesparksblog-ads-consent'); } catch (e) { /* ignore */ }
    queueMicrotask(loadAds);
  },
  onChange: ({ changedCategories }) => {
    if (!changedCategories.includes('ads')) return;
    queueMicrotask(() => {
      if (adsConsentGranted()) {
        loadAds();
      } else if (adsLoaded) {
        syncAdsConsentState();
        /* Already-loaded third-party scripts cannot be unloaded mid-page;
           reload so the withdrawal takes full effect, like bitesparks.com. */
        window.location.reload();
      } else {
        syncAdsConsentState();
        clearAdSlots();
      }
    });
  }
});

/* Healthy startup confirmed only after run() succeeds; if it throws, the
   watchdog stays in 'checking' and blocks ads after 8 seconds. */
health.markReady();

/* Correct the early <head> reservation if it disagreed with the library
   (e.g. expired/revised consent): fail-closed, slots collapse, no ads. */
syncAdsConsentState();

/* Footer button uses this global (same name as the old simple banner). */
window.bitesparksCookieSettings = () => CookieConsent.showPreferences();

if (!CookieConsent.validConsent() && (legacyChoice === 'accepted' || legacyChoice === 'declined')) {
  CookieConsent.acceptCategory(legacyChoice === 'accepted' ? ['ads'] : []);
} else if (!CookieConsent.validConsent()) {
  CookieConsent.show();
  startReminders();
} else {
  queueMicrotask(loadAds);
}
