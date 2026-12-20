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

  const setStatus = (message, isError = false) => {
    status.textContent = message;
    status.classList.toggle('is-error', isError);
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
      verifyPanel.hidden = true;
      submitButton.disabled = false;
      setStatus('Your rating is ready to submit.');
      return;
    }

    verifyPanel.hidden = false;
    submitButton.disabled = true;
    setStatus('Complete the security check, then submit your rating.');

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
        submitButton.disabled = false;
        setStatus('Security check complete. Submit your rating when ready.');
      },
      'expired-callback': () => {
        captchaToken = '';
        submitButton.disabled = true;
        setStatus('The security check expired. Please complete it again.', true);
      },
      'error-callback': () => {
        captchaToken = '';
        submitButton.disabled = true;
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
      verifyPanel.hidden = true;
      submitButton.textContent = 'Update rating';
      setStatus('Thank you, your rating has been saved. You can update it later from this browser.');
    } catch (error) {
      const message = error?.message || 'Your rating could not be saved. Please try again.';
      setStatus(message, true);
      const { data: { session } } = await client.auth.getSession();
      submitButton.disabled = !session;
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
      verifyPanel.hidden = true;
      submitButton.disabled = false;
      submitButton.textContent = 'Update rating';
      setStatus(`Your saved rating is ${savedRating} out of 5. You can update it anytime from this browser.`);
    } catch {
      // Aggregate ratings still work if a saved browser rating cannot be restored.
    }
  };

  starButtons.forEach((button) => {
    button.addEventListener('click', async () => {
      selectedRating = Number(button.dataset.ratingValue);
      selectStars();
      try {
        await prepareVerification();
      } catch (error) {
        setStatus(error?.message || 'The security check could not load. Please refresh and try again.', true);
      }
    });
  });

  submitButton.addEventListener('click', submitRating);
  loadSummary();
  loadOwnRating();
}
