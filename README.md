# BiteSparks Blog

Article guides for BiteSparks recipes. Live at https://bitesparksblog.com/

Add an article: append to `data/articles.json` with `primaryCategory` + `overlayCategories` from `data/category-taxonomy.json` (same 24 categories and overlay system as BiteSparks.com; match the BiteSparks.com recipe category/tags/country/course), add a unique generated image (never a book image), run `python3 tools/build.py`. Category pages, counts and sitemap update automatically; the build fails if a category is missing or not in the taxonomy. Every article must meet OBJECTIVE.md: history, occasions, common mistakes and tips, nutrition per serving, storage, credible linked sources, Google SEO.

Features: generated hero (`assets/images/hero.svg`), own BiteSparks Blog footer, dark/light toggle (localStorage `bitesparks-blog-theme`, respects prefers-color-scheme), `books.html` with real book covers.
