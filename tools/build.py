#!/usr/bin/env python3
"""BiteSparks Blog, Option C (white + orange minimal) with BiteSparks.com branding.
LOCAL PREVIEW build. Relative paths so it previews from file:// and GitHub Pages subpath.
Canonical/OG URLs stay absolute. Do not push without Thejan's final approval."""
import json, html, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://bitesparksblog.com"
SITE = "BiteSparks Blog"
def esc(s): return html.escape(str(s), quote=True)
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower().strip().replace('&',' and ')).strip('-')
TOTAL = 0
TAX = {"groups": [], "categories": {}}
COUNTS = {}
def cat_label(c): return TAX["categories"].get(c, {}).get("label", c)
def cat_url(c, root=""): return f"{root}categories/{slug(c)}/index.html"
def cat_image(c, root=""): return f"{root}assets/images/categories/{slug(c)}.webp"
def cat_count_label(n): return f"{n} article" if n == 1 else f"{n} articles"
def article_cats(a):
    cats = a.get("categories") or [a.get("primaryCategory") or a.get("category")] + list(a.get("overlayCategories", []))
    return [c for c in cats if c]

CSS = """
:root{--green:#0e241b;--orange:#c2410c;--orange2:#ff7440;--ink:#172019;--muted:#5b665f;--cream:#fffaf2;--line:#f0e2d4;--bg:#ffffff;--surface:#ffffff;--header-bg:rgba(255,255,255,.96);--footer-bg:#14201a;--footer-ink:#c9d8ce;--shadow:0 18px 45px rgba(23,32,25,.12);color-scheme:light}
html[data-theme="dark"]{--orange:#ff8a5c;--ink:#f3ede6;--muted:#b9beb4;--cream:#1d1a17;--line:#3a332c;--bg:#121110;--surface:#1b1917;--header-bg:rgba(18,17,16,.96);--footer-bg:#0b0a09;--footer-ink:#b9beb4;--shadow:0 18px 45px rgba(0,0,0,.5);color-scheme:dark}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);transition:background .25s,color .25s;color:var(--ink);font-family:Inter,system-ui,-apple-system,'Segoe UI',Arial,sans-serif;line-height:1.7}
h1,h2,h3,.serif{font-family:Georgia,'Playfair Display','Times New Roman',serif;line-height:1.15;color:var(--ink)}
a{color:var(--orange)}img{max-width:100%}
header{position:sticky;top:0;z-index:20;background:var(--header-bg);backdrop-filter:blur(8px);border-bottom:3px solid var(--orange);box-shadow:0 4px 20px rgba(0,0,0,.06)}
.bar{max-width:1180px;margin:auto;padding:12px 24px;display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:11px;text-decoration:none;color:var(--ink);font-weight:800;font-size:25px;letter-spacing:-.02em}
.logo img{width:44px;height:44px;border-radius:50%;display:block;background:transparent}
.logo .sparks{color:var(--orange)}.logo .blog{font-size:12px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:#fff;background:var(--orange);border-radius:999px;padding:4px 10px;margin-left:2px}
nav{display:flex;gap:6px;margin-left:auto;flex-wrap:wrap;align-items:center}nav a{color:var(--ink);text-decoration:none;font-size:15px;font-weight:600;padding:8px 12px;border-radius:999px}
nav a:hover,nav a:focus{background:var(--cream);color:var(--orange);outline:none}
nav a.cta{background:var(--orange);color:#fff}nav a.cta:hover{background:var(--orange2)}
.hero{background:linear-gradient(180deg,var(--cream),var(--bg));border-bottom:1px solid var(--line)}
.hero-in{max-width:1180px;margin:auto;padding:64px 24px 56px;display:grid;grid-template-columns:1.05fr .95fr;gap:48px;align-items:center}
.eyebrow{font-size:12px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--orange);margin:0 0 14px}
.hero h1{font-size:clamp(42px,6vw,72px);margin:0 0 18px;letter-spacing:-.02em}.hero h1 .o{color:var(--orange);display:block}
.lede{font-size:19px;color:var(--muted);max-width:560px;margin:0 0 28px}
.btn{display:inline-block;background:var(--orange);color:#fff!important;text-decoration:none;font-weight:800;padding:14px 26px;border-radius:14px;box-shadow:0 10px 24px rgba(232,93,37,.30)}
.btn:hover{background:#9a3412}.btn.ghost{background:var(--surface);color:var(--ink)!important;border:2px solid var(--orange);box-shadow:none;margin-left:10px}
.hero figure{margin:0}.hero figure img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:24px;box-shadow:var(--shadow);display:block}
.hero figcaption{font-size:13px;color:var(--muted);margin-top:10px;text-align:center}
.hero h1 em{color:var(--orange);font-style:italic}
.hero-search{display:flex;gap:8px;max-width:520px;margin:0 0 22px;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:6px;box-shadow:0 10px 28px rgba(23,32,25,.08)}
.hero-search input{flex:1;border:0;background:transparent;color:var(--ink);font:inherit;font-size:16px;padding:10px 14px;outline:none;min-width:0}
.hero-search button{border:0;background:var(--orange);color:#fff;font-weight:800;padding:12px 20px;border-radius:12px;cursor:pointer;font:inherit}
.hero-search button:hover{background:#9a3412}
.hero-chips{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0 0}
.hero-chips a{text-decoration:none;font-weight:700;font-size:14px;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:7px 14px}
.hero-chips a:hover{color:var(--orange);border-color:var(--orange)}
.hero figure{position:relative}.hero-badge{position:absolute;left:18px;bottom:44px;background:rgba(18,17,16,.88);color:#fff;border-radius:14px;padding:12px 16px;font-size:14px;line-height:1.45;box-shadow:var(--shadow)}
.hero-badge strong{display:block;color:var(--orange2);font-size:12px;letter-spacing:.12em;text-transform:uppercase}
.wrap{max-width:1180px;margin:auto;padding:56px 24px}
.sec-head{display:flex;align-items:end;justify-content:space-between;gap:20px;margin-bottom:26px;flex-wrap:wrap}
.sec-head h2{font-size:clamp(30px,4vw,42px);margin:0}.sec-head p{color:var(--muted);margin:6px 0 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:28px}
.card{background:var(--surface);border:1px solid var(--line);border-top:5px solid var(--orange);border-radius:20px;overflow:hidden;box-shadow:0 8px 28px rgba(23,32,25,.07);transition:transform .18s,box-shadow .18s}
.card:hover{transform:translateY(-4px);box-shadow:var(--shadow)}
.card img{width:100%;height:220px;object-fit:cover;display:block}
.card .pad{padding:24px}.card h3{font-size:24px;margin:8px 0 10px}.card h3 a{color:var(--ink);text-decoration:none}.card h3 a:hover{color:var(--orange)}
.card p{color:var(--muted);margin:0 0 14px}.meta{font-size:13.5px;color:var(--muted);font-weight:600}
.read{font-weight:800;text-decoration:none}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:24px}
.step{background:var(--cream);border:1px solid var(--line);border-radius:20px;padding:28px}
.step .n{width:44px;height:44px;border-radius:50%;background:var(--orange);color:#fff;font-weight:800;display:grid;place-items:center;font-size:19px;margin-bottom:16px}
.step h3{margin:0 0 8px;font-size:22px}.step p{color:var(--muted);margin:0}
.band{background:var(--green);border-radius:26px;padding:44px;color:#e9f2ec;display:flex;justify-content:space-between;align-items:center;gap:28px;flex-wrap:wrap}
.band h2{color:#fff;margin:0 0 8px;font-size:34px}.band p{margin:0;color:#c4d6ca;max-width:560px}
article{max-width:820px;margin:auto;padding:52px 24px 64px}
.crumb{font-size:14px;color:var(--muted);margin-bottom:22px}.crumb a{text-decoration:none;font-weight:700}
article h1{font-size:clamp(36px,5.4vw,56px);margin:0 0 16px;letter-spacing:-.015em}
article h2{font-size:31px;margin:46px 0 14px}article h3{font-size:22px;margin:30px 0 10px}
article p{font-size:18px;color:var(--ink)}
.heroimg{width:100%;border-radius:22px;box-shadow:var(--shadow);margin:26px 0 8px;display:block}
.toc{background:var(--cream);border:1px solid var(--line);border-radius:18px;padding:22px 26px;margin:30px 0}
.toc strong{display:block;margin-bottom:8px}.toc a{display:block;text-decoration:none;padding:3px 0;font-weight:600}
.cta-box{background:var(--green);color:#e9f2ec;border-radius:22px;padding:34px;margin:44px 0}
.cta-box h2{color:#fff;margin-top:0}.cta-box p{color:#c4d6ca}
.tags{display:flex;gap:8px;flex-wrap:wrap;margin:34px 0}.tags a{text-decoration:none;background:var(--cream);border:1px solid var(--line);border-radius:999px;padding:5px 13px;font-size:13.5px;font-weight:700;color:var(--ink)}
footer{background:var(--footer-bg);color:var(--footer-ink);margin-top:20px;border-top:3px solid var(--orange)}footer .logo{color:#fff}
.foot{max-width:1180px;margin:auto;padding:52px 24px 30px;display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;gap:40px}
.foot h4{color:#fff;margin:0 0 14px;font-size:16px}.foot a{display:block;width:fit-content;max-width:100%;color:var(--footer-ink);text-decoration:none;padding:4px 0}.foot a:hover{color:var(--orange2)}
.foot .tag{max-width:320px}.copy{max-width:1180px;margin:auto;padding:18px 24px 30px;border-top:1px solid rgba(255,255,255,.14);font-size:14px;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.theme-toggle{display:inline-flex;align-items:center;justify-content:center;width:42px;height:40px;padding:0;border:1px solid #d0c5b7;border-radius:11px;background:#ebe4da;color:#172019;font:600 16px 'DM Sans',Inter,system-ui,sans-serif;cursor:pointer;transition:background .2s,border-color .2s,transform .2s;flex:0 0 auto}.theme-toggle .theme-icon{font-size:17px;line-height:1}.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.theme-toggle:hover{transform:translateY(-1px);background:#f3e7d8}
.theme-toggle:focus-visible{outline:3px solid rgba(232,93,37,.45);outline-offset:2px}
html[data-theme="dark"] .theme-toggle{background:#252a27;border-color:#414741;color:#f4f1eb}
html[data-theme="dark"] .theme-toggle:hover{background:#303631}
@media(max-width:860px){.theme-toggle{margin-left:auto}}
.books-grid{display:grid;grid-template-columns:1fr 1fr;gap:32px;max-width:900px}@media(max-width:700px){.books-grid{grid-template-columns:1fr}}
.book{background:var(--surface);border:1px solid var(--line);border-top:5px solid var(--orange);border-radius:20px;overflow:hidden;box-shadow:0 8px 28px rgba(23,32,25,.07);text-align:center;padding:28px}
.book img{width:220px;aspect-ratio:5/8;object-fit:cover;border-radius:10px;box-shadow:var(--shadow);display:block;margin:0 auto 20px}
.book h3{font-size:26px;margin:0 0 10px}.book p{color:var(--muted)}

.count-pill{display:inline-block;background:var(--orange);color:#fff;border-radius:999px;padding:3px 12px;font-size:13px;font-weight:800;vertical-align:middle}
.hero-stats{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0 0}.hero-stats span{background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:7px 14px;font-weight:800;font-size:14px}.hero-stats strong{color:var(--orange)}
.cat-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px}
.cat-card{display:block;background:var(--surface);border:1px solid var(--line);border-top:5px solid var(--orange);border-radius:20px;padding:0;overflow:hidden;text-decoration:none;color:var(--ink);box-shadow:0 8px 28px rgba(23,32,25,.07);transition:transform .18s,box-shadow .18s}
.cat-card img.cat-img{width:100%;height:170px;object-fit:cover;display:block}
.cat-card .cat-body{padding:20px 24px 24px}
.cat-count{display:inline-block;background:var(--orange);color:#fff;border-radius:999px;padding:3px 12px;font-size:13px;font-weight:800;margin:0 0 10px}
a.cat-card:hover{transform:translateY(-4px);box-shadow:var(--shadow);color:var(--ink)}
.cat-card .icon{font-size:30px}.cat-card h3{font-size:23px;margin:0 0 6px}.cat-card p{color:var(--muted);margin:0 0 12px;font-size:14.5px}
.cat-card.empty{opacity:.62;border-top-color:var(--line)}
.cat-group{margin:0 0 52px}.cat-group h2{font-size:32px;margin:0 0 6px}.cat-group>p{color:var(--muted);margin:0 0 22px}
.cat-chips{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}.cat-chips a{text-decoration:none;background:var(--cream);border:1px solid var(--line);border-radius:999px;padding:5px 13px;font-size:13.5px;font-weight:700;color:var(--ink)}.cat-chips a:hover{color:var(--orange);border-color:var(--orange)}.cat-chips a.primary{background:var(--orange);color:#fff;border-color:var(--orange)}
.card .cat-chips{margin:12px 0 0}.card .cat-chips a{font-size:12.5px;padding:3px 10px}
.dropdown{position:relative}.dropdown>button{background:none;border:0;font:inherit;font-size:15px;font-weight:600;color:var(--ink);padding:8px 12px;border-radius:999px;cursor:pointer}.dropdown>button:hover{background:var(--cream);color:var(--orange)}
.dropdown-menu{display:none;position:absolute;right:0;top:calc(100% + 8px);background:var(--surface);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);padding:10px;min-width:230px;z-index:30}
.dropdown.open .dropdown-menu{display:block}
.dropdown-menu a{display:block;border-radius:10px}
.save-btn{border:1px solid var(--line);background:var(--surface);color:var(--ink);border-radius:999px;padding:7px 14px;font:inherit;font-weight:700;cursor:pointer}.save-btn.saved{background:var(--orange);color:#fff;border-color:var(--orange)}
.card-actions{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:16px}
.related{margin:56px 0 10px}.related h2{margin:0 0 8px}.related .grid{grid-template-columns:repeat(3,1fr);gap:20px;margin-top:24px}.related .card img{height:160px}.related .card h3{font-size:20px}@media(max-width:760px){.related .grid{grid-template-columns:1fr}}
.search-bar{display:flex;gap:8px;max-width:560px;margin:0 0 28px;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:6px;box-shadow:0 10px 28px rgba(23,32,25,.08)}
.search-bar input{flex:1;border:0;background:transparent;color:var(--ink);font:inherit;padding:10px 14px;outline:none;min-width:0}
.search-bar button{border:0;background:var(--orange);color:#fff;font-weight:800;padding:12px 20px;border-radius:12px;cursor:pointer;font:inherit}
.pagination{display:flex;gap:8px;justify-content:center;align-items:center;margin:40px 0 8px;flex-wrap:wrap}
.pagination button{min-width:42px;height:42px;border:1px solid var(--line);background:var(--surface);color:var(--ink);border-radius:12px;font:inherit;font-weight:700;cursor:pointer;padding:0 14px}
.pagination button.current{background:var(--orange);color:#fff;border-color:var(--orange)}
.pagination button:disabled{opacity:.45;cursor:default}html[data-theme="dark"] .logo .blog,html[data-theme="dark"] nav a.cta,html[data-theme="dark"] .btn,html[data-theme="dark"] .hero-search button,html[data-theme="dark"] .step .n,html[data-theme="dark"] .count-pill,html[data-theme="dark"] .cat-count,html[data-theme="dark"] .cat-chips a.primary,html[data-theme="dark"] .save-btn.saved,html[data-theme="dark"] .search-bar button,html[data-theme="dark"] .pagination button.current,html[data-theme="dark"] #ads-accept{background:#c2410c}
.saved-link{font-weight:700}
.article-rating{background:var(--cream);border:1px solid var(--line);border-radius:22px;padding:30px;margin:44px 0}
.article-rating h2{margin:0 0 8px;font-size:31px}
.article-rating-summary{margin:0 0 18px;color:var(--muted);font-weight:700;font-size:16px}
.rating-stars{display:flex;gap:5px;margin:0 0 14px}
.rating-star{appearance:none;border:0;background:transparent;color:#8a8578;font-size:34px;line-height:1;padding:3px;cursor:pointer}
.rating-star:hover,.rating-star:focus-visible,.rating-star.is-selected{color:#b45309}
.rating-star:focus-visible{outline:2px solid var(--orange);outline-offset:2px;border-radius:5px}
.rating-status,.rating-disclosure,.rating-verification p{color:var(--muted);font-size:14px;margin:0 0 14px}
.rating-status.is-error{color:#a52a2a}
.rating-verification{margin:14px 0}.rating-verification[hidden]{display:none}
.rating-submit{border:0;cursor:pointer;font:inherit}
.rating-submit[disabled]{cursor:not-allowed;opacity:.55}
.rating-disclosure{margin:14px 0 0;font-size:12px}
.article-card-rating{display:inline-flex;align-items:center;gap:5px;margin:10px 0 2px;color:var(--muted);font-size:13px;font-weight:700;line-height:1.3}
.article-card-rating__stars{--rating-fill:0%;background:linear-gradient(90deg,#b45309 var(--rating-fill),#8a8578 var(--rating-fill));background-clip:text;-webkit-background-clip:text;color:transparent;font-size:15px;letter-spacing:1px;line-height:1}
.article-card-rating__count{font-weight:600;color:var(--muted)}
.article-comments{background:var(--cream);border:1px solid var(--line);border-radius:22px;padding:30px;margin:44px 0}
.article-comments h2{margin:0 0 8px;font-size:31px}
.comments-count,.comments-empty{color:var(--muted);font-weight:700;font-size:16px;margin:0 0 18px}
.comment-item{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:16px 20px;margin:0 0 14px}
.comment-head{margin:0 0 6px;font-size:15px}.comment-head span{color:var(--muted);font-weight:600}
.comment-body{margin:0;font-size:16px;white-space:pre-wrap;overflow-wrap:anywhere}
.comments-form{margin-top:26px}.comments-form label{display:block;font-weight:800;font-size:15px;margin:0 0 16px}
.comments-form input[type="text"],.comments-form textarea{display:block;width:100%;margin-top:7px;border:1px solid var(--line);border-radius:13px;background:var(--surface);color:var(--ink);font:inherit;font-weight:400;font-size:16px;padding:12px 15px}
.comments-form textarea{min-height:120px;resize:vertical}
.comments-form input:focus-visible,.comments-form textarea:focus-visible{outline:2px solid var(--orange);outline-offset:2px}
.comment-chars{display:block;text-align:right;color:var(--muted);font-size:12.5px;font-weight:600;margin-top:5px}
.comment-honeypot{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.comments-status,.comments-disclosure,.comments-verification p{color:var(--muted);font-size:14px;margin:0 0 14px}
.comments-status.is-error{color:#a52a2a}
.comments-verification{margin:14px 0}.comments-verification[hidden]{display:none}
.comments-submit{border:0;cursor:pointer;font:inherit}
.comments-submit[disabled]{cursor:not-allowed;opacity:.55}
.comments-disclosure{margin:14px 0 0;font-size:12px}
@media(max-width:520px){.article-rating,.article-comments{padding:22px}.rating-star{font-size:30px}}
@media(max-width:860px){.hero-in{grid-template-columns:1fr;padding-top:44px}.foot{grid-template-columns:1fr}.btn.ghost{margin:10px 0 0}.band{padding:32px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
/* Dark-mode comments/ratings fix */
.comment-item{background:var(--surface);color:var(--ink)}
.comment-body{color:var(--ink)}
.comments-form input[type="text"],.comments-form textarea{background:var(--surface);color:var(--ink);caret-color:var(--ink)}
.comments-form input::placeholder,.comments-form textarea::placeholder{color:var(--muted);opacity:1}
.comments-status.is-error,.rating-status.is-error{color:#a52a2a}
html[data-theme="dark"] .comments-status.is-error,html[data-theme="dark"] .rating-status.is-error{color:#ff9d9d}
html[data-theme="dark"] .comments-status.is-success,html[data-theme="dark"] .rating-status.is-success{color:#b7f0c2}
html[data-theme="dark"] .rating-star{color:#8a8578}
html[data-theme="dark"] .rating-star:hover,html[data-theme="dark"] .rating-star.is-selected{color:#ffb04d}
/* Adsterra consent-gated ads: fixed-height reserved slots, zero CLS.
   Consent state is set on <html data-ads-consent> by a tiny inline script in
   <head> before first paint (returning visitors), then kept in sync by
   cookieconsent-config.js:
   - accepted: exact slot height (label 22px + creative) is reserved from
     first paint, so the ad filling in moves nothing. Article rail columns
     also exist from first paint, so the article never narrows after load.
   - rejected / undecided: slots stay display:none with no label and no
     reserved blank space, so reading layout is completely undisturbed.
     Accepting expands the fixed-height slots at the click itself; the
     creative then fills the reserved box without any further shift.
   Heights are fixed (not min-height) with overflow hidden, so a late,
   slow or oversized fill can never push content. The 728 slot serves the
   320x50 unit at <=820px (where 728 would clip), matching the loader. */
.ad-slot{display:none}
html[data-ads-consent="accepted"] .ad-slot,.ad-slot.ad-slot--live{display:block;margin:32px auto;text-align:center;max-width:100%;overflow:hidden}
html[data-ads-consent="accepted"] .ad-slot[data-ad="728x90"],.ad-slot.ad-slot--live[data-ad="728x90"]{height:112px}
html[data-ads-consent="accepted"] .ad-slot[data-ad="300x250"],.ad-slot.ad-slot--live[data-ad="300x250"]{height:272px;width:300px}
html[data-ads-consent="accepted"] .ad-slot[data-ad="native"],.ad-slot.ad-slot--live[data-ad="native"]{height:272px;max-width:820px}
@media(max-width:820px){html[data-ads-consent="accepted"] .ad-slot[data-ad="728x90"],.ad-slot.ad-slot--live[data-ad="728x90"]{height:72px}}
@media(max-width:760px){html[data-ads-consent="accepted"] .ad-slot[data-ad="native"],.ad-slot.ad-slot--live[data-ad="native"]{height:342px}}
.ad-label{font-size:11px;font-weight:700;line-height:16px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin:0 0 6px;text-align:center}
/* Article side rails: 300x250 sticky, wide desktop only (>=1280px), in their
   own grid columns so they never overlay or interrupt the article text.
   Below 1280px the rails are display:none and the loader never loads them.
   The end-of-article banner is the mirror image: it only exists below
   1280px, where there are no rails, keeping articles at 3 units on desktop
   (2 rails + end native) and 2 on mobile/tablet (end native + end banner). */
.ad-rail{display:none}
@media(min-width:1280px){html[data-ads-consent="accepted"] .article-layout,.article-layout:has(.ad-rail .ad-slot--live){display:grid;grid-template-columns:300px minmax(0,820px) 300px;gap:24px;justify-content:center;max-width:1548px;margin:auto;padding:0 24px}html[data-ads-consent="accepted"] .article-layout article,.article-layout:has(.ad-rail .ad-slot--live) article{width:100%}html[data-ads-consent="accepted"] .ad-rail,.article-layout:has(.ad-rail .ad-slot--live) .ad-rail{display:block;padding-top:52px}.ad-rail .ad-slot{position:sticky;top:96px;margin:0 auto}html[data-ads-consent="accepted"] .ad-slot[data-ad-maxwidth="1279"],.ad-slot.ad-slot--live[data-ad-maxwidth="1279"]{display:none}}
@media(min-width:1280px) and (max-width:1499px){html[data-ads-consent="accepted"] .article-layout .related .grid,.article-layout:has(.ad-rail .ad-slot--live) .related .grid{grid-template-columns:1fr}}
#ads-consent{position:fixed;left:16px;right:16px;bottom:16px;z-index:60;max-width:560px;margin:auto;background:var(--surface);color:var(--ink);border:2px solid var(--orange);border-radius:18px;box-shadow:var(--shadow);padding:20px 22px}
#ads-consent h2{margin:0 0 8px;font-size:22px}#ads-consent p{margin:0 0 14px;color:var(--muted)}
#ads-consent button{font:inherit;font-weight:800;border-radius:12px;padding:11px 20px;cursor:pointer;margin-right:10px}
#ads-accept{background:var(--orange);color:#fff;border:2px solid var(--orange)}
#ads-decline{background:transparent;color:var(--ink);border:2px solid var(--line)}
#ads-consent.attention{animation:consent-pulse 1s ease-in-out 3}
@keyframes consent-pulse{0%,100%{transform:translateY(0);box-shadow:var(--shadow)}50%{transform:translateY(-8px);box-shadow:0 0 0 6px rgba(232,93,37,.35),var(--shadow)}}
@media(prefers-reduced-motion:reduce){#ads-consent.attention{animation:none;outline:4px solid rgba(232,93,37,.5)}}
.cookie-settings-btn{background:none;border:0;padding:4px 0;font:inherit;color:var(--footer-ink);cursor:pointer;text-align:left}
.cookie-settings-btn:hover{color:var(--orange2)}

/* Who's Thejan Mahakumbura page */
.who-wrap{padding-top:36px;padding-bottom:44px}
.who-wrap h1{font-size:clamp(36px,5vw,52px);margin:0 0 14px}
.who-lede{font-size:18px;max-width:860px;margin:0 0 16px}
.who-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin:28px 0 8px}
.who-card{background:var(--surface);border:1px solid var(--line);border-top:5px solid var(--orange);border-radius:20px;padding:26px;box-shadow:0 8px 28px rgba(23,32,25,.07)}
.who-card h2{font-size:27px;margin:0 0 10px;color:var(--ink)}
.who-card p{color:var(--muted);margin:0 0 18px}
.who-btn{display:inline-block}
.who-books{display:flex;gap:18px;align-items:stretch;margin:22px 0 10px}
.who-book{flex:1 1 0;background:var(--surface);border:1px solid var(--line);border-top:5px solid var(--orange);border-radius:20px;padding:20px;box-shadow:0 8px 28px rgba(23,32,25,.07);display:flex;flex-direction:column}
.who-book img{width:100%;aspect-ratio:5/8;object-fit:cover;border-radius:12px;display:block;margin:0 0 16px}
.who-book h3{font-size:21px;margin:0 0 8px;color:var(--ink)}
.who-book p{color:var(--muted);margin:0 0 16px;flex:1}
.who-buy{display:block;text-align:center;margin:0 0 10px;padding:12px 10px}
.who-buy.ghost{margin-left:0}
.who-arrow{align-self:center;flex:0 0 64px;width:64px;height:64px;border-radius:50%;background:var(--orange);color:#fff!important;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:800;text-decoration:none;box-shadow:0 10px 24px rgba(232,93,37,.30)}
.who-arrow:hover{background:#9a3412}
.who-note{color:var(--muted);font-size:14px}
.who-actions{display:flex;gap:14px;flex-wrap:wrap;margin:26px 0 0}
@media(max-width:900px){.who-cards{grid-template-columns:1fr}.who-books{flex-wrap:wrap}.who-book{flex:1 1 42%}.who-arrow{margin:6px auto}}
@media(max-width:520px){.who-book{flex:1 1 100%}}

/* FAQ dropdowns: same details/summary pattern as the bitesparks.com recipe
   FAQ (.faq-list / .faq-item), styled with blog variables so light and dark
   themes both work. Native details needs no JavaScript, starts collapsed
   (no layout shift, ad slots untouched) and is keyboard accessible. */
.faq-list{display:grid;gap:10px;margin:0 0 8px}
.faq-item{border:1px solid var(--line);border-radius:16px;padding:6px 20px;background:var(--surface);color:var(--ink);transition:border-color .2s,background .2s}
.faq-item:hover{border-color:var(--orange)}
.faq-item[open]{background:var(--cream)}
.faq-item summary{cursor:pointer;list-style:none;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:12px 0;font-weight:700;color:var(--ink)}
.faq-item summary::-webkit-details-marker{display:none}
.faq-item summary h3{margin:0;font-size:19px;line-height:1.35}
.faq-item summary::after{content:"";flex:0 0 auto;width:10px;height:10px;border-right:2.5px solid var(--orange);border-bottom:2.5px solid var(--orange);transform:rotate(45deg);transition:transform .25s ease;margin-right:4px}
.faq-item[open] summary::after{transform:rotate(225deg)}
.faq-item summary:focus-visible{outline:3px solid rgba(232,93,37,.45);outline-offset:3px;border-radius:8px}
.faq-item>p{margin:2px 0 16px;color:var(--ink)}
.faq-item[open]>p{animation:faq-open .28s ease}
@keyframes faq-open{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:none}}
@media(max-width:520px){.faq-item{padding:4px 16px}.faq-item summary h3{font-size:17.5px}}
@media(prefers-reduced-motion:reduce){.faq-item[open]>p{animation:none}.faq-item summary::after{transition:none}}
"""

def shell(title, desc, canonical, body, root="", extra=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="p:domain_verify" content="076ccdbc5e6e2b64fb5a75f7580b98e5"/>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}assets/images/favicon.svg?v=3"><link rel="stylesheet" href="{root}assets/css/style.css?v=6"><link rel="stylesheet" href="{root}assets/vendor/cookieconsent.css?v=1"><link rel="stylesheet" href="{root}assets/css/cookieconsent-theme.css?v=1">{extra}
<script>(function(){{try{{var t=localStorage.getItem('bitesparks-blog-theme');if(t!=='dark'&&t!=='light'){{t=window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}}document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script><script>(function(){{var s='undecided';try{{var m=document.cookie.match(/(?:^|; )bitesparksblog_cookie_consent=([^;]*)/);if(m){{var c=JSON.parse(decodeURIComponent(m[1]));if(c&&c.revision===1&&Array.isArray(c.categories))s=c.categories.indexOf('ads')>-1?'accepted':'rejected';}}else{{var l=localStorage.getItem('bitesparksblog-ads-consent');if(l==='accepted')s='accepted';else if(l==='declined')s='rejected';}}}}catch(e){{s='undecided';}}document.documentElement.setAttribute('data-ads-consent',s);}})();</script><script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3013687081262680" crossorigin="anonymous"></script></head><body>
<header><div class="bar">
<a class="logo" href="{root}index.html"><img src="{root}assets/images/logo.webp?v=4" alt="BiteSparks Blog logo" width="44" height="44"><span>Bite<span class="sparks">Sparks</span></span><span class="blog">Blog</span></a>
<nav aria-label="Main"><a href="{root}index.html">Home</a><a href="{root}articles/index.html">Articles</a><a href="{root}categories.html">Categories</a><a href="https://bitesparks.com/recipes.html">Recipes</a><a href="{root}books.html">Books</a><span class="dropdown"><button type="button" aria-haspopup="true" aria-expanded="false">Legal &amp; Privacy ▾</button><span class="dropdown-menu"><a href="{root}about.html">About</a><a href="{root}whos-thejan-mahakumbura.html">Who's Thejan Mahakumbura</a><a href="{root}contact.html">Contact</a><a href="{root}privacy.html">Privacy Policy</a><a href="{root}terms.html">Terms &amp; Conditions</a><a href="{root}disclaimer.html">Disclaimer</a><a href="{root}cookie-policy.html">Cookie Policy</a><a href="{root}editorial-standards.html">Editorial Standards</a></span></span><a class="saved-link" href="{root}saved.html">♡ Saved</a><a class="cta" href="https://bitesparks.com">BiteSparks.com</a></nav><button type="button" class="theme-toggle" id="theme-toggle" title="Switch theme" aria-label="Switch to dark mode" aria-pressed="false"><span class="theme-icon" aria-hidden="true">☾</span><span class="sr-only">Switch to dark mode</span></button>
</div></header>
{body}
<footer><div class="foot">
<div><a class="logo" href="{root}index.html"><img src="{root}assets/images/logo.webp?v=4" alt="" width="44" height="44"><span>Bite<span class="sparks">Sparks</span></span><span class="blog">Blog</span></a>
<p class="tag">The BiteSparks Blog, recipe stories, history and kitchen technique, explained properly. For the full step-by-step recipes, visit our main site.</p><a href="mailto:hello@bitesparksblog.com">hello@bitesparksblog.com</a></div>
<div><h4>BiteSparks Blog</h4><a href="{root}index.html">Home</a><a href="{root}articles/index.html">Articles</a><a href="{root}categories.html">Categories</a><a href="https://bitesparks.com/recipes.html">Recipes</a><a href="{root}books.html">Books</a></div>
<div><h4>Legal &amp; Privacy</h4><a href="{root}about.html">About</a><a href="{root}whos-thejan-mahakumbura.html">Who's Thejan Mahakumbura</a><a href="{root}contact.html">Contact</a><a href="{root}privacy.html">Privacy Policy</a><a href="{root}terms.html">Terms &amp; Conditions</a><a href="{root}disclaimer.html">Disclaimer</a><a href="{root}cookie-policy.html">Cookie Policy</a><a href="{root}editorial-standards.html">Editorial Standards</a><button type="button" class="cookie-settings-btn" onclick="window.bitesparksCookieSettings&&window.bitesparksCookieSettings()">Cookie Settings</button></div>
<div><h4>Main Site</h4><a href="https://bitesparks.com">BiteSparks.com, All Recipes</a><h4 style="margin-top:18px">Follow BiteSparks</h4><a href="https://www.facebook.com/profile.php?id=61597503547839" rel="noopener me" aria-label="BiteSparks on Facebook">Facebook</a><a href="https://www.instagram.com/bitesparks001" rel="noopener me" aria-label="BiteSparks on Instagram">Instagram</a><a href="https://www.threads.com/@bitesparks001" rel="noopener me" aria-label="BiteSparks on Threads">Threads</a><a href="https://www.pinterest.com/BiteSparks" rel="noopener me" aria-label="BiteSparks on Pinterest">Pinterest</a></div>
</div><div class="copy"><span>© 2026 BiteSparks Blog by Thejan Mahakumbura. All rights reserved.</span><span>Read the story here · Cook it on BiteSparks.com</span></div></footer>
<script>(function(){{var b=document.getElementById('theme-toggle');function paint(){{var d=document.documentElement.getAttribute('data-theme')==='dark';b.innerHTML='<span class="theme-icon" aria-hidden="true">'+(d?'☀':'☾')+'</span><span class="sr-only">'+(d?'Switch to light mode':'Switch to dark mode')+'</span>';b.setAttribute('aria-pressed',d?'true':'false');b.setAttribute('aria-label',d?'Switch to light mode':'Switch to dark mode');}}paint();b.addEventListener('click',function(e){{var d=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';document.documentElement.setAttribute('data-theme',d);try{{localStorage.setItem('bitesparks-blog-theme',d);}}catch(e){{}}paint();}});}})();</script>
<script>(function(){{var KEY='bitesparks-blog-saved';function get(){{try{{return JSON.parse(localStorage.getItem(KEY))||[]}}catch(e){{return[]}}}}function set(v){{try{{localStorage.setItem(KEY,JSON.stringify(v))}}catch(e){{}}}}
function paint(){{var s=get();document.querySelectorAll('.saved-count').forEach(function(e){{e.textContent=s.length?'('+s.length+')':''}});
document.querySelectorAll('[data-save]').forEach(function(b){{var on=s.indexOf(b.getAttribute('data-save'))>-1;b.classList.toggle('saved',on);b.textContent=on?'♥ Saved':'♡ Save';b.setAttribute('aria-pressed',on)}});}}
document.addEventListener('click',function(e){{var b=e.target.closest('[data-save]');if(b){{var id=b.getAttribute('data-save'),s=get(),i=s.indexOf(id);i>-1?s.splice(i,1):s.push(id);set(s);paint();document.dispatchEvent(new CustomEvent('saved-changed'));}}
var d=e.target.closest('.dropdown>button');document.querySelectorAll('.dropdown').forEach(function(x){{if(x!== (d&&d.parentElement))x.classList.remove('open');var xb=x.querySelector('button');if(xb)xb.setAttribute('aria-expanded','false')}});if(d){{d.parentElement.classList.toggle('open');d.setAttribute('aria-expanded',d.parentElement.classList.contains('open'))}}}});
paint();}})();</script>
<script src="{root}assets/js/article-card-ratings.js" defer></script>
<script src="{root}assets/js/consent-watchdog.js?v=2"></script>
<script type="module" src="{root}assets/js/cookieconsent-config.js?v=3"></script>
</body></html>"""

def card(a, root=""):
    chips = "".join(f'<a class="{"primary" if c == a.get("primaryCategory") else ""}" href="{cat_url(c, root)}">{esc(cat_label(c))}</a>' for c in article_cats(a)[:4])
    return f"""<div class="card" data-article-card="{a['id']}" data-search="{esc((a['title']+' '+a['description']+' '+a['category']+' '+' '.join(article_cats(a))+' '+ ' '.join(a.get('tags',[]))).lower())}"><a href="{root}articles/{a['id']}/index.html"><img src="{root}{a['image']}" alt="{esc(a['imageAlt'])}" loading="lazy"></a>
<div class="pad"><p class="eyebrow">{esc(a['eyebrow'])}</p><h3><a href="{root}articles/{a['id']}/index.html">{esc(a['title'])}</a></h3>
<p>{esc(a['description'])}</p><div class="cat-chips">{chips}</div><p class="meta" style="margin-top:12px">{esc(a['datePublished'])} · {esc(a['author'])}</p>
<div class="card-actions"><a class="read" href="{root}articles/{a['id']}/index.html">Read article →</a><button type="button" class="save-btn" data-save="{a['id']}" aria-pressed="false">♡ Save</button></div></div></div>"""

def related_articles(a, arts, limit=3):
    def score(x):
        return (1 if x.get("primaryCategory") == a.get("primaryCategory") else 0,
                len(set(x.get("overlayCategories", [])) & set(a.get("overlayCategories", []))),
                x.get("datePublished", ""))
    return sorted((x for x in arts if x["id"] != a["id"]), key=score, reverse=True)[:limit]

def main():
    global TOTAL, TAX, COUNTS
    data = json.loads((ROOT/"data/articles.json").read_text()); arts = data["articles"]
    TAX = json.loads((ROOT/"data/category-taxonomy.json").read_text())
    TOTAL = len(arts)
    for a in arts:
        assert a.get("primaryCategory") in TAX["categories"], f"{a['id']}: primaryCategory missing/not in taxonomy"
        assert all(c in TAX["categories"] for c in a.get("overlayCategories", [])), f"{a['id']}: overlay not in taxonomy"
        assert set(article_cats(a)) == {a["primaryCategory"], *a.get("overlayCategories", [])}, f"{a['id']}: categories mismatch"
    COUNTS = {c: sum(1 for a in arts if c in article_cats(a)) for c in TAX["categories"]}
    for c in TAX["categories"]:
        assert (ROOT/"assets/images/categories"/f"{slug(c)}.webp").exists(), f"category image missing: {c}"
    (ROOT/"assets/css").mkdir(parents=True, exist_ok=True)
    (ROOT/"assets/css/style.css").write_text(CSS)
    a0 = arts[0]
    cards = "".join(card(a) for a in arts[:9])
    top_cats = sorted([c for c in TAX["categories"] if COUNTS[c] > 0], key=lambda c: -COUNTS[c])[:8]
    cat_cards_home = "".join(
        f'<a class="cat-card" href="{cat_url(c)}"><img class="cat-img" src="{cat_image(c)}" alt="{esc(cat_label(c))} articles" loading="lazy">'
        f'<div class="cat-body"><span class="cat-count">{cat_count_label(COUNTS[c])}</span>'
        f'<h3>{esc(cat_label(c))}</h3><p>{esc(TAX["categories"][c].get("description",""))}</p></div>'
        '</a>' for c in top_cats)
    home = shell("BiteSparks Blog | Recipe Guides, History and Kitchen Technique",
        "In-depth recipe articles from BiteSparks: the history, technique, ingredients and mistakes behind every dish, with a link to the full recipe.",
        BASE+"/", f"""
<section class="hero"><div class="hero-in"><div>
<p class="eyebrow">✦ Cook Something Great · Recipe Stories</p>
<h1>Every recipe has a story. <em>We tell it properly.</em></h1>
<p class="lede">The history, science and kitchen technique behind the dishes you love, so every BiteSparks recipe makes sense before you even switch the stove on.</p>
<form class="hero-search" action="articles/index.html" method="get" role="search"><input type="search" name="q" placeholder="Search chicken, pasta, dessert…" aria-label="Search articles"><button type="submit">Search</button></form>
<a class="btn" href="articles/index.html">Explore Articles</a><a class="btn ghost" href="https://bitesparks.com/recipes.html">Browse Recipes</a>
<div class="hero-stats"><span><strong>{TOTAL}</strong> articles</span><span>New guides added regularly</span></div>
<div class="hero-chips"><a href="articles/index.html?q=chicken">Chicken</a><a href="articles/index.html?q=pasta">Pasta</a><a href="articles/index.html?q=cake">Cakes</a><a href="articles/index.html?q=christmas">Christmas</a></div>
</div><figure><img src="assets/images/hero.webp" alt="A bright kitchen table with spaghetti carbonara, roast chicken, tomatoes, basil and crusty bread"><span class="hero-badge"><strong>Reader favourite</strong>Fresh &amp; flavourful, explained</span><figcaption>Every BiteSparks recipe, explained properly.</figcaption></figure>
</div></section>
<main class="wrap">
<div class="ad-slot" data-ad="728x90"></div>
<div class="sec-head"><div><p class="eyebrow">Latest Articles</p><h2>From the BiteSparks kitchen</h2><p>One in-depth article for every recipe, history, science and technique.</p></div>
<a class="read" href="articles/index.html">All articles →</a></div>
<div class="grid">{cards}</div>
<div class="ad-slot" data-ad="native"></div>
<div style="height:56px"></div>
<div class="sec-head"><div><p class="eyebrow">Browse by Category</p><h2>Find your next article</h2><p>{TOTAL} articles, the same category system as BiteSparks.com.</p></div>
<a class="read" href="categories.html">All categories →</a></div>
<div class="cat-grid">{cat_cards_home}</div>
<div style="height:56px"></div>
<div class="sec-head"><div><p class="eyebrow">How It Works</p><h2>Read it. Understand it. Cook it.</h2></div></div>
<div class="steps">
<div class="step"><div class="n">1</div><h3>The story</h3><p>Where the dish came from, documented history separated from legend.</p></div>
<div class="step"><div class="n">2</div><h3>The technique</h3><p>What each ingredient does, and the method details that make it work.</p></div>
<div class="step"><div class="n">3</div><h3>Cook it now</h3><p>Every article links straight to the full step-by-step recipe on BiteSparks.com.</p></div>
</div>
<div style="height:56px"></div>
<div class="band"><div><h2>Hungry already?</h2><p>Browse hundreds of easy, family-friendly recipes with full-colour photos on BiteSparks.com.</p></div>
<a class="btn" href="https://bitesparks.com/recipes.html">Browse Recipes</a></div>
</main>""")
    (ROOT/"index.html").write_text(home)
    (ROOT/"articles").mkdir(exist_ok=True)
    articles_js = '''<script>(function(){var PER=9,page=1,input=document.getElementById('article-search'),cards=[].slice.call(document.querySelectorAll('.card')),note=document.getElementById('q-note'),pager=document.getElementById('pagination');
function filtered(){var q=input.value.trim().toLowerCase();return cards.filter(function(c){return !q||c.getAttribute('data-search').indexOf(q)>-1})}
function render(){var list=filtered(),pages=Math.max(1,Math.ceil(list.length/PER));if(page>pages)page=pages;
cards.forEach(function(c){c.style.display='none'});list.slice((page-1)*PER,page*PER).forEach(function(c){c.style.display=''});
note.textContent=input.value.trim()?list.length+' article(s) for: '+input.value.trim():'';
pager.innerHTML='';if(pages<2)return;
function btn(label,p,cur,dis){var b=document.createElement('button');b.type='button';b.textContent=label;if(cur)b.className='current';b.disabled=!!dis;b.onclick=function(){page=p;render();window.scrollTo({top:0,behavior:'smooth'})};pager.appendChild(b)}
btn('← Previous',page-1,false,page===1);for(var i=1;i<=pages;i++)btn(i,i,i===page,false);btn('Next →',page+1,false,page===pages);}
var q=new URLSearchParams(location.search).get('q');if(q)input.value=q;
input.addEventListener('input',function(){page=1;render()});
document.getElementById('search-form').addEventListener('submit',function(e){e.preventDefault();page=1;render()});
render();})();</script>'''
    (ROOT/"articles/index.html").write_text(shell("All Articles | BiteSparks Blog",
        "All BiteSparks Blog recipe articles: history, technique and kitchen science for every dish.",
        BASE+"/articles/", f'<main class="wrap"><p class="eyebrow">BiteSparks Blog</p><h1 class="serif" style="font-size:48px;margin:0 0 10px">All articles <span class="count-pill">{TOTAL} articles</span></h1><p style="color:var(--muted);margin-bottom:24px">Deep-dive guides for the recipes you cook. Browse by <a href="../categories.html">category</a> or search below.</p><form class="search-bar" id="search-form" role="search"><input type="search" id="article-search" placeholder="Search chicken, pasta, dessert…" aria-label="Search articles"><button type="submit">Search</button></form><p id="q-note" style="color:var(--muted)"></p><div class="ad-slot" data-ad="728x90"></div><div class="grid">{"".join(card(a,"../") for a in arts)}</div><div class="ad-slot" data-ad="native"></div><nav class="pagination" id="pagination" aria-label="Articles pages"></nav>{articles_js}</main>', root="../"))
    # Categories index + category pages (same taxonomy/overlay system as BiteSparks.com)
    def cat_card(c, root=""):
        d = TAX["categories"][c]; n = COUNTS[c]
        inner = (f'<img class="cat-img" src="{cat_image(c, root)}" alt="{esc(cat_label(c))} articles" loading="lazy">'
                 f'<div class="cat-body"><span class="cat-count">{cat_count_label(n)}</span><h3>{esc(cat_label(c))}</h3>'
                 f'<p>{esc(d.get("description",""))}</p></div>')
        if n == 0:
            return f'<div class="cat-card empty" data-cat-search="{esc((c+" "+cat_label(c)).lower())}">{inner[:-6]}<p style="margin-top:10px">Coming soon</p></div></div>'
        return f'<a class="cat-card" data-cat-search="{esc((c+" "+cat_label(c)).lower())}" href="{cat_url(c, root)}">{inner}</a>'
    groups_html = ""
    for gi, g in enumerate(TAX["groups"]):
        groups_html += (f'<section class="cat-group"><p class="eyebrow">{esc(g["label"])}</p><h2>{esc(g["label"])}</h2>'
                        f'<p>{esc(g.get("description",""))}</p><div class="cat-grid">'
                        + "".join(cat_card(c) for c in g["categories"]) + "</div></section>")
        if gi == 1:
            groups_html += '<div class="ad-slot" data-ad="native"></div>' 
    cat_search_js = """<script>(function(){var i=document.getElementById('cat-search');if(!i)return;i.addEventListener('input',function(){var q=i.value.trim().toLowerCase();document.querySelectorAll('[data-cat-search]').forEach(function(c){c.style.display=!q||c.getAttribute('data-cat-search').indexOf(q)>-1?'':'none'});document.querySelectorAll('.cat-group').forEach(function(g){var any=[].some.call(g.querySelectorAll('[data-cat-search]'),function(c){return c.style.display!=='none'});g.style.display=any?'':'none'})});})();</script>"""
    cat_ld = {"@context":"https://schema.org","@type":"CollectionPage","name":"Article Categories | BiteSparks Blog","url":BASE+"/categories.html",
              "mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"name":cat_label(c),"url":f"{BASE}/categories/{slug(c)}/"} for i,c in enumerate(TAX["categories"]) if COUNTS[c] > 0]}}
    (ROOT/"categories.html").write_text(shell("Article Categories | BiteSparks Blog",
        f"Browse {TOTAL} BiteSparks Blog articles by category: meal, main ingredient, dish type, cuisine, lifestyle, convenience and occasion.",
        BASE+"/categories.html",
        f'<main class="wrap"><p class="eyebrow">Explore the collection</p><h1 class="serif" style="font-size:48px;margin:0 0 10px">Article Categories <span class="count-pill">{TOTAL} articles</span></h1>'
        f'<p style="color:var(--muted);margin-bottom:24px">The same categories as BiteSparks.com. Every article has one primary category and can also appear in overlay categories, so an article can appear in more than one category.</p>'
        f'<form class="search-bar" role="search" onsubmit="return false"><input type="search" id="cat-search" placeholder="Search categories…" aria-label="Search categories"></form>'
        '<div class="ad-slot" data-ad="728x90"></div>'
        + groups_html + cat_search_js + "</main>",
        extra=f'<script type="application/ld+json">{json.dumps(cat_ld)}</script>'))
    for c in TAX["categories"]:
        n = COUNTS[c]
        if n == 0:
            continue
        members = [a for a in arts if c in article_cats(a)]
        d = TAX["categories"][c]
        page_ld = {"@context":"https://schema.org","@type":"CollectionPage","name":f"{cat_label(c)} Articles | BiteSparks Blog",
                   "url":f"{BASE}/categories/{slug(c)}/","description":d.get("description",""),
                   "mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"name":a["title"],"url":f"{BASE}/articles/{a['id']}/"} for i,a in enumerate(members)]}}
        cdir = ROOT/"categories"/slug(c); cdir.mkdir(parents=True, exist_ok=True)
        (cdir/"index.html").write_text(shell(f"{cat_label(c)} Articles | BiteSparks Blog",
            f"BiteSparks Blog articles in {cat_label(c)}: {d.get('description','')}",
            f"{BASE}/categories/{slug(c)}/",
            f'<main class="wrap"><p class="crumb"><a href="../../index.html">Home</a> · <a href="../../categories.html">Categories</a> · {esc(cat_label(c))}</p>'
            f'<p class="eyebrow">{esc(d.get("icon",""))} Category</p><h1 class="serif" style="font-size:48px;margin:0 0 10px">{esc(cat_label(c))} <span class="count-pill">{cat_count_label(n)}</span></h1>'
            f'<img src="../../{cat_image(c)}" alt="{esc(cat_label(c))} articles" style="width:100%;height:320px;object-fit:cover;border-radius:22px;box-shadow:var(--shadow);display:block;margin:0 0 24px">'
            f'<p style="color:var(--muted);margin-bottom:30px">{esc(d.get("description",""))}</p>'
            '<div class="ad-slot" data-ad="728x90"></div>'
            + (f'<div class="grid">{"".join(card(a, "../../") for a in members[:6])}</div>'
               '<div class="ad-slot" data-ad="native"></div>'
               f'<div class="grid">{"".join(card(a, "../../") for a in members[6:])}</div></main>' if n > 6 else
               f'<div class="grid">{"".join(card(a, "../../") for a in members)}</div>'
               '<div class="ad-slot" data-ad="native"></div></main>'),
            root="../../", extra=f'<script type="application/ld+json">{json.dumps(page_ld)}</script>'))
    # Saved page
    saved_js = '''<script>(function(){function show(){var s=[];try{s=JSON.parse(localStorage.getItem('bitesparks-blog-saved'))||[]}catch(e){}
var n=0;document.querySelectorAll('.card').forEach(function(c){var b=c.querySelector('[data-save]');var on=b&&s.indexOf(b.getAttribute('data-save'))>-1;c.style.display=on?'':'none';if(on)n++});
document.getElementById('saved-empty').style.display=n?'none':'';}
document.addEventListener('saved-changed',show);show();})();</script>'''
    (ROOT/"saved.html").write_text(shell("Saved Articles | BiteSparks Blog","Articles you saved on BiteSparks Blog, stored only in your browser.",BASE+"/saved.html",
        f'<main class="wrap"><p class="eyebrow">BiteSparks Blog</p><h1 class="serif" style="font-size:48px;margin:0 0 10px">Saved articles <span class="saved-count"></span></h1><p style="color:var(--muted)">Saved only in this browser, like Saved recipes on BiteSparks.com.</p><p id="saved-empty" style="display:none">No saved articles yet. Tap ♡ Save on any article.</p><div class="ad-slot" data-ad="728x90"></div><div class="grid saved-grid">{"".join(card(a) for a in arts)}</div><div class="ad-slot" data-ad="native"></div>{saved_js}</main>', extra='<style>/* Saved page only: keep cards at normal homepage card size, never a wide banner, even with one saved article. */.grid.saved-grid{grid-template-columns:repeat(3,minmax(0,1fr));justify-items:start}.grid.saved-grid .card{width:100%;max-width:380px}@media(max-width:1063px){.grid.saved-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:715px){.grid.saved-grid{grid-template-columns:minmax(0,1fr)}}</style>'))
    urls = [BASE+"/", BASE+"/articles/", BASE+"/categories.html"] + [f"{BASE}/categories/{slug(c)}/" for c in TAX["categories"] if COUNTS[c] > 0] + [BASE+"/books.html", BASE+"/about.html", BASE+"/whos-thejan-mahakumbura.html", BASE+"/contact.html", BASE+"/privacy.html", BASE+"/terms.html", BASE+"/disclaimer.html", BASE+"/cookie-policy.html", BASE+"/editorial-standards.html"]
    for a in arts:
        url = f"{BASE}/articles/{a['id']}/"; urls.append(url)
        toc = "".join(f'<a href="#{slug(s["heading"])}">{esc(s["heading"])}</a>' for s in a["sections"])
        extra_by_section = {e["afterSection"]: e for e in a.get("extraImages", [])}
        sec_html = []
        for idx, s in enumerate(a["sections"]):
            part = f'<h2 id="{slug(s["heading"])}">{esc(s["heading"])}</h2>' + "".join(f"<p>{esc(p)}</p>" for p in s.get("paragraphs",[]))
            if idx in extra_by_section:
                e = extra_by_section[idx]
                part += f'<figure style="margin:36px 0"><img src="../../{e["src"]}" alt="{esc(e["alt"])}" width="1200" height="800" loading="lazy" style="width:100%;height:auto;border-radius:22px;box-shadow:var(--shadow);display:block"></figure>'
            sec_html.append(part)
        # No ads inside the article text: reading flow is never interrupted.
        # Article units are only the desktop side rails plus end-of-article
        # slots (native after the tags, banner after Related below 1280px).
        secs = "".join(sec_html)
        faq = "".join(f'<details class="faq-item"><summary><h3>{esc(f["question"])}</h3></summary><p>{esc(f["answer"])}</p></details>' for f in a.get("faq",[]))
        sources = ""
        if a.get("sources"):
            items = "".join((f'<li><a href="{esc(s.get("url",""))}" target="_blank" rel="noopener noreferrer">{esc(s.get("label", s.get("title","Source")))}</a></li>' if isinstance(s,dict) else f'<li>{esc(s)}</li>') for s in a["sources"])
            sources = f"<h2>Sources</h2><ul>{items}</ul>"
        from urllib.parse import quote_plus
        tags = "".join(f'<a href="../../articles/index.html?q={quote_plus(t)}">{esc(t)}</a>' for t in a.get("tags",[]))
        ld = {"@context":"https://schema.org","@type":"Article","headline":a["title"],"description":a["description"],
              "image":[f"{BASE}/{a['image']}"] + [f"{BASE}/{e['src']}" for e in a.get("extraImages", [])],"author":{"@type":"Person","name":a["author"]},
              "datePublished":a["datePublished"],"dateModified":a["dateModified"],"mainEntityOfPage":url,"articleSection":article_cats(a)}
        faq_ld = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":f["question"],"acceptedAnswer":{"@type":"Answer","text":f["answer"]}} for f in a.get("faq",[])]}
        extra = f'<script type="application/ld+json">{json.dumps([ld,faq_ld])}</script><meta property="og:image" content="{BASE}/{a["image"]}"><script type="module" src="../../assets/js/article-ratings.js?v=3"></script><script type="module" src="../../assets/js/article-comments.js?v=3"></script>'
        rating = f"""<section class="article-rating" data-article-rating="{a['id']}" aria-labelledby="article-rating-title"><p class="eyebrow">Reader Rating</p><h2 id="article-rating-title">Rate this article</h2><p class="article-rating-summary" data-rating-summary aria-live="polite">Loading reader ratings…</p><div class="rating-stars" role="radiogroup" aria-label="Choose a rating from 1 to 5 stars">{''.join(f'<button type="button" class="rating-star" data-rating-value="{v}" role="radio" aria-checked="false" aria-label="{v} out of 5 stars">★</button>' for v in range(1,6))}</div><p class="rating-status" data-rating-status aria-live="polite">Choose a rating to begin.</p><div class="rating-verification" data-rating-verify><p>A quick security check helps keep reader ratings genuine.</p><div data-turnstile-container></div></div><button class="btn rating-submit" type="button" data-rating-submit disabled>Choose a rating above</button><p class="rating-disclosure">Ratings are submitted voluntarily by readers. One current rating is saved per browser for each article, and only the average and number of reader ratings are shown.</p></section>"""
        comments = f"""<section class="article-comments" data-article-comments="{a['id']}" aria-labelledby="article-comments-title"><p class="eyebrow">Reader Comments</p><h2 id="article-comments-title">Comments</h2><p class="comments-count" data-comments-count aria-live="polite"></p><div data-comments-list><p class="comments-empty">Loading comments…</p></div><form class="comments-form" data-comments-form><label>Your name<input type="text" data-comment-name maxlength="40" autocomplete="name" required placeholder="e.g. Sarah"></label><label>Your comment<textarea data-comment-body maxlength="1000" required placeholder="Share your thoughts, a tip, or a question about this article…"></textarea><span class="comment-chars" data-comment-chars>0 / 1000</span></label><span class="comment-honeypot" aria-hidden="true"><label>Website<input type="text" data-comment-website tabindex="-1" autocomplete="off"></label></span><div class="comments-verification" data-comments-verify><p>A quick security check helps keep comments genuine.</p><div data-comments-turnstile></div></div><p class="comments-status" data-comments-status aria-live="polite">Comments are checked before they appear, so yours may take a little while to show.</p><button class="btn comments-submit" type="submit" data-comments-submit disabled>Complete the security check above</button><p class="comments-disclosure">No account or email is needed. Your name and comment are saved so they can be checked and, once approved, shown publicly with the date. Please do not include personal information. Links are not allowed in comments, and comments containing links, bad words or adult content are blocked and never saved or published. Spam and abusive comments are not published.</p></form></section>"""
        body = f"""<div class="article-layout"><aside class="ad-rail ad-rail--left" aria-label="Advertisement"><div class="ad-slot" data-ad="300x250" data-ad-minwidth="1280"></div></aside><article>
<p class="crumb"><a href="../../index.html">Home</a> · <a href="../index.html">Articles</a> · <a href="{cat_url(a['primaryCategory'], '../../')}">{esc(cat_label(a['primaryCategory']))}</a></p>
<div class="cat-chips">{''.join(f'<a class="{"primary" if c == a["primaryCategory"] else ""}" href="{cat_url(c, "../../")}">{esc(cat_label(c))}</a>' for c in article_cats(a))}</div>
<p class="eyebrow">{esc(a['eyebrow'])}</p><h1>{esc(a['title'])}</h1>
<p class="meta">By {esc(a['author'])} · {esc(a['datePublished'])} &nbsp;<button type="button" class="save-btn" data-save="{a['id']}" aria-pressed="false">♡ Save</button></p>
<img class="heroimg" src="../../{a['image']}" alt="{esc(a['imageAlt'])}">
{''.join(f"<p>{esc(p)}</p>" for p in a['intro'])}
<div class="toc"><strong>In this article</strong>{toc}</div>
{secs}
<div class="cta-box"><h2>Cook it now</h2><p>Get the full step-by-step recipe, with exact ingredients and timings, on BiteSparks.com.</p>
<a class="btn" href="{esc(a['recipeUrl'])}">View the Recipe</a></div>
<h2>Frequently asked questions</h2><div class="faq-list">{faq}</div>{sources}
<div class="tags">{tags}</div>
<div class="ad-slot" data-ad="native"></div>
{rating}
{comments}
<section class="related" aria-labelledby="related-title"><p class="eyebrow">Keep Reading</p><h2 id="related-title">You might also like</h2><p style="color:var(--muted)">More recipe stories from BiteSparks Blog.</p><div class="grid">{''.join(card(x, '../../') for x in related_articles(a, arts))}</div></section>
<div class="ad-slot" data-ad="728x90" data-ad-maxwidth="1279"></div>
<p><a class="read" href="../index.html">← All articles</a></p></article><aside class="ad-rail ad-rail--right" aria-label="Advertisement"><div class="ad-slot" data-ad="300x250" data-ad-minwidth="1280"></div></aside></div>"""
        d = ROOT/"articles"/a["id"]; d.mkdir(parents=True, exist_ok=True)
        (d/"index.html").write_text(shell(a["title"]+" | BiteSparks Blog", a["description"], url, body, root="../../", extra=extra))

    books = [
        ("The Ultimate Chicken Cookbook", "assets/images/book-ultimate-chicken-cookbook.webp",
         "Cover of The Ultimate Chicken Cookbook by Thejan Mahakumbura",
         "Easy, family-friendly chicken recipes for every day of the week, from cozy roasts to quick weeknight dinners. Available in paperback and Kindle.",
         "https://www.amazon.com/dp/B0HWJT3RTR"),
        ("The Cozy Christmas Baking Book", "assets/images/book-cozy-christmas-baking.webp",
         "Cover of The Cozy Christmas Baking Book by Thejan Mahakumbura",
         "Warm, festive bakes for the holiday season, cookies, cakes and Christmas treats to share with family and friends. Available in paperback and Kindle.",
         "https://www.amazon.com/dp/B0HWLG2R5D"),
        ("The Sweetheart Baking Book", "assets/images/book-sweetheart-baking.webp",
         "Cover of The Sweetheart Baking Book by Thejan Mahakumbura",
         "50 easy Valentine cakes, cookies and desserts for two, with a full-colour photo for every recipe. Paperback $16.99, Kindle $6.99.",
         "https://www.amazon.com/dp/B0HWZYS4L2", "https://www.amazon.com/dp/B0HWZTYVJD"),
    ]
    book_cards = "".join(
        f'<div class="book"><a href="{url}" rel="noopener"><img src="{img}" alt="{esc(alt)}" loading="lazy"></a>'
        f'<h3>{esc(title)}</h3><p class="meta">by Thejan Mahakumbura · Paperback &amp; Kindle</p><p>{esc(desc)}</p>'
        + (f'<a class="btn" href="{url}" rel="noopener">Paperback on Amazon</a> '
         f'<a class="btn" href="{kindle}" rel="noopener">Kindle on Amazon</a></div>' if kindle else
         f'<a class="btn" href="{url}" rel="noopener">View on Amazon</a></div>')
        for title, img, alt, desc, url, *rest in books for kindle in [rest[0] if rest else None])
    (ROOT/"books.html").write_text(shell("Books | BiteSparks Blog",
        "Cookbooks by Thejan Mahakumbura: The Ultimate Chicken Cookbook, The Cozy Christmas Baking Book and The Sweetheart Baking Book, available on Amazon in paperback and Kindle.",
        BASE+"/books.html",
        f'<main class="wrap"><p class="eyebrow">BiteSparks Blog · Books</p><h1 class="serif" style="font-size:48px;margin:0 0 10px">Our books</h1>'
        f'<p style="color:var(--muted);margin-bottom:34px">Cookbooks by Thejan Mahakumbura, from the BiteSparks kitchen. Tap a cover to view it on Amazon.</p>'
        '<div class="ad-slot" data-ad="728x90"></div>'
        f'<div class="books-grid">{book_cards}</div>'
        '<div class="ad-slot" data-ad="native"></div>'
        f'<div style="height:48px"></div><div class="band"><div><h2>Want the recipes too?</h2><p>Browse hundreds of easy, family-friendly recipes on our main site, BiteSparks.com.</p></div>'
        f'<a class="btn" href="https://bitesparks.com/recipes.html">Browse Recipes</a></div></main>'))
    who_books = [
        ("The Ultimate Chicken Cookbook", "assets/images/book-ultimate-chicken-cookbook.webp",
         "Cover of The Ultimate Chicken Cookbook by Thejan Mahakumbura",
         "100 mouth-watering chicken recipes for every night of the week.",
         "https://www.amazon.com/dp/B0HWJT3RTR", "$24.99",
         "https://www.amazon.com/dp/B0HWFQLTB2", "$9.99"),
        ("The Cozy Christmas Baking Book", "assets/images/book-cozy-christmas-baking.webp",
         "Cover of The Cozy Christmas Baking Book by Thejan Mahakumbura",
         "50 easy holiday cookies, cakes, pies and festive desserts.",
         "https://www.amazon.com/dp/B0HWLG2R5D", "$16.99",
         "https://www.amazon.com/dp/B0HWL7GKM8", "$6.99"),
        ("The Sweetheart Baking Book", "assets/images/book-sweetheart-baking.webp",
         "Cover of The Sweetheart Baking Book by Thejan Mahakumbura",
         "50 easy Valentine cakes, cookies and desserts for two.",
         "https://www.amazon.com/dp/B0HWZYS4L2", "$16.99",
         "https://www.amazon.com/dp/B0HWZTYVJD", "$6.99"),
        ("The Fresh Start Cookbook", "assets/images/book-fresh-start-cookbook.webp",
         "Cover of The Fresh Start Cookbook by Thejan Mahakumbura",
         "60 easy healthy budget meals for busy weeknights.",
         "https://www.amazon.com/dp/B0HX2K1RL7", "$18.99",
         "https://www.amazon.com/dp/B0HWZSG4NX", "$7.99"),
    ]
    who_book_cards = "".join(
        f'<article class="who-book"><img src="{img}" alt="{esc(alt)}" loading="lazy">'
        f'<h3>{esc(title)}</h3><p>{esc(desc)}</p>'
        f'<a class="btn who-buy" href="{pb}" rel="noopener">Paperback on Amazon · {pb_price}</a>'
        f'<a class="btn ghost who-buy" href="{kindle}" rel="noopener">Kindle on Amazon · {kindle_price}</a></article>'
        for title, img, alt, desc, pb, pb_price, kindle, kindle_price in who_books)
    who_schema = ('<script type="application/ld+json">'
        + json.dumps({"@context": "https://schema.org", "@type": "ProfilePage",
            "url": BASE + "/whos-thejan-mahakumbura.html",
            "mainEntity": {"@type": "Person", "name": "Thejan Mahakumbura",
                "url": BASE + "/whos-thejan-mahakumbura.html",
                "jobTitle": "Cookbook author and creator of BiteSparks and BiteSparks Blog",
                "image": BASE + "/assets/images/thejan-mahakumbura-founder.webp",
                "sameAs": ["https://www.amazon.com/author/thejanmahakumbura", "https://bitesparks.com/", "https://bitesparksblog.com/", "https://www.facebook.com/profile.php?id=61597503547839", "https://www.instagram.com/bitesparks001", "https://www.threads.com/@bitesparks001", "https://www.pinterest.com/BiteSparks", "https://medium.com/@bitesparks"]}})
        + '</script>')
    who_body = f"""<main class="wrap who-wrap"><p class="eyebrow">About the Author</p>
<h1 class="serif">Who's Thejan Mahakumbura?</h1>
<figure class="who-hero" style="margin:8px 0 26px"><img src="assets/images/thejan-mahakumbura-founder.webp" alt="Thejan Mahakumbura, founder of BiteSparks.com and BiteSparksBlog.com" width="1640" height="928" fetchpriority="high" decoding="async" style="width:100%;height:auto;display:block;border-radius:22px;box-shadow:0 18px 44px rgba(23,32,25,.18)"></figure>
<p class="who-lede">Thejan Mahakumbura is the creator of BiteSparks and BiteSparks Blog. On this blog, every recipe article explores the story behind the dish, where it came from, when people serve it, the mistakes to avoid, and how to store it safely, with credible sources linked for readers who want to learn more.</p>
<p class="who-lede">Over four hundred practical recipes for busy weeknights, relaxed weekends and festive tables live on BiteSparks.com, and the articles here tell the story behind many of them. Each cookbook is written for real home kitchens, with clear methods and a full-colour photo for every recipe.</p>
<div class="who-cards">
<div class="who-card"><h2>BiteSparks</h2><p>Over four hundred practical recipes for busy weeknights, relaxed weekends and festive tables.</p><a class="btn who-btn" href="https://bitesparks.com/">Explore BiteSparks.com →</a></div>
<div class="who-card"><h2>BiteSparks Blog</h2><p>Longer recipe stories with history, occasions, mistakes to avoid, nutrition estimates, storage guidance and credible sources.</p><a class="btn who-btn" href="articles/index.html">Read BiteSparks Blog →</a></div>
<div class="who-card"><h2>Amazon Author</h2><p>See Thejan's published cookbooks and author profile on Amazon.</p><a class="btn who-btn" href="https://www.amazon.com/author/thejanmahakumbura" rel="noopener">Amazon author page →</a></div>
</div>
<div class="ad-slot" data-ad="native"></div>
<h2 class="serif" style="font-size:36px;margin:30px 0 6px">Cookbooks by Thejan Mahakumbura</h2>
<p style="color:var(--muted);margin:0">Four published cookbooks, each available in paperback and Kindle, with clear methods and a full-colour photo for every recipe.</p>
<div class="who-books">{who_book_cards}<a class="who-arrow" href="https://www.amazon.com/author/thejanmahakumbura" rel="noopener" aria-label="View Thejan Mahakumbura on Amazon" title="View on Amazon">→</a></div>
<p class="who-note">The circle arrow links to the Amazon author page. Prices shown are the current list prices and may change on Amazon.</p>
<h2 class="serif" style="font-size:32px;margin:34px 0 10px">Follow BiteSparks</h2>
<p class="who-lede">Follow BiteSparks and Thejan Mahakumbura for new recipes, recipe stories and cookbook updates.</p>
<div class="who-actions"><a class="btn" href="https://www.facebook.com/profile.php?id=61597503547839" rel="noopener me">Facebook →</a><a class="btn" href="https://www.instagram.com/bitesparks001" rel="noopener me">Instagram →</a><a class="btn" href="https://www.threads.com/@bitesparks001" rel="noopener me">Threads →</a><a class="btn" href="https://www.pinterest.com/BiteSparks" rel="noopener me">Pinterest →</a><a class="btn" href="https://medium.com/@bitesparks" rel="noopener me">Medium →</a></div>
<p class="who-lede">Email: <a href="mailto:hello@bitesparksblog.com">hello@bitesparksblog.com</a></p>
<h2 class="serif" style="font-size:32px;margin:34px 0 10px">How BiteSparks Blog works</h2>
<p class="who-lede">Before publication, articles are checked for a clear history, sensible occasions, common mistakes with practical tips, nutrition labelled as an estimate, and storage and food-safety guidance where relevant, backed by linked credible sources. Corrections are welcome: if you spot an error or a broken link, please get in touch through the Contact page.</p>
<div class="who-actions"><a class="btn" href="about.html">Read more about BiteSparks Blog →</a><a class="btn ghost" href="books.html">See all books →</a></div>
</main>"""
    (ROOT/"whos-thejan-mahakumbura.html").write_text(shell(
        "Who's Thejan Mahakumbura? | BiteSparks Blog",
        "Meet Thejan Mahakumbura, creator of BiteSparks and BiteSparks Blog and author of four cookbooks for home cooks, available on Amazon in paperback and Kindle.",
        BASE+"/whos-thejan-mahakumbura.html", who_body, extra=(
        '<meta property="og:image" content="' + BASE + '/assets/images/thejan-mahakumbura-founder.webp">'
        '<meta property="og:image:alt" content="Thejan Mahakumbura, founder of BiteSparks.com and BiteSparksBlog.com">'
        '<meta name="twitter:image" content="' + BASE + '/assets/images/thejan-mahakumbura-founder.webp">' + who_schema)))

    pages = [
        ("about","About","BiteSparks Blog publishes an in-depth article for every BiteSparks recipe: history, occasions, ingredients, technique, common mistakes and tips, nutrition per serving, storage and FAQs, backed by linked credible sources.",['Written by <a href="https://www.amazon.com/author/thejanmahakumbura" rel="noopener">Thejan Mahakumbura</a>, an Amazon KDP Author publishing cookbooks and practical guides for home cooks.',"The full step-by-step recipes live on our main site, BiteSparks.com. This blog explains the story and science behind them.",'<h2>Meet the author</h2>','BiteSparks Blog is written by <strong>Thejan Mahakumbura</strong>, an Amazon KDP author of cookbooks for home cooks, including <em>The Ultimate Chicken Cookbook</em>, <em>The Cozy Christmas Baking Book</em> and <em>The Sweetheart Baking Book</em>. You can see his books on our <a href="https://bitesparksblog.com/books.html">Books page</a> and on his <a href="https://www.amazon.com/author/thejanmahakumbura" rel="noopener">Amazon author page</a>.','<h2>What you will find here</h2>','Every article goes deeper than a recipe card: where a dish came from, when it is traditionally made, the mistakes that ruin it and how to avoid them, nutrition per serving, and how to store leftovers safely. Each guide links to the full step-by-step recipe on <a href="https://bitesparks.com">BiteSparks.com</a> and to credible sources you can check yourself.','<h2>How we work</h2>','Articles are written with AI assistance, reviewed and edited by the author, and held to our <a href="https://bitesparksblog.com/editorial-standards.html">Editorial Standards</a>: independently written, never copied, with no fake ratings or reviews. Reader ratings and comments are real and moderated. Questions or corrections are welcome via our <a href="https://bitesparksblog.com/contact.html">Contact page</a>.','<h2>Follow BiteSparks</h2>','Follow BiteSparks for new recipes, recipe stories and cookbook updates: <a href="https://www.facebook.com/profile.php?id=61597503547839" rel="noopener me">Facebook</a> · <a href="https://www.instagram.com/bitesparks001" rel="noopener me">Instagram</a> · <a href="https://www.threads.com/@bitesparks001" rel="noopener me">Threads</a> · <a href="https://www.pinterest.com/BiteSparks" rel="noopener me">Pinterest</a>.']),
        ("contact","Contact","Questions, corrections or a recipe you want explained? We would love to hear from you.",['Email: <a href="mailto:hello@bitesparksblog.com">hello@bitesparksblog.com</a>',"For the recipes themselves, visit BiteSparks.com.",'<h2>Follow BiteSparks</h2>','Follow BiteSparks for new recipes, recipe stories and cookbook updates: <a href="https://www.facebook.com/profile.php?id=61597503547839" rel="noopener me">Facebook</a> · <a href="https://www.instagram.com/bitesparks001" rel="noopener me">Instagram</a> · <a href="https://www.threads.com/@bitesparks001" rel="noopener me">Threads</a> · <a href="https://www.pinterest.com/BiteSparks" rel="noopener me">Pinterest</a>.']),
        ("privacy","Privacy Policy","This site has no reader accounts. Advertising cookies are used only with your consent.",["Saved articles and your dark or light theme choice are stored only in your own browser (localStorage) and are never sent to us.","Reader comments use the same separate BiteSparks Blog service as reader ratings. If you submit a comment, the name you enter, your comment, the article it belongs to, the date and an anonymous browser session (created after a Cloudflare Turnstile security check, to limit spam) are stored by that service. No email is asked for. Every comment is checked before it appears: only approved comments are shown publicly, with your entered name and the date; comments that are not approved are never shown. Links are not allowed in comments, and comments containing links, bad words or adult content are blocked and not saved. Please do not put personal information in a comment. To ask for a comment to be removed, email us from the Contact page.","Reader ratings use a separate rating service for BiteSparks Blog. If you submit a rating, an anonymous browser session is created after a Cloudflare Turnstile security check so duplicate votes can be prevented; the rating, the article it belongs to and that anonymous session are stored by the rating service. No name or email is asked for, and only the average rating and number of ratings are shown publicly. Article ratings are kept separate from BiteSparks.com recipe ratings.","Advertising: with your consent we show ads from Adsterra. Adsterra and its partners may set cookies and collect device, IP address and browsing data to serve and measure ads. Ads load only after you accept Advertising in the cookie consent banner (Accept all, or Manage preferences with Advertising on); rejecting loads no advertising scripts. You can change your choice anytime via Cookie Settings in the footer.",'<h2>Google advertising (AdSense)</h2>','We use Google AdSense to show ads on this site. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this website and other websites. Google\'s use of advertising cookies enables it and its partners to serve ads to you based on your visit to this site and other sites on the Internet. You may opt out of personalized advertising by visiting <a href="https://www.google.com/settings/ads" rel="noopener">Google Ads Settings</a>. You can also opt out of some third-party vendors\' use of cookies for personalized advertising at <a href="https://www.aboutads.info/choices/" rel="noopener">aboutads.info/choices</a>. As with our other advertising, Google ads load only after you accept Advertising in the cookie consent banner; rejecting loads no advertising scripts. You can change your choice anytime via Cookie Settings in the footer.',"Hosting providers may keep standard server logs.","External links (BiteSparks.com, Amazon, sources) have their own privacy policies."]),
        ("terms","Terms & Conditions","Content is for home-cooking education.",["Always follow food-safety guidance and use your own judgement with allergens and cooking temperatures.","Articles may link to BiteSparks.com recipes and Amazon book pages. Prices and availability there can change.","Please do not copy articles wholesale; short quotes with a link back are welcome.","Comments are checked before they appear. Spam, abusive comments and promotional links are not published, and comments may be removed at any time. Comments containing links, bad words or adult content are blocked automatically and are not saved.","Third-party advertisements (Adsterra) may appear on the site only with your consent; we do not endorse advertised products."]),
        ("disclaimer","Disclaimer","Cooking involves heat, sharp tools and allergens. Cook carefully.",["Nutrition and timing notes are estimates. Check ingredient labels for allergens.","Historical notes separate documented fact from legend where sources allow, but food history is not always certain."]),
        ("cookie-policy","Cookie Policy","Advertising cookies (Adsterra) are set only after you accept. This site uses no analytics cookies.",["Strictly necessary storage: your theme choice, saved articles, your ads consent choice, and rating/comment sessions.","Your browser stores your theme choice and saved articles locally on your device. If you submit a reader rating or a comment, an anonymous session is also stored in your browser so you can update your rating later, duplicate votes can be prevented and comment spam can be limited; the security check for ratings and comments is provided by Cloudflare Turnstile. Clearing site data removes this local storage.","Advertising cookies (Adsterra) are set only after you accept Advertising in the cookie consent banner (Accept all, or Manage preferences with Advertising on). If you reject, no advertising scripts load and no advertising cookies are set. You can change your choice anytime via Cookie Settings in the footer."]),
        ("editorial-standards","Editorial Standards","How BiteSparks Blog articles are made.",["Independently written, never copied from other recipe sites or books. Book images are never used as article images; images are uniquely generated or attribution-free for commercial use.","Every article must cover history and origin, occasions and traditions, common mistakes with tips, nutrition per serving (labelled approximate), and proper storage after cooking, backed by linked credible sources permitted for publication and commercial use. An article missing any of these is not complete and is not published as complete.","Sources are linked in each article. Food-safety temperatures follow USDA guidance. Nutrition values are estimates based on typical servings and vary with ingredients and portion size.","Reader comments are moderated: every comment is checked before publication, and spam, abusive comments and promotional links are not published. No fake comments are ever added.","No fake ratings or reviews. Reader ratings are voluntary votes from readers, shown only as the real average and count; an article with no reader ratings shows none, and ratings are not editorial endorsements or paid placements. Mistakes are corrected openly.",'<h2>AI assistance disclosure</h2>','Articles on BiteSparks Blog are written with the assistance of AI writing tools and are reviewed, edited and checked by the author before publication. Sources are linked in every article so readers can verify the facts, and nutrition values are labelled as estimates. Article images are AI-generated unless stated otherwise. AI assistance never replaces the standards on this page: no copied text, no fake ratings or reviews, and mistakes are corrected openly.']),
    ]
    for name, title, text, paras in pages:
        body_paras = "".join(x if x.startswith("<h2>") else f"<p style=\"font-size:18px\">{x if ('<a ' in x or '<strong>' in x) else esc(x)}</p>" for x in paras)
        (ROOT/f"{name}.html").write_text(shell(f"{title} | BiteSparks Blog", text, f"{BASE}/{name}.html",
            f'<main class="wrap" style="max-width:820px"><p class="eyebrow">BiteSparks Blog</p><h1 class="serif" style="font-size:46px">{title}</h1><p style="font-size:18px">{esc(text)}</p>{body_paras}</main>'))
    (ROOT/"404.html").write_text(shell("Page not found | BiteSparks Blog","Page not found.",BASE+"/404.html",
        '<main class="wrap" style="text-align:center"><h1 class="serif" style="font-size:52px">Page not found</h1><p>That page has left the kitchen.</p><a class="btn" href="index.html">Go Home</a></main>'))
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT/"README.md").write_text("# BiteSparks Blog\n\nArticle guides for BiteSparks recipes. Live at https://bitesparksblog.com/\n\nAdd an article: append to `data/articles.json` with `primaryCategory` + `overlayCategories` from `data/category-taxonomy.json` (same 24 categories and overlay system as BiteSparks.com; match the BiteSparks.com recipe category/tags/country/course), add a unique generated image (never a book image), run `python3 tools/build.py`. Category pages, counts and sitemap update automatically; the build fails if a category is missing or not in the taxonomy. Every article must meet OBJECTIVE.md: history, occasions, common mistakes and tips, nutrition per serving, storage, credible linked sources, Google SEO.\n\nFeatures: generated hero (`assets/images/hero.webp`), own BiteSparks Blog footer, dark/light toggle (localStorage `bitesparks-blog-theme`, respects prefers-color-scheme), `books.html` with real book covers, reader ratings on every article (separate Supabase project `bitesparks-blog-ratings` + its own Cloudflare Turnstile widget, so blog ratings never mix with BiteSparks.com recipe ratings or its free limit; real votes only, no placeholder or aggregateRating), moderated reader comments on every article (same separate Supabase project and Turnstile widget; name + comment, no account or email, every comment saved as pending and only approved comments shown; approve in Supabase Table Editor > article_comments by setting status to approved; no fake comments).\n")
    print("built preview:", len(arts), "articles,", len(urls), "urls")

if __name__ == "__main__": main()
