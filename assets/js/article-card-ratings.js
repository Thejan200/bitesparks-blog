(() => {
  // Separate BiteSparks Blog rating project (bitesparks-blog-ratings), not
  // the BiteSparks.com project. Public browser configuration only; the RPC
  // exposes aggregate summaries, never voter identities or individual ratings.
  const SUPABASE_URL = 'https://shujpymtxvwxtvbrrtng.supabase.co';
  const SUPABASE_PUBLISHABLE_KEY = 'sb_publishable_-DF_4x98wXCrlxSNDie64A_rzUqU0L1';
  let queued = false;

  const formatCount = count => `${count} rating${count === 1 ? '' : 's'}`;

  const addSummary = (card, row) => {
    const count = Number(row?.rating_count || 0);
    const average = Number(row?.average_rating || 0);
    // No genuine votes yet: show nothing. Never display a placeholder or
    // invented rating on a card.
    if (!count || !Number.isFinite(average)) return;

    const summary = document.createElement('span');
    summary.className = 'article-card-rating';
    summary.setAttribute('aria-label', `${average.toFixed(1)} out of 5 from ${formatCount(count)}`);
    summary.innerHTML = '<span class="article-card-rating__stars" aria-hidden="true">★★★★★</span><span class="article-card-rating__value"></span><span class="article-card-rating__count"></span>';
    summary.querySelector('.article-card-rating__stars').style.setProperty('--rating-fill', `${Math.max(0, Math.min(5, average)) / 5 * 100}%`);
    summary.querySelector('.article-card-rating__value').textContent = average.toFixed(1);
    summary.querySelector('.article-card-rating__count').textContent = `(${count})`;
    const meta = card.querySelector('.meta');
    if (meta) meta.insertAdjacentElement('beforebegin', summary);
    else card.querySelector('h3')?.insertAdjacentElement('afterend', summary);
  };

  const refresh = async () => {
    queued = false;
    const cards = [...document.querySelectorAll('[data-article-card]')]
      .filter(card => !card.dataset.ratingSummaryState);
    if (!cards.length) return;

    cards.forEach(card => { card.dataset.ratingSummaryState = 'loading'; });
    const slugs = [...new Set(cards.map(card => card.dataset.articleCard).filter(Boolean))];
    if (!slugs.length) return;

    try {
      const response = await fetch(`${SUPABASE_URL}/rest/v1/rpc/article_rating_summaries`, {
        method: 'POST',
        headers: {
          apikey: SUPABASE_PUBLISHABLE_KEY,
          Authorization: `Bearer ${SUPABASE_PUBLISHABLE_KEY}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ p_article_slugs: slugs })
      });
      if (!response.ok) throw new Error('Rating summaries unavailable');
      const rows = await response.json();
      const summaries = new Map((Array.isArray(rows) ? rows : []).map(row => [row.article_slug, row]));
      cards.forEach(card => {
        addSummary(card, summaries.get(card.dataset.articleCard));
        card.dataset.ratingSummaryState = 'ready';
      });
    } catch {
      // A card remains clean when a summary cannot be loaded.
      cards.forEach(card => { card.dataset.ratingSummaryState = 'unavailable'; });
    }
  };

  const schedule = () => {
    if (queued) return;
    queued = true;
    window.setTimeout(refresh, 0);
  };

  schedule();
  new MutationObserver(schedule).observe(document.documentElement, { childList: true, subtree: true });
})();
