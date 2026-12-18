#!/usr/bin/env python3
"""BiteSparks Blog, Option C (white + orange minimal) with BiteSparks.com branding.
LOCAL PREVIEW build. Relative paths so it previews from file:// and GitHub Pages subpath.
Canonical/OG URLs stay absolute. Do not push without Thejan's final approval."""
import json, html, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://thejan200.github.io/bitesparks-blog"
SITE = "BiteSparks Blog"
def esc(s): return html.escape(str(s), quote=True)
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')

CSS = """
:root{--green:#0e241b;--orange:#e85d25;--orange2:#ff7440;--ink:#172019;--muted:#5b665f;--cream:#fffaf2;--line:#f0e2d4;--bg:#ffffff;--surface:#ffffff;--header-bg:rgba(255,255,255,.96);--footer-bg:#14201a;--footer-ink:#c9d8ce;--shadow:0 18px 45px rgba(23,32,25,.12);color-scheme:light}
html[data-theme="dark"]{--ink:#f3ede6;--muted:#b9beb4;--cream:#1d1a17;--line:#3a332c;--bg:#121110;--surface:#1b1917;--header-bg:rgba(18,17,16,.96);--footer-bg:#0b0a09;--footer-ink:#b9beb4;--shadow:0 18px 45px rgba(0,0,0,.5);color-scheme:dark}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);transition:background .25s,color .25s;color:var(--ink);font-family:Inter,system-ui,-apple-system,'Segoe UI',Arial,sans-serif;line-height:1.7}
h1,h2,h3,.serif{font-family:Georgia,'Playfair Display','Times New Roman',serif;line-height:1.15;color:var(--ink)}
a{color:var(--orange)}img{max-width:100%}
header{position:sticky;top:0;z-index:20;background:var(--header-bg);backdrop-filter:blur(8px);border-bottom:3px solid var(--orange);box-shadow:0 4px 20px rgba(0,0,0,.06)}
.bar{max-width:1180px;margin:auto;padding:12px 24px;display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:11px;text-decoration:none;color:var(--ink);font-weight:800;font-size:25px;letter-spacing:-.02em}
.logo img{width:44px;height:44px;border-radius:12px;display:block}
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
.btn:hover{background:#d14e1a}.btn.ghost{background:var(--surface);color:var(--ink)!important;border:2px solid var(--orange);box-shadow:none;margin-left:10px}
.hero figure{margin:0}.hero figure img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:24px;box-shadow:var(--shadow);display:block}
.hero figcaption{font-size:13px;color:var(--muted);margin-top:10px;text-align:center}
.hero h1 em{color:var(--orange);font-style:italic}
.hero-search{display:flex;gap:8px;max-width:520px;margin:0 0 22px;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:6px;box-shadow:0 10px 28px rgba(23,32,25,.08)}
.hero-search input{flex:1;border:0;background:transparent;color:var(--ink);font:inherit;font-size:16px;padding:10px 14px;outline:none;min-width:0}
.hero-search button{border:0;background:var(--orange);color:#fff;font-weight:800;padding:12px 20px;border-radius:12px;cursor:pointer;font:inherit}
.hero-search button:hover{background:#d14e1a}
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
.card p{color:var(--muted);margin:0 0 14px}.meta{font-size:13.5px;color:#8a948d;font-weight:600}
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
@media(max-width:860px){.hero-in{grid-template-columns:1fr;padding-top:44px}.foot{grid-template-columns:1fr}.btn.ghost{margin:10px 0 0}.band{padding:32px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""

def shell(title, desc, canonical, body, root="", extra=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}assets/images/favicon.svg"><link rel="stylesheet" href="{root}assets/css/style.css">{extra}
<script>(function(){{try{{var t=localStorage.getItem('bitesparks-blog-theme');if(t!=='dark'&&t!=='light'){{t=window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}}document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script></head><body>
<header><div class="bar">
<a class="logo" href="{root}index.html"><img src="{root}assets/images/logo.svg" alt="BiteSparks logo" width="44" height="44"><span>Bite<span class="sparks">Sparks</span></span><span class="blog">Blog</span></a>
<nav aria-label="Main"><a href="{root}index.html">Home</a><a href="{root}articles/index.html">Articles</a><a href="https://bitesparks.com/recipes.html">Recipes</a><a href="{root}books.html">Books</a><a href="{root}about.html">About</a><a class="cta" href="https://bitesparks.com">BiteSparks.com</a></nav><button type="button" class="theme-toggle" id="theme-toggle" title="Switch theme" aria-label="Switch to dark mode" aria-pressed="false"><span class="theme-icon" aria-hidden="true">☾</span><span class="sr-only">Switch to dark mode</span></button>
</div></header>
{body}
<footer><div class="foot">
<div><a class="logo" href="{root}index.html"><img src="{root}assets/images/logo.svg" alt="" width="44" height="44"><span>Bite<span class="sparks">Sparks</span></span><span class="blog">Blog</span></a>
<p class="tag">The BiteSparks Blog, recipe stories, history and kitchen technique, explained properly. For the full step-by-step recipes, visit our main site.</p></div>
<div><h4>BiteSparks Blog</h4><a href="{root}index.html">Home</a><a href="{root}articles/index.html">Articles</a><a href="https://bitesparks.com/recipes.html">Recipes</a><a href="{root}books.html">Books</a><a href="{root}about.html">About</a></div>
<div><h4>Legal</h4><a href="{root}privacy.html">Privacy Policy</a><a href="{root}terms.html">Terms &amp; Conditions</a></div>
<div><h4>Main Site</h4><a href="https://bitesparks.com">BiteSparks.com, All Recipes</a></div>
</div><div class="copy"><span>© 2026 BiteSparks Blog by Thejan Mahakumbura.</span><span>Read the story here · Cook it on BiteSparks.com</span></div></footer>
<script>(function(){{var b=document.getElementById('theme-toggle');function paint(){{var d=document.documentElement.getAttribute('data-theme')==='dark';b.innerHTML='<span class="theme-icon" aria-hidden="true">'+(d?'☀':'☾')+'</span><span class="sr-only">'+(d?'Switch to light mode':'Switch to dark mode')+'</span>';b.setAttribute('aria-pressed',d?'true':'false');b.setAttribute('aria-label',d?'Switch to light mode':'Switch to dark mode');}}paint();b.addEventListener('click',function(e){{var d=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';document.documentElement.setAttribute('data-theme',d);try{{localStorage.setItem('bitesparks-blog-theme',d);}}catch(e){{}}paint();}});}})();</script>
</body></html>"""

def card(a, root=""):
    return f"""<div class="card"><a href="{root}articles/{a['id']}/index.html"><img src="{root}{a['image']}" alt="{esc(a['imageAlt'])}" loading="lazy"></a>
<div class="pad"><p class="eyebrow">{esc(a['eyebrow'])}</p><h3><a href="{root}articles/{a['id']}/index.html">{esc(a['title'])}</a></h3>
<p>{esc(a['description'])}</p><p class="meta">{esc(a['datePublished'])} · {esc(a['author'])}</p>
<a class="read" href="{root}articles/{a['id']}/index.html">Read article →</a></div></div>"""

def main():
    data = json.loads((ROOT/"data/articles.json").read_text()); arts = data["articles"]
    (ROOT/"assets/css").mkdir(parents=True, exist_ok=True)
    (ROOT/"assets/css/style.css").write_text(CSS)
    a0 = arts[0]
    cards = "".join(card(a) for a in arts)
    home = shell("BiteSparks Blog | Recipe Guides, History and Kitchen Technique",
        "In-depth recipe articles from BiteSparks: the history, technique, ingredients and mistakes behind every dish, with a link to the full recipe.",
        BASE+"/", f"""
<section class="hero"><div class="hero-in"><div>
<p class="eyebrow">✦ Cook Something Great · Recipe Stories</p>
<h1>Every recipe has a story. <em>We tell it properly.</em></h1>
<p class="lede">The history, science and kitchen technique behind the dishes you love, so every BiteSparks recipe makes sense before you even switch the stove on.</p>
<form class="hero-search" action="articles/index.html" method="get" role="search"><input type="search" name="q" placeholder="Search chicken, pasta, dessert…" aria-label="Search articles"><button type="submit">Search</button></form>
<a class="btn" href="articles/index.html">Explore Articles</a><a class="btn ghost" href="https://bitesparks.com/recipes.html">Browse Recipes</a>
<div class="hero-chips"><a href="articles/index.html?q=chicken">Chicken</a><a href="articles/index.html?q=pasta">Pasta</a><a href="articles/index.html?q=cake">Cakes</a><a href="articles/index.html?q=christmas">Christmas</a></div>
</div><figure><img src="assets/images/hero.svg" alt="A bright kitchen table with spaghetti carbonara, roast chicken, tomatoes, basil and crusty bread"><span class="hero-badge"><strong>Reader favourite</strong>Fresh &amp; flavourful, explained</span><figcaption>Every BiteSparks recipe, explained properly.</figcaption></figure>
</div></section>
<main class="wrap">
<div class="sec-head"><div><p class="eyebrow">Latest Articles</p><h2>From the BiteSparks kitchen</h2><p>One in-depth article for every recipe, history, science and technique.</p></div>
<a class="read" href="articles/index.html">All articles →</a></div>
<div class="grid">{cards}</div>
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
    (ROOT/"articles/index.html").write_text(shell("All Articles | BiteSparks Blog",
        "All BiteSparks Blog recipe articles: history, technique and kitchen science for every dish.",
        BASE+"/articles/", f'<main class="wrap"><p class="eyebrow">BiteSparks Blog</p><h1 class="serif" style="font-size:48px;margin:0 0 10px">All articles</h1><p style="color:var(--muted);margin-bottom:34px">Deep-dive guides for the recipes you cook.</p><p id="q-note" style="color:var(--muted)"></p><div class="grid">{"".join(card(a,"../") for a in arts)}</div><script>var q=new URLSearchParams(location.search).get("q");q&&(document.getElementById("q-note").textContent="Showing articles for: "+q)</script></main>', root="../"))
    urls = [BASE+"/", BASE+"/articles/", BASE+"/books.html", BASE+"/about.html", BASE+"/privacy.html", BASE+"/terms.html"]
    for a in arts:
        url = f"{BASE}/articles/{a['id']}/"; urls.append(url)
        toc = "".join(f'<a href="#{slug(s["heading"])}">{esc(s["heading"])}</a>' for s in a["sections"])
        secs = "".join(f'<h2 id="{slug(s["heading"])}">{esc(s["heading"])}</h2>' + "".join(f"<p>{esc(p)}</p>" for p in s.get("paragraphs",[])) for s in a["sections"])
        faq = "".join(f"<h3>{esc(f['question'])}</h3><p>{esc(f['answer'])}</p>" for f in a.get("faq",[]))
        sources = ""
        if a.get("sources"):
            items = "".join((f'<li><a href="{esc(s.get("url",""))}" target="_blank" rel="noopener noreferrer">{esc(s.get("label", s.get("title","Source")))}</a></li>' if isinstance(s,dict) else f'<li>{esc(s)}</li>') for s in a["sources"])
            sources = f"<h2>Sources</h2><ul>{items}</ul>"
        from urllib.parse import quote_plus
        tags = "".join(f'<a href="../../articles/index.html?q={quote_plus(t)}">{esc(t)}</a>' for t in a.get("tags",[]))
        ld = {"@context":"https://schema.org","@type":"Article","headline":a["title"],"description":a["description"],
              "image":[f"{BASE}/{a['image']}"],"author":{"@type":"Person","name":a["author"]},
              "datePublished":a["datePublished"],"dateModified":a["dateModified"],"mainEntityOfPage":url}
        faq_ld = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":f["question"],"acceptedAnswer":{"@type":"Answer","text":f["answer"]}} for f in a.get("faq",[])]}
        extra = f'<script type="application/ld+json">{json.dumps([ld,faq_ld])}</script><meta property="og:image" content="{BASE}/{a["image"]}">'
        body = f"""<article>
<p class="crumb"><a href="../../index.html">Home</a> · <a href="../index.html">Articles</a> · {esc(a['category'])}</p>
<p class="eyebrow">{esc(a['eyebrow'])}</p><h1>{esc(a['title'])}</h1>
<p class="meta">By {esc(a['author'])} · {esc(a['datePublished'])}</p>
<img class="heroimg" src="../../{a['image']}" alt="{esc(a['imageAlt'])}">
{''.join(f"<p>{esc(p)}</p>" for p in a['intro'])}
<div class="toc"><strong>In this article</strong>{toc}</div>
{secs}
<div class="cta-box"><h2>Cook it now</h2><p>Get the full step-by-step recipe, with exact ingredients and timings, on BiteSparks.com.</p>
<a class="btn" href="{esc(a['recipeUrl'])}">View the Recipe</a></div>
<h2>Frequently asked questions</h2>{faq}{sources}
<div class="tags">{tags}</div>
<p><a class="read" href="../index.html">← All articles</a></p></article>"""
        d = ROOT/"articles"/a["id"]; d.mkdir(parents=True, exist_ok=True)
        (d/"index.html").write_text(shell(a["title"]+" | BiteSparks Blog", a["description"], url, body, root="../../", extra=extra))

    books = [
        ("The Ultimate Chicken Cookbook", "assets/images/book-ultimate-chicken-cookbook.svg",
         "Cover of The Ultimate Chicken Cookbook by Thejan Mahakumbura",
         "Easy, family-friendly chicken recipes for every day of the week, from cozy roasts to quick weeknight dinners. Available in paperback and Kindle.",
         "https://www.amazon.com/dp/B0HWJT3RTR"),
        ("The Cozy Christmas Baking Book", "assets/images/book-cozy-christmas-baking.svg",
         "Cover of The Cozy Christmas Baking Book by Thejan Mahakumbura",
         "Warm, festive bakes for the holiday season, cookies, cakes and Christmas treats to share with family and friends. Available in paperback and Kindle.",
         "https://www.amazon.com/dp/B0HWLG2R5D"),
    ]
    book_cards = "".join(
        f'<div class="book"><a href="{url}" rel="noopener"><img src="{img}" alt="{esc(alt)}" loading="lazy"></a>'
        f'<h3>{esc(title)}</h3><p class="meta">by Thejan Mahakumbura · Paperback &amp; Kindle</p><p>{esc(desc)}</p>'
        f'<a class="btn" href="{url}" rel="noopener">View on Amazon</a></div>'
        for title, img, alt, desc, url in books)
    (ROOT/"books.html").write_text(shell("Books | BiteSparks Blog",
        "Cookbooks by Thejan Mahakumbura: The Ultimate Chicken Cookbook and The Cozy Christmas Baking Book, available on Amazon in paperback and Kindle.",
        BASE+"/books.html",
        f'<main class="wrap"><p class="eyebrow">BiteSparks Blog · Books</p><h1 class="serif" style="font-size:48px;margin:0 0 10px">Our books</h1>'
        f'<p style="color:var(--muted);margin-bottom:34px">Cookbooks by Thejan Mahakumbura, from the BiteSparks kitchen. Tap a cover to view it on Amazon.</p>'
        f'<div class="books-grid">{book_cards}</div>'
        f'<div style="height:48px"></div><div class="band"><div><h2>Want the recipes too?</h2><p>Browse hundreds of easy, family-friendly recipes on our main site, BiteSparks.com.</p></div>'
        f'<a class="btn" href="https://bitesparks.com/recipes.html">Browse Recipes</a></div></main>'))
    for name, title, text in [
        ("about","About","BiteSparks Blog publishes an in-depth article for every BiteSparks recipe: history, ingredients, technique, common mistakes, storage and FAQs, written by Thejan Mahakumbura, author of The Ultimate Chicken Cookbook and The Cozy Christmas Baking Book."),
        ("privacy","Privacy Policy","This static site does not collect personal data directly. Hosting and any future advertising partners may use cookies; this policy will be updated before ads are enabled."),
        ("terms","Terms & Conditions","Content is for home-cooking education. Always follow food-safety guidance and use your own judgement with allergens and cooking temperatures.")]:
        (ROOT/f"{name}.html").write_text(shell(f"{title} | BiteSparks Blog", text, f"{BASE}/{name}.html",
            f'<main class="wrap" style="max-width:820px"><p class="eyebrow">BiteSparks Blog</p><h1 class="serif" style="font-size:46px">{title}</h1><p style="font-size:18px">{esc(text)}</p></main>'))
    (ROOT/"404.html").write_text(shell("Page not found | BiteSparks Blog","Page not found.",BASE+"/404.html",
        '<main class="wrap" style="text-align:center"><h1 class="serif" style="font-size:52px">Page not found</h1><p>That page has left the kitchen.</p><a class="btn" href="index.html">Go Home</a></main>'))
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (ROOT/"README.md").write_text("# BiteSparks Blog\n\nArticle guides for BiteSparks recipes. Live at https://thejan200.github.io/bitesparks-blog/\n\nAdd an article: append to `data/articles.json`, add a unique generated image (never a book image), run `python3 tools/build.py`.\n\nFeatures: generated hero (`assets/images/hero.svg`), own BiteSparks Blog footer, dark/light toggle (localStorage `bitesparks-blog-theme`, respects prefers-color-scheme), `books.html` with real book covers.\n")
    print("built preview:", len(arts), "articles,", len(urls), "urls")

if __name__ == "__main__": main()
