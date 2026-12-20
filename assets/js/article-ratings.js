import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.57.0';

// Separate BiteSparks Blog reader-rating project (bitesparks-blog-ratings),
// not the BiteSparks.com project, so blog usage never counts against the
// recipe site's free limit. These are public browser configuration values;
// database access is limited by Supabase RLS and RPC permissions, and no
// secret or service-role key is used here.
const SUPABASE_URL = 'https://shujpymtxvwxtvbrrtng.supabase.co';
const SUPABASE_PUBLISHABLE_KEY = 'sb_publishable_-DF_4x98wXCrlxSNDie64A_rzUqU0L1';
const TURNSTILE_SITE_KEY = '0x4AAAAAAG4tAWhDz_KcreBb';

const root = document.querySelector('[data-article-rating]');

if (root) {
  const articleSlug = root.dataset.articleRating;
  const summary = root.querySelector('[data-rating-summary]');
  const status = root.querySelector('[data-rating-status]');
  const starButtons = [...root.querySelectorAll('[data-rating-value]')];
  const verifyPanel = root.querySelector('[data-rating-verify]');
  const turnstileContainer = root.querySelector('[data-turnstile-container]');
  const submitButton = root.querySelector('[data-rating-submit]');
  const client = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: false }
  });

  let selectedRating = 0;
  let captchaToken = '';
  let turnstileWidgetId = null;
  let turnstileLoad;
  let sessionReady = false;

  // UX fix: security check visible above submit from page load; submit
  // disabled with a clear label until a rating is chosen AND the check
  // passes (or an existing session is found). One click then submits.
  const setSubmitState = () => {
    const verified = sessionReady || Boolean(captchaToken);
    submitButton.disabled = !(selectedRating && verified);
    if (!selectedRating) submitButton.textContent = 'Choose a rating above';
    else if (!verified) submitButton.textContent = 'Complete the security check above';
    else submitButton.textContent = sessionReady && submitButton.dataset.saved ? 'Update rating' : 'Submit rating';
  };

  const setStatus = (message, isError = false, isSuccess = false) => {
    status.textContent = message;
    status.classList.toggle('is-error', isError);
    status.classList.toggle('is-success', isSuccess);
    if (isSuccess) {
      status.style.cssText = 'display:block;padding:14px 16px;border:2px solid #1a7f37;border-radius:12px;background:rgba(26,127,55,.12);font-weight:700;font-size:1.05rem;';
      status.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } else {
      status.style.cssText = '';
    }
  };

  // Only real reader votes are ever shown. An article with no genuine votes
  // says so; no placeholder, default or invented rating is displayed, and no
  // aggregateRating is added to the Article structured data.
  const renderSummary = (row) => {
    const count = Number(row?.rating_count || 0);
    const average = Number(row?.average_rating || 0);
    summary.textContent = count
      ? `${average.toFixed(1)} out of 5 from ${count} reader rating${count === 1 ? '' : 's'}`
      : 'No reader ratings yet. Be the first to rate this article.';
  };

  const selectStars = () => {
    starButtons.forEach((button) => {
      const value = Number(button.dataset.ratingValue);
      const active = value <= selectedRating;
      button.classList.toggle('is-selected', active);
      button.setAttribute('aria-checked', String(value === selectedRating));
    });
  };

  const waitForTurnstile = async () => {
    if (!turnstileLoad) {
      turnstileLoad = new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
        script.async = true;
        script.onload = resolve;
        script.onerror = () => reject(new Error('The security check could not load. Please refresh and try again.'));
        document.head.appendChild(script);
      });
    }
    await turnstileLoad;
    for (let attempt = 0; attempt < 50; attempt += 1) {
      if (window.turnstile) return window.turnstile;
      await new Promise((resolve) => window.setTimeout(resolve, 100));
    }
    throw new Error('The security check could not load. Please refresh and try again.');
  };

  const prepareVerification = async () => {
    const { data: { session } } = await client.auth.getSession();
    if (session) {
      sessionReady = true;
      verifyPanel.hidden = true;
      setSubmitState();
      return;
    }

    verifyPanel.hidden = false;
    setSubmitState();

    const turnstile = await waitForTurnstile();
    if (turnstileWidgetId !== null) {
      captchaToken = '';
      turnstile.reset(turnstileWidgetId);
      return;
    }

    turnstileWidgetId = turnstile.render(turnstileContainer, {
      sitekey: TURNSTILE_SITE_KEY,
      theme: document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light',
      size: 'flexible',
      callback: (token) => {
        captchaToken = token;
        setSubmitState();
        setStatus('Security check complete. Submit your rating when ready.');
      },
      'expired-callback': () => {
        captchaToken = '';
        setSubmitState();
        setStatus('The security check expired. Please complete it again.', true);
      },
      'error-callback': () => {
        captchaToken = '';
        setSubmitState();
        setStatus('The security check could not be completed. Please refresh and try again.', true);
      }
    });
  };

  const submitRating = async () => {
    if (!selectedRating) return;

    submitButton.disabled = true;
    setStatus('Saving your rating…');

    try {
      let { data: { session } } = await client.auth.getSession();
      if (!session) {
        if (!captchaToken) throw new Error('Please complete the security check first.');
        const { data, error } = await client.auth.signInAnonymously({
          options: { captchaToken }
        });
        if (error) throw error;
        session = data.session;
      }

      if (!session) throw new Error('Your rating session could not be created. Please try again.');

      const { data, error } = await client.rpc('submit_article_rating', {
        p_article_slug: articleSlug,
        p_rating: selectedRating
      });
      if (error) throw error;

      renderSummary(data?.[0]);
      sessionReady = true;
      submitButton.dataset.saved = '1';
      verifyPanel.hidden = true;
      setSubmitState();
      setStatus('✅ Thank you! Your rating has been saved. You can update it later from this browser.', false, true);
    } catch (error) {
      const message = error?.message || 'Your rating could not be saved. Please try again.';
      setStatus(message, true);
      const { data: { session } } = await client.auth.getSession();
      sessionReady = Boolean(session);
      setSubmitState();
    }
  };

  const loadSummary = async () => {
    try {
      const { data, error } = await client.rpc('article_rating_summary', {
        p_article_slug: articleSlug
      });
      if (error) throw error;
      renderSummary(data?.[0]);
    } catch {
      summary.textContent = 'Reader ratings are temporarily unavailable.';
    }
  };

  const loadOwnRating = async () => {
    try {
      const { data: { session } } = await client.auth.getSession();
      if (!session) return;

      const { data, error } = await client.rpc('my_article_rating', {
        p_article_slug: articleSlug
      });
      if (error) throw error;

      const savedRating = Number(data?.[0]?.rating || 0);
      if (!Number.isInteger(savedRating) || savedRating < 1 || savedRating > 5) return;

      selectedRating = savedRating;
      selectStars();
      sessionReady = true;
      submitButton.dataset.saved = '1';
      verifyPanel.hidden = true;
      setSubmitState();
      setStatus(`Your saved rating is ${savedRating} out of 5. You can update it anytime from this browser.`);
    } catch {
      // Aggregate ratings still work if a saved browser rating cannot be restored.
    }
  };

  starButtons.forEach((button) => {
    button.addEventListener('click', () => {
      selectedRating = Number(button.dataset.ratingValue);
      selectStars();
      setSubmitState();
      if (!sessionReady && !captchaToken) setStatus('Complete the security check above, then submit your rating.');
    });
  });

  submitButton.addEventListener('click', submitRating);
  verifyPanel.hidden = false;
  setSubmitState();
  prepareVerification().catch((error) => {
    setStatus(error?.message || 'The security check could not load. Please refresh and try again.', true);
  });
  loadSummary();
  loadOwnRating();
}
