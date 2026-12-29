#!/usr/bin/env python3
"""
build_site.py - generates static, crawlable SEO pages for https://yunaai.online

Run from the website root (next to index.html):
    pip install markdown
    python build_site.py

Reads:   blogs/index.json, blogs/<slug>.md, reviews.json (optional)
Writes:  assets/pages.css, blog/, blog/<slug>/, faq/, ai-models/,
         requirements/, reviews/ (only if reviews.json has entries),
         sitemap.xml, robots.txt (only if missing)
         text
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

try:
    import markdown
except ImportError:
    sys.exit("Missing dependency. Run:  pip install markdown")

SITE = "https://yunaai.online"
ROOT = Path(__file__).resolve().parent
OG_IMAGE = SITE + "/preview/og-image.png"
TODAY = date.today().isoformat()
E = html.escape

CSS = """:root{color-scheme:light;--bg:#fff;--surface:#fff;--surface-alt:#faf9fe;--ink:#211d2b;--muted:#716c7d;--line:#ebe7f2;--purple:#7254d8;--purple-hover:#6042c3;--deep:#49328f;--lavender:#f7f4ff;--shadow:0 12px 36px rgba(45,31,85,.07);--heading:Manrope,system-ui,sans-serif;--body:"DM Sans",system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:86px}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 var(--body);-webkit-font-smoothing:antialiased}
a{color:var(--purple);text-underline-offset:3px}a:hover{color:var(--purple-hover)}:focus-visible{outline:3px solid rgba(114,84,216,.35);outline-offset:3px}
nav{position:sticky;top:0;z-index:10;display:flex;align-items:center;gap:clamp(.7rem,2vw,1.3rem);flex-wrap:wrap;min-height:70px;padding:.75rem max(24px,calc((100vw - 1160px)/2));background:rgba(255,255,255,.94);border-bottom:1px solid var(--line);backdrop-filter:blur(14px)}
nav .logo{margin-right:auto;color:var(--ink);font:800 1.35rem var(--heading);letter-spacing:.17em;text-decoration:none}nav a{color:#625d6d;text-decoration:none;font-size:.9rem;font-weight:650}nav a:hover{color:var(--purple)}nav a.cta,.btn{display:inline-flex;align-items:center;justify-content:center;gap:.45rem;min-height:44px;padding:.65rem 1.05rem;border:1px solid var(--purple);border-radius:11px;background:var(--purple);color:#fff;font-weight:750;text-decoration:none;transition:background .18s,border-color .18s,transform .18s}
nav a.cta:hover,.btn:hover{background:var(--purple-hover);border-color:var(--purple-hover);color:#fff;transform:translateY(-1px)}.btn.secondary{background:#fff;border-color:#d8cfee;color:var(--deep);box-shadow:none}.btn.secondary:hover{background:var(--lavender);border-color:#b9a8ea;color:var(--deep)}
.wrap{width:min(920px,calc(100% - 48px));margin:0 auto;padding:clamp(2.5rem,6vw,4.5rem) 0 4.5rem}
h1,h2,h3{font-family:var(--heading);color:var(--ink);line-height:1.18;letter-spacing:-.035em}h1{font-size:clamp(2.1rem,5vw,3.35rem);font-weight:800;margin:0 0 1rem}h2{font-size:clamp(1.35rem,3vw,1.8rem);margin:2.25rem 0 .7rem}h3{font-size:1.12rem;margin:1.4rem 0 .45rem}
p,li{color:#625d6d;margin:.7rem 0}ul,ol{padding-left:1.45rem}a{overflow-wrap:anywhere}.lead{font-size:1.12rem;color:var(--muted);max-width:760px}
.card{display:block;margin:1rem 0;padding:1.25rem 1.35rem;border:1px solid var(--line);border-radius:16px;background:#fff;box-shadow:var(--shadow);text-decoration:none;transition:transform .18s,border-color .18s}.card:hover{border-color:#cfc2ec;transform:translateY(-2px)}.card h2,.card h3{margin:0 0 .4rem;color:var(--ink)}.card p{margin:.35rem 0;color:var(--muted)}
.meta{color:#817b8d;font-size:.85rem}.stars{color:#a8752c;letter-spacing:2px}.md{overflow-wrap:anywhere}.md pre{overflow-x:auto;padding:1rem;border:1px solid var(--line);border-radius:12px;background:#f7f5fa;color:#302a3c}.md code{font-family:ui-monospace,Consolas,monospace;font-size:.9em}.md img{max-width:100%;height:auto;border-radius:12px}.md table{width:100%;border-collapse:collapse}.md th,.md td{padding:.65rem;border-bottom:1px solid var(--line);text-align:left}.md blockquote{margin:1rem 0;padding:.3rem 1rem;border-left:3px solid var(--purple);color:var(--muted);background:var(--lavender)}
.cta-box{margin-top:3rem;padding:clamp(1.4rem,4vw,2rem);border:1px solid #e5ddf7;border-radius:20px;background:linear-gradient(135deg,#faf9fe,#f4efff);text-align:center}.cta-box h2{margin:0 0 .45rem}.cta-box p{max-width:680px;margin:.4rem auto 1rem}.cta-box .actions{display:flex;justify-content:center;gap:.7rem;flex-wrap:wrap;margin-top:1rem}.cta-box a{margin:.2rem}
footer{padding:2rem 1.2rem;border-top:1px solid var(--line);background:#fff;color:var(--muted);font-size:.86rem;text-align:center}footer a{color:#655c78;margin:0 .4rem}footer a:hover{color:var(--purple)}
@media(max-width:680px){nav{gap:.45rem .8rem;padding:1rem 18px}nav .logo{width:100%;margin:0}nav a:not(.logo):not(.cta){font-size:.82rem}.wrap{width:calc(100% - 36px)}.lead{font-size:1.02rem}.cta-box .actions{flex-direction:column}.cta-box .btn{width:100%}.md table{display:block;overflow-x:auto}}
.featured-review{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(260px,.9fr);align-items:center;gap:1.5rem;margin:1.3rem 0 2rem;padding:clamp(1.25rem,3vw,2rem);border:1px solid #d8cfee;border-radius:20px;background:linear-gradient(135deg,#faf9fe,#fff);box-shadow:var(--shadow)}.featured-review .stars{font-size:1.15rem}.featured-review blockquote{margin:1rem 0;padding:.3rem 0 .3rem 1rem;border-left:3px solid var(--purple);color:var(--ink);font-size:1.08rem;line-height:1.75}.featured-review .meta{line-height:1.65}.featured-review .meta strong{color:var(--ink)}.featured-review-image{display:block;width:100%;max-height:360px;object-fit:contain;border:1px solid var(--line);border-radius:12px;background:#f7f5fa}.featured-review-image-link{display:block}.featured-review-image-link:hover{opacity:.92}.featured-review-proof{min-width:0}.card .meta{line-height:1.6}@media(max-width:680px){.featured-review{grid-template-columns:1fr;gap:.8rem}}.featured-review-image-frame{position:relative;min-width:0;width:100%;aspect-ratio:1528/326;overflow:hidden}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}"""

NAV = [("/#features", "Features"), ("/ai-models/", "AI Models"), ("/requirements/", "Requirements"),
       ("/faq/", "FAQ"), ("/reviews/", "Reviews"), ("/blog/", "Blog")]

generated = []  # URL paths for the sitemap, e.g. "blog/"


def page(path, title, desc, body, schema=None, og_type="website", head_extra="", lastmod=None):
    """Write <path>/index.html and register it for the sitemap."""
    url = f"{SITE}/{path}/"
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    ld = "".join(
        '<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False) + "</script>"
        for s in (schema or [])
    )
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico">
<meta name="theme-color" content="#F7F4FF">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&family=DM+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="YUNA">
<meta property="og:image" content="{OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{OG_IMAGE}">
<link rel="stylesheet" href="/assets/pages.css">
{head_extra}
{ld}
</head>
<body>
<nav><a class="logo" href="/">YUNA</a>{nav}<a href="https://shop.yunaai.online/">Shop</a><a class="cta" href="/#pricing">Choose edition</a></nav>
<main class="wrap">
{body}
<div class="cta-box">
<h2>Choose your YUNA edition</h2>
<p>YUNA is a paid Windows product. Choose a lifetime license: Basic for $10 or Pro for $15. One payment, no recurring YUNA subscription.</p>
<div class="actions">
<a class="btn" href="https://shop.yunaai.online/b/xW9og" target="_blank" rel="noopener noreferrer">Get Basic · $10</a>
<a class="btn" href="https://shop.yunaai.online/b/5HbhL" target="_blank" rel="noopener noreferrer">Get Pro · $15</a>
</div>
<p class="meta"><strong>Store &amp; secure checkout powered by Payhip.</strong> Visit <a href="https://shop.yunaai.online/">shop.yunaai.online</a>. Payhip automatically delivers purchase files and license instructions. PayPal is available at checkout where supported in your location.</p>
</div>
</main>
<footer><a href="/">Home</a> &middot; <a href="https://shop.yunaai.online/">Shop</a> &middot; <a href="/blog/">Blog</a> &middot; <a href="/faq/">FAQ</a> &middot;
<a href="https://discord.gg/ARg6yujhdc" rel="noopener">Discord</a> &middot;
<a href="/#pricing" rel="noopener">Choose edition</a><br>&copy; 2026 YUNA</footer>
</body>
</html>
"""
    out = ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    generated.append((f"{path}/", lastmod or TODAY))
    print("  wrote", out.relative_to(ROOT))


def app_schema(extra=None):
    s = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "YUNA",
        "applicationCategory": "MultimediaApplication",
        "operatingSystem": "Windows 10, Windows 11",
        "description": "Paid Windows AI companion with voice, Live2D, local Ollama support, optional cloud AI and desktop tools. Basic lifetime license $10; Pro lifetime license $15.",
        "url": SITE + "/",
        "image": OG_IMAGE,
        "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": "10", "highPrice": "15"},
    }
    if extra:
        s.update(extra)
    return s


# --------------------------------------------------------------------------- FAQ
FAQS = [
    ("Does YUNA need an internet connection?",
     "Local chat with an already-downloaded Ollama model can work offline. Internet is needed for model downloads, web search, license validation, and cloud AI providers. When you use a cloud provider, your prompts are sent to that provider."),
    ("Where can I get YUNA Basic and YUNA Pro?",
     "YUNA is a paid Windows software product. Choose a lifetime Basic license for $10 or a lifetime Pro license for $15. After purchasing, install Basic from the Microsoft Store or Pro from the official GitHub release. The YUNA storefront and secure checkout are powered by Payhip. Payhip automatically delivers the purchase files and license instructions to your checkout email. PayPal is available as a payment method where supported in the customer location."),
    ("What is different about YUNA Pro?",
     "Pro is intended for experienced Windows users and may include expanded CMD and PowerShell access and broader Windows tools. Supported actions that can change system state require your explicit in-app approval. Basic provides the standard companion experience."),
    ("Is YUNA free?",
     "No. YUNA is a paid Windows software product. A paid Basic ($10) or Pro ($15) lifetime license is required for the edition you choose. Both are one-time purchases with no recurring YUNA subscription."),
    ("Can I use my own OpenAI or Claude API key?",
     "Yes. YUNA supports OpenAI, Anthropic, DeepSeek, Google Gemini, Groq, and more. Enter your API key in settings and use any model you have access to."),
    ("Does it run without a GPU?",
     "A dedicated GPU is optional. The published minimum is 8 GB RAM, but local AI performance depends on your CPU, available memory, graphics hardware, and model size. Some models may run slowly or may not fit on your system."),
    ("Can I change Yuna's personality?",
     "Yes, completely. Edit the system prompt directly from the settings panel. Name it, set the tone, define how she responds. You can also create entirely separate characters."),
    ("What's the refund policy?",
     "Refund requests are reviewed under the YUNA Terms of Service and applicable consumer-protection laws. Please contact support within 14 days of purchase where possible. This does not limit any longer or mandatory rights under applicable law."),
    ("Does it work on Mac or Linux?",
     "YUNA currently supports Windows 10 and Windows 11. Mac and Linux are not supported, and no release date has been announced."),
    ("How do I transfer my license to a new PC?",
     "Contact us through Discord or email with your license key and proof of purchase. We'll deactivate the old device and reactivate on your new machine, free of charge."),
]


def build_faq():
    items = "".join(f'<div class="card"><h2>{E(q)}</h2><p>{E(a)}</p></div>' for q, a in FAQS)
    schema = [{
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS],
    }]
    page("faq", "YUNA FAQ: Offline Use, GPU, Pricing, Refunds & Licenses",
         "Answers about YUNA's paid Basic and Pro lifetime licenses, local and cloud AI, Windows tools, refunds and support.",
         f'<h1>YUNA frequently asked questions</h1><p class="lead">Quick answers about running YUNA, licenses and support.</p>{items}',
         schema)


# --------------------------------------------------------------------------- AI models
def build_models():
    body = """<h1>Use any AI model with YUNA: local or via API</h1>
<p class="lead">YUNA is a voice AI companion with a Live2D face. The "brain" is up to you: run a model fully on your PC with Ollama, or connect your own API key.</p>
<h2>Run locally with Ollama</h2>
<p>Connect a compatible model through Ollama running on your PC. The models available to YUNA depend on your Ollama installation and the app's supported connection format. When you use a local Ollama model, prompts are processed on your device rather than sent to a cloud AI provider. An internet connection is still needed for model downloads and online features.</p>
<h2>Connect a cloud provider with your own API key</h2>
<ul>
<li><strong>OpenAI</strong>: use any GPT model your key can access.</li>
<li><strong>Anthropic (Claude)</strong>: use any Claude model your key can access.</li>
<li><strong>Google Gemini</strong>: use any Gemini model your key can access.</li>
<li><strong>DeepSeek</strong>: reasoning and chat models.</li>
<li><strong>Groq</strong>: fast hosted open models such as Llama and Mixtral.</li>
</ul>
<p>Enter the key in settings, pick the model you like and switch whenever you want.</p>
<h2>Local or cloud: which should you pick?</h2>
<table><tr><th></th><th>Local (Ollama)</th><th>Cloud (API key)</th></tr>
<tr><td>Privacy</td><td>Local prompts are processed on your PC</td><td>Requests are sent to the provider</td></tr>
<tr><td>Internet</td><td>Needed for downloads and online features; local chat can work offline after model download</td><td>Required for requests</td></tr>
<tr><td>Cost</td><td>No per-request provider fee; uses your PC and electricity</td><td>Provider usage fees may apply</td></tr>
<tr><td>Speed</td><td>Depends on your hardware and model</td><td>Depends on the provider and connection</td></tr></table>
<p>See the <a href="/requirements/">system requirements</a> or the <a href="/faq/">FAQ</a>.</p>"""
    page("ai-models", "AI Models for YUNA: Ollama, OpenAI, Claude, Gemini, DeepSeek, Groq",
         "Run compatible local Ollama models with YUNA or connect your own cloud AI provider. Local chat can work offline after model download; online features and cloud providers require an internet connection.",
         body)


# --------------------------------------------------------------------------- Requirements
def build_requirements():
    body = """<h1>YUNA system requirements: GPU optional</h1>
<p class="lead">YUNA is a paid Windows application with two lifetime license editions. A dedicated graphics card is not required to launch the app, but local AI model performance depends on your hardware and model choice.</p>
<p>Choose <strong>Basic ($10)</strong> or <strong>Pro ($15)</strong> as a one-time lifetime license on the <a href="/#pricing">YUNA website</a>. After purchase, install Basic from the <a href="https://apps.microsoft.com/detail/9n2lp2xs28xc?hl=en-US&amp;gl=DZ">Microsoft Store</a> or Pro from the <a href="https://github.com/Dril-V000/yuna-AI/releases/tag/1.3v">official GitHub release</a>. Pro includes expanded Windows and shell tools for experienced users.</p>
<h2>Minimum</h2>
<ul><li><strong>CPU:</strong> Intel Core i5 6th gen or AMD Ryzen 5 1600 / FX-8350</li>
<li><strong>RAM:</strong> 8 GB (16 GB recommended)</li>
<li><strong>Storage:</strong> 2-8 GB free, depending on the model</li>
<li><strong>GPU:</strong> not required</li>
<li><strong>OS:</strong> Windows 10 or Windows 11</li></ul>
<h2>Recommended</h2>
<p>Core i7 / Ryzen 7, 16 GB RAM and a dedicated CUDA GPU. Larger models such as Llama 3.1 8B and Gemma 2 9B run noticeably faster.</p>
<h2>Internet connection</h2>
<p>Internet is needed for model downloads, web search, license validation, and cloud AI providers. Local chat with an already-downloaded Ollama model can work offline. Cloud prompts are sent to the provider you select.</p>
<h2>Mac and Linux</h2>
<p>YUNA currently supports Windows 10 and Windows 11. Mac and Linux are not supported, and no release date has been announced. More answers in the <a href="/faq/">FAQ</a>.</p>"""
    page("requirements", "YUNA System Requirements: Windows 10/11, 8 GB RAM, GPU Optional",
         "YUNA is a paid Windows application supporting Windows 10 and 11, with 8 GB RAM as the published minimum. Basic lifetime license $10; Pro lifetime license $15.",
         body)


# --------------------------------------------------------------------------- Reviews
def pick(d, *keys, default=""):
    for k in keys:
        if d.get(k) not in (None, ""):
            return d[k]
    return default


def build_reviews():
    f = ROOT / "reviews.json"
    if not f.exists():
        print("  (no reviews.json - skipped /reviews/)")
        return

    data = json.loads(f.read_text(encoding="utf-8"))
    if isinstance(data, list):
        featured_data = None
        review_data = data
    else:
        featured_data = data.get("featured_review")
        review_data = data.get("reviews", [])

    def normalise(r):
        if not isinstance(r, dict):
            return None
        text = str(pick(r, "text", "review", "comment", "body")).strip()
        name = str(pick(r, "name", "author", "user")).strip()
        try:
            rating = max(1, min(5, int(float(pick(r, "rating", "stars", default=5)))))
        except (TypeError, ValueError):
            rating = 5
        if not text or not name:
            return None
        return {
            "name": name,
            "rating": rating,
            "text": text,
            "date": str(pick(r, "date")),
            "role": str(pick(r, "role")),
            "privacy": str(pick(r, "privacy")),
            "screenshot": str(pick(r, "screenshot")),
        }

    featured = normalise(featured_data) if featured_data else None
    revs = [item for item in (normalise(r) for r in review_data) if item]
    all_reviews = ([featured] if featured else []) + revs
    if not all_reviews:
        print("  (reviews.json has no usable entries - skipped /reviews/)")
        return

    cards = "".join(
        f'<article class="card"><div class="stars" aria-label="{x["rating"]} out of 5">'
        f'{"&#9733;" * x["rating"]}{"&#9734;" * (5 - x["rating"])}</div>'
        f'<p>{E(x["text"])}</p><p class="meta">{E(x["name"])}'
        f'{(" &middot; " + E(x["date"])) if x["date"] else ""} &middot; verified user</p></article>'
        for x in revs
    )

    featured_html = ""
    if featured:
        screenshot = featured["screenshot"].strip()
        if screenshot.startswith("./"):
            screenshot = "/" + screenshot[2:]
        elif screenshot and not screenshot.startswith(("https://", "http://", "/")):
            screenshot = "/" + screenshot
        screenshot = screenshot.replace(" ", "%20")
        privacy = featured["privacy"] or "Username hidden for privacy"
        role = featured["role"] or "Microsoft Store · Voice control and accessibility"
        image_html = (
            f'<div class="featured-review-image-frame">'
            f'<img class="featured-review-image" src="{E(screenshot)}" '
            f'alt="Microsoft Store review screenshot with the account name hidden for privacy.">'
            f'</div>'
            if screenshot else ""
        )
        featured_html = (
            '<section class="featured-review" aria-label="Featured Microsoft Store review">'
            '<div class="featured-review-copy">'
            f'<div class="stars" aria-label="{featured["rating"]} out of 5">'
            f'{"&#9733;" * featured["rating"]}{"&#9734;" * (5 - featured["rating"])}</div>'
            '<p class="meta">5★ Microsoft Store Review</p>'
            f'<blockquote>{E(featured["text"])}</blockquote>'
            f'<p class="meta"><strong>{E(featured["name"])}</strong> &middot; {E(role)}'
            f' &middot; {E(privacy)}</p></div>'
            f'<div class="featured-review-proof">{image_html}</div></section>'
        )

    avg_display = round(sum(x["rating"] for x in all_reviews) / len(all_reviews), 1)
    avg_exact = round(sum(x["rating"] for x in all_reviews) / len(all_reviews), 2)
    extra = {
        "review": [{
            "@type": "Review",
            "author": {"@type": "Person", "name": x["name"]},
            "reviewRating": {"@type": "Rating", "ratingValue": x["rating"], "bestRating": 5},
            "reviewBody": x["text"],
            **({"datePublished": x["date"]} if re.match(r"^\d{4}-\d{2}-\d{2}$", x["date"]) else {}),
        } for x in all_reviews],
        "aggregateRating": {"@type": "AggregateRating", "ratingValue": avg_exact,
                            "reviewCount": len(all_reviews), "bestRating": 5},
    }
    page("reviews", "YUNA Reviews from Real Users",
         f"What people say about YUNA. {len(all_reviews)} customer reviews, average {avg_display}/5.",
         f'<h1>What people say about YUNA</h1>'
         f'<p class="lead">{len(all_reviews)} customer reviews · Average rating {avg_display}/5</p>'
         f'{featured_html}{cards}',
         [app_schema(extra)])


# --------------------------------------------------------------------------- Blog
def build_blog():
    manifest = ROOT / "blogs" / "index.json"
    if not manifest.exists():
        print("  (blogs/index.json not found - skipped blog)")
        return
    data = json.loads(manifest.read_text(encoding="utf-8"))
    posts = data if isinstance(data, list) else data.get("posts", [])
    posts.sort(key=lambda p: p.get("date") or "", reverse=True)

    cards = []
    for p in posts:
        slug = p.get("slug")
        md_file = ROOT / "blogs" / f"{slug}.md"
        if not slug or not md_file.exists():
            print("  ! skipping missing post:", slug)
            continue
        text = md_file.read_text(encoding="utf-8")
        text = re.sub(r"\A\s*#\s+.*\n", "", text, count=1)  # we render the title as <h1>
        content = markdown.markdown(text, extensions=["fenced_code", "tables", "toc"])
        title = p.get("title") or slug
        excerpt = p.get("excerpt") or re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", content)).strip()[:155]
        d = str(p.get("date") or "")[:10]
        author = p.get("author") or "Code-7"
        tags = " ".join(f'<span class="meta">#{E(t)}</span>' for t in p.get("tags", []))
        body = (f'<p class="meta"><a href="/blog/">&larr; All posts</a></p><article><h1>{E(title)}</h1>'
                f'<p class="meta">{E(d)} &middot; {E(author)} {tags}</p><div class="md">{content}</div></article>')
        schema = [{
            "@context": "https://schema.org", "@type": "Article", "headline": title[:110],
            "description": excerpt, "image": OG_IMAGE,
            "author": {"@type": "Person", "name": author},
            "publisher": {"@type": "Organization", "name": "YUNA", "url": SITE + "/"},
            "mainEntityOfPage": f"{SITE}/blog/{slug}/",
            **({"datePublished": d, "dateModified": TODAY} if re.match(r"^\d{4}-\d{2}-\d{2}$", d) else {}),
        }]
        page(f"blog/{slug}", f"{title} | YUNA Blog", excerpt[:155], body, schema,
             og_type="article", lastmod=TODAY)
        cards.append(f'<a class="card" href="/blog/{E(slug)}/"><h2>{E(title)}</h2><p>{E(excerpt)}</p>'
                     f'<p class="meta">{E(d)}</p></a>')

    # Old links like /blog/?p=slug are forwarded to the new static URLs.
    redirect = ('<script>var p=new URLSearchParams(location.search).get("p");'
                'if(p)location.replace("/blog/"+encodeURIComponent(p)+"/");</script>')
    page("blog", "YUNA Blog: Local AI Companion Guides, News & Updates",
         "Guides, release notes and tips for YUNA, the local AI companion with a Live2D face.",
         '<h1>News, guides &amp; updates</h1><p class="lead">Everything about your local AI companion.</p>'
         + ("".join(cards) or "<p>No posts yet.</p>"),
         head_extra=redirect)


# --------------------------------------------------------------------------- Sitemap / robots
def write_sitemap():
    rows = [("", TODAY)] + generated
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, mod in rows:
        xml.append(f"<url><loc>{SITE}/{path}</loc><lastmod>{mod}</lastmod></url>")
    xml.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
    print("  wrote sitemap.xml with", len(rows), "URLs")
    robots = ROOT / "robots.txt"
    if not robots.exists():
        robots.write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
        print("  wrote robots.txt")
    else:
        print("  robots.txt exists - left unchanged (make sure it has: Sitemap: %s/sitemap.xml)" % SITE)


def main():
    print("Building YUNA site pages...")
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "pages.css").write_text(CSS, encoding="utf-8")
    build_faq()
    build_models()
    build_requirements()
    build_reviews()
    build_blog()
    write_sitemap()
    print("Done. Commit and push everything, then submit sitemap.xml in Search Console.")


if __name__ == "__main__":
    main()
