#!/usr/bin/env python3
"""Build BiteSparks Blog static site from data/articles.json. One article per recipe."""
import json, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://thejan200.github.io/bitesparks-blog"
SITE = "BiteSparks Blog"
def esc(s): return html.escape(str(s), quote=True)
CSS = """*{box-sizing:border-box}body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#1c2420;background:#fffaf2;line-height:1.75}
header{position:sticky;top:0;background:rgba(20,38,30,.97);color:#fff;padding:14px 5vw;display:flex;justify-content:space-between;align-items:center;z-index:10}
.logo{font-family:Arial,sans-serif;font-weight:800;font-size:24px;color:#fff;text-decoration:none}.logo span{color:#f59e0b}
nav a{color:#fff;text-decoration:none;font-family:Arial,sans-serif;margin-left:22px;font-size:15px}
.hero{padding:72px 5vw 48px;text-align:center;background:linear-gradient(160deg,#14261e,#1f4634);color:#fff}
.hero h1{font-size:clamp(36px,6vw,64px);line-height:1.1;margin:0 auto 16px;max-width:900px}
.hero p{max-width:700px;margin:auto;color:#d9e8de;font-family:Arial,sans-serif}
.wrap{max-width:1100px;margin:auto;padding:48px 5vw}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:28px}
.card{background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 10px 35px rgba(0,0,0,.10)}
.card img{width:100%;height:220px;object-fit:cover;display:block}
.card div{padding:22px}.card h2{line-height:1.3;margin:8px 0}.card a{color:#14261e;text-decoration:none}
.eyebrow{font-family:Arial,sans-serif;letter-spacing:.14em;font-size:12px;font-weight:700;color:#c2410c;text-transform:uppercase}
.meta{font-family:Arial,sans-serif;color:#64748b;font-size:14px}
article{max-width:820px;margin:auto;padding:48px 5vw}article h1{font-size:clamp(34px,5vw,54px);line-height:1.15}
article h2{margin-top:44px;line-height:1.3}article img.heroimg{width:100%;border-radius:18px}
.cta{background:#14261e;color:#fff;border-radius:18px;padding:28px;margin:40px 0;font-family:Arial,sans-serif}
.cta a{background:#f59e0b;color:#111;padding:12px 20px;border-radius:999px;text-decoration:none;font-weight:700;display:inline-block}
footer{background:#14261e;color:#cbd5e1;padding:36px 5vw;font-family:Arial,sans-serif}footer a{color:#fff;margin-right:18px}
@media(max-width:640px){nav a{margin-left:12px;font-size:13px}.hero{padding-top:48px}}
"""
def page(title, desc, canonical, body, extra=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{BASE}/assets/css/style.css">{extra}</head><body>
<header><a class="logo" href="{BASE}/">Bite<span>Sparks</span> Blog</a>
<nav><a href="{BASE}/">Home</a><a href="{BASE}/articles/">Articles</a><a href="https://bitesparks.com">Recipes</a><a href="{BASE}/about.html">About</a></nav></header>
{body}
<footer><a href="{BASE}/about.html">About</a><a href="{BASE}/privacy.html">Privacy</a><a href="{BASE}/terms.html">Terms</a>
<a href="https://bitesparks.com">BiteSparks.com</a><p>© 2026 BiteSparks Blog by Thejan Mahakumbura.</p></footer>
</body></html>"""
def main():
    data=json.loads((ROOT/"data/articles.json").read_text())
    arts=data["articles"]
    (ROOT/"assets/css").mkdir(parents=True,exist_ok=True)
    (ROOT/"assets/css/style.css").write_text(CSS)
    cards="".join(f'''<div class="card"><a href="{BASE}/articles/{a['id']}/"><img src="{BASE}/{a['image']}" alt="{esc(a['imageAlt'])}" loading="lazy"></a>
<div><div class="eyebrow">{esc(a['eyebrow'])}</div><h2><a href="{BASE}/articles/{a['id']}/">{esc(a['title'])}</a></h2>
<p>{esc(a['description'])}</p><p class="meta">{esc(a['datePublished'])} · {esc(a['author'])}</p></div></div>''' for a in arts)
    home=page("BiteSparks Blog | Recipe Guides, History and Kitchen Technique",
      "In-depth recipe articles from BiteSparks: the history, technique, ingredients and mistakes behind every dish, with a link to the full recipe.",
      BASE+"/", f'<section class="hero"><h1>Every recipe, explained properly.</h1><p>Deep-dive articles on the dishes you cook — history, science, technique and the mistakes to avoid.</p></section><main class="wrap"><h2>Latest articles</h2><div class="grid">{cards}</div></main>')
    (ROOT/"index.html").write_text(home)
    (ROOT/"articles").mkdir(exist_ok=True)
    (ROOT/"articles/index.html").write_text(page("All Articles | BiteSparks Blog","All BiteSparks Blog recipe articles.",BASE+"/articles/",f'<main class="wrap"><h1>All articles</h1><div class="grid">{cards}</div></main>'))
    urls=[BASE+"/",BASE+"/articles/",BASE+"/about.html",BASE+"/privacy.html",BASE+"/terms.html"]
    for a in arts:
        url=f"{BASE}/articles/{a['id']}/"; urls.append(url)
        secs="".join(f"<h2>{esc(s['heading'])}</h2>"+"".join(f"<p>{esc(p)}</p>" for p in s.get("paragraphs",[])) for s in a["sections"])
        faq="".join(f"<h3>{esc(f['question'])}</h3><p>{esc(f['answer'])}</p>" for f in a.get("faq",[]))
        ld={"@context":"https://schema.org","@type":"Article","headline":a["title"],"description":a["description"],
            "image":[f"{BASE}/{a['image']}"],"author":{"@type":"Person","name":a["author"]},
            "datePublished":a["datePublished"],"dateModified":a["dateModified"],"mainEntityOfPage":url}
        faq_ld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":f["question"],"acceptedAnswer":{"@type":"Answer","text":f["answer"]}} for f in a.get("faq",[])]}
        extra=f'<script type="application/ld+json">{json.dumps([ld,faq_ld])}</script><meta property="og:image" content="{BASE}/{a["image"]}">'
        body=f'''<article><div class="eyebrow">{esc(a['eyebrow'])}</div><h1>{esc(a['title'])}</h1>
<p class="meta">By {esc(a['author'])} · {esc(a['datePublished'])}</p>
<img class="heroimg" src="{BASE}/{a['image']}" alt="{esc(a['imageAlt'])}">
{''.join(f"<p>{esc(p)}</p>" for p in a['intro'])}{secs}
<div class="cta"><h2>Cook it now</h2><p>Get the full step-by-step recipe on BiteSparks.</p><a href="{esc(a['recipeUrl'])}">View the recipe</a></div>
<h2>Frequently asked questions</h2>{faq}</article>'''
        d=ROOT/"articles"/a["id"]; d.mkdir(parents=True,exist_ok=True)
        (d/"index.html").write_text(page(a["title"]+" | BiteSparks Blog",a["description"],url,body,extra))
    for name,title,text in [("about","About","BiteSparks Blog publishes in-depth articles for every BiteSparks recipe: history, ingredients, technique, mistakes, storage and FAQs, written by Thejan Mahakumbura."),
      ("privacy","Privacy Policy","This static site does not collect personal data directly. Hosting and any future advertising partners may use cookies; this policy will be updated before ads are enabled."),
      ("terms","Terms","Content is for home cooking education. Always follow food-safety guidance and use your own judgement with allergens and temperatures.")]:
        (ROOT/f"{name}.html").write_text(page(f"{title} | BiteSparks Blog",text,f"{BASE}/{name}.html",f'<main class="wrap"><h1>{title}</h1><p>{text}</p></main>'))
    (ROOT/"404.html").write_text(page("Page not found | BiteSparks Blog","Page not found.",BASE+"/404.html",'<main class="wrap"><h1>Page not found</h1><p><a href="'+BASE+'/">Go home</a></p></main>'))
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    (ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
      "".join(f"<url><loc>{u}</loc></url>\n" for u in urls)+"</urlset>\n")
    (ROOT/"README.md").write_text("# BiteSparks Blog\n\nStatic GitHub Pages article site: one in-depth article per BiteSparks recipe.\n\nAdd an article: append to `data/articles.json`, add a unique generated image (never a book image), run `python3 tools/build.py`, commit.\n")
    print("built",len(arts),"articles",len(urls),"urls")
if __name__=="__main__": main()
