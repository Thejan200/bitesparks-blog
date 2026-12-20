import { createClient } from 'https://esm.sh/@supabase/supabase-js@2.57.0';

// Separate BiteSparks Blog project (bitesparks-blog-ratings), the same
// project and Turnstile widget as the article ratings. The BiteSparks.com
// project is never used here, so blog comments cannot eat into the recipe
// site's free limit. These are public browser configuration values; access
// is limited by Supabase RLS and RPC permissions, and no secret or
// service-role key is used here. Every comment is saved as "pending" and
// only appears publicly after Thejan approves it in Supabase.
const SUPABASE_URL = 'https://shujpymtxvwxtvbrrtng.supabase.co';
const SUPABASE_PUBLISHABLE_KEY = 'sb_publishable_-DF_4x98wXCrlxSNDie64A_rzUqU0L1';
const TURNSTILE_SITE_KEY = '0x4AAAAAAG4tAWhDz_KcreBb';

const LINK_PATTERN = /(https?:\/\/|www\.|\b[a-z0-9-]+\.(com|net|org|io|co|xyz|info|biz|online|site|shop|click|link|me|tv|app|dev|blog|store|live|top|club|pro|edu|gov|lk|uk|au|ca|de|fr|in|us|gg|cc|ly|to)\b)/i;
// Blocked words: profanity + adult/porn terms. Checked on whole words only
// after normalising common obfuscations (leetspeak, symbols between letters,
// repeated letters), so normal food words such as shiitake, cumin, cocktail
// and chicken breast are never blocked.
const BLOCKED_WORDS = new Set(('fuck fucking fucker fucked motherfucker shit shits bullshit bitch bitches bastard asshole arsehole dick dicks pussy cunt whore slut nigger nigga faggot retard retarded piss cock cocks wanker bollocks damn pakaya ponnaya huththa wesige porn pornography xxx sex sexy sexting nude nudes naked erotic erotica hentai milf dilf blowjob handjob masturbate masturbation orgasm ejaculate semen sperm vagina penis clitoris anal fetish bdsm stripper prostitute hookup cum boobs tits horny viagra cialis fck sht btch dck psy cnt whre slt prn bulshit asholes ashole niger fagot bolocks pusy biches').split(' '));
const containsBlockedWord = (text) => {
  const normalized = text.toLowerCase().replace(/[@]/g, 'a').replace(/[$]/g, 's').replace(/0/g, 'o').replace(/1/g, 'i').replace(/3/g, 'e').replace(/[^a-z ]/g, '').replace(/(.)\1+/g, '$1');
  return normalized.split(' ').some((word) => BLOCKED_WORDS.has(word));
};
const containsLink = (text) => LINK_PATTERN.test(text);

const root = document.querySelector('[data-article-comments]');

if (root) {
  const articleSlug = root.dataset.articleComments;
  const list = root.querySelector('[data-comments-list]');
  const countLine = root.querySelector('[data-comments-count]');
  const form = root.querySelector('[data-comments-form]');
  const nameInput = root.querySelector('[data-comment-name]');
  const bodyInput = root.querySelector('[data-comment-body]');
  const honeypot = root.querySelector('[data-comment-website]');
  const charCount = root.querySelector('[data-comment-chars]');
  const status = root.querySelector('[data-comments-status]');
  const verifyPanel = root.querySelector('[data-comments-verify]');
  const turnstileContainer = root.querySelector('[data-comments-turnstile]');
  const submitButton = root.querySelector('[data-comments-submit]');
  const client = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: false }
  });

  let captchaToken = '';
  let turnstileWidgetId = null;
  let turnstileLoad;
  let verificationStarted = false;
  let sessionReady = false;

  // UX fix: the security check is visible above the submit button from
  // page load, and submit stays disabled (with a clear label) until the
  // check passes or an existing session is found. One click then submits;
  // the visitor never has to click Submit, wait for Cloudflare, and
  // click Submit again.
  const setSubmitState = () => {
    const ready = sessionReady || Boolean(captchaToken);
    submitButton.disabled = !ready;
    submitButton.textContent = ready ? 'Submit comment' : 'Complete the security check above';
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

  const updateChars = () => {
    charCount.textContent = `${bodyInput.value.length} / 1000`;
  };

  // Approved comments only, rendered with textContent so comment text can
  // never inject HTML or scripts into the page. No placeholder or invented
  // comments: an article with none says so plainly.
  const renderComments = (rows, total) => {
    list.replaceChildren();
    if (!rows.length) {
      const empty = document.createElement('p');
      empty.className = 'comments-empty';
      empty.textContent = 'No comments yet. Be the first to comment.';
      list.appendChild(empty);
      countLine.textContent = '';
      return;
    }
    countLine.textContent = total > rows.length
      ? `Showing the latest ${rows.length} of ${total} approved comments.`
      : `${total} approved comment${total === 1 ? '' : 's'}.`;
    rows.forEach((row) => {
      const item = document.createElement('article');
      item.className = 'comment-item';
      const head = document.createElement('p');
      head.className = 'comment-head';
      const name = document.createElement('strong');
      name.textContent = row.display_name;
      const when = document.createElement('span');
      const date = new Date(row.created_at);
      when.textContent = Number.isNaN(date.getTime())
        ? ''
        : ` · ${date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })}`;
      head.append(name, when);
      const body = document.createElement('p');
      body.className = 'comment-body';
      body.textContent = row.body;
      item.append(head, body);
      list.appendChild(item);
    });
  };

  const loadComments = async () => {
    try {
      const [listResult, countResult] = await Promise.all([
        client.rpc('article_comments_list', { p_article_slug: articleSlug, p_limit: 50 }),
        client.rpc('article_comment_count', { p_article_slug: articleSlug })
      ]);
      if (listResult.error) throw listResult.error;
      const rows = listResult.data || [];
      const total = Number(countResult.data?.[0]?.comment_count ?? rows.length);
      renderComments(rows, total);
    } catch {
      list.replaceChildren();
      const unavailable = document.createElement('p');
      unavailable.className = 'comments-empty';
      unavailable.textContent = 'Comments are temporarily unavailable.';
      list.appendChild(unavailable);
      countLine.textContent = '';
    }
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

  // Turnstile gates creation of the anonymous browser session (Supabase
  // CAPTCHA protection). A browser that already has a session from rating
  // or commenting does not repeat it; every comment is still held for
  // moderation and rate-limited in the database either way.
  const prepareVerification = async () => {
    if (verificationStarted) return;
    verificationStarted = true;
    try {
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
        callback: (token) => { captchaToken = token; setSubmitState(); setStatus('Security check complete. You can submit your comment now.'); },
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
    } catch (error) {
      verificationStarted = false;
      setStatus(error?.message || 'The security check could not load. Please refresh and try again.', true);
    }
  };

  const submitComment = async (event) => {
    event.preventDefault();
    const name = nameInput.value.trim().replace(/\s+/g, ' ');
    const body = bodyInput.value.trim();

    if (honeypot.value) {
      setStatus('Your comment could not be saved. Please try again.', true);
      return;
    }
    if (name.length < 2 || name.length > 40) {
      setStatus('Please enter a name between 2 and 40 characters.', true);
      nameInput.focus();
      return;
    }
    if (body.length < 2 || body.length > 1000) {
      setStatus('Please write a comment between 2 and 1000 characters.', true);
      bodyInput.focus();
      return;
    }
    if (containsLink(name) || containsLink(body)) {
      setStatus('Links are not allowed in comments. Please remove the link and try again.', true);
      bodyInput.focus();
      return;
    }
    if (containsBlockedWord(name) || containsBlockedWord(body)) {
      setStatus('Your comment contains words that are not allowed here. Please remove them and try again.', true);
      bodyInput.focus();
      return;
    }

    submitButton.disabled = true;
    let sent = false;
    setStatus('Sending your comment…');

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
      if (!session) throw new Error('Your comment session could not be created. Please try again.');

      const { error } = await client.rpc('submit_article_comment', {
        p_article_slug: articleSlug,
        p_display_name: name,
        p_body: body
      });
      if (error) throw error;

      nameInput.value = '';
      bodyInput.value = '';
      updateChars();
      sessionReady = true;
      verifyPanel.hidden = true;
      setStatus('✅ Thank you! Your comment was sent and will appear after approval.', false, true);
      sent = true;
      submitButton.disabled = true;
      submitButton.textContent = '✓ Comment sent';
      window.setTimeout(setSubmitState, 5000);
    } catch (error) {
      setStatus(error?.message || 'Your comment could not be saved. Please try again.', true);
    } finally {
      if (!sent) setSubmitState();
    }
  };

  bodyInput.addEventListener('input', updateChars);
  form.addEventListener('submit', submitComment);
  verifyPanel.hidden = false;
  setSubmitState();
  prepareVerification();
  updateChars();
  loadComments();
}
