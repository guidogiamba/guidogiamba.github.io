#!/usr/bin/env python3
"""Builds the static portfolio from content.py. Run: python3 build.py"""
import html, os
from content import SITE, UI, HOW, EXPERIENCE, SKILLS, EDUCATION, LANGS, WRITING, WRITING_LEAD, CASES

ROOT = os.path.dirname(os.path.abspath(__file__))
from blog import load_posts, nice_date
POSTS = load_posts()
from explore import theme_decks
import hashlib
LOGOS = {"itti": "itti.png", "Etermax": "etermax.svg", "UADE": "uade.png", "Neuronal": "neuronal.png"}
CSS_V = hashlib.sha1(open(os.path.join(ROOT, "assets", "style.css"), "rb").read()).hexdigest()[:8]  # cache busting
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400&display=swap">'
ANCHORS = ["work", "writing", "experience", "contact"]


def pick(s, lang):
    """'english|español' -> the side for lang."""
    if "|" not in s:
        return s
    en, es = s.split("|", 1)
    return en if lang == "en" else es


def page(lang, title, desc, body, depth, alt_href, canonical):
    pre = "../" * depth
    other = "es" if lang == "en" else "en"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<link rel="canonical" href="{SITE['url']}{canonical}">
<link rel="alternate" hreflang="{other}" href="{alt_href}">
<link rel="icon" href="{pre}assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="{pre}assets/favicon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="{pre}assets/apple-touch-icon.png">
<meta property="og:image" content="{SITE['url']}assets/og-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Guido Giambartolomei · UX Researcher & Designer">
<meta name="twitter:card" content="summary_large_image">
{FONTS}
<link rel="stylesheet" href="{pre}assets/style.css?v={CSS_V}">
</head>
<body>
{body}
</body>
</html>
"""


def header(lang, depth, alt_href, home):
    t = UI[lang]
    pre = "../" * depth
    links = [f'<a href="{home}#{a}">{n}</a>' for a, n in zip(ANCHORS, t["nav"])]
    if POSTS:
        links.insert(2, f'<a href="{home}blog/">{t["blog"]}</a>')
    links = "".join(links)
    return f"""<header class="top"><div class="wrap top-in">
<a class="brand" href="{home}" aria-label="Home"><img src="{pre}assets/face.png" alt="">Guido Giambartolomei</a>
<nav class="nav">{links}<a class="lang" href="{alt_href}">{t['lang_switch']}</a><a class="cv" href="{pre}assets/cv/Guido-Giambartolomei-CV-{lang.upper()}.pdf" target="_blank" rel="noopener">{t['cv']} ↓</a></nav>
</div></header>"""


FOOT_Q = {
    "en": [("Need in-depth interviews?", "In-depth interviews"),
           ("A usability test before launch?", "Usability test"),
           ("A survey people actually finish?", "Survey"),
           ("A flow people drop halfway through?", "A flow people drop"),
           ("Copy that confuses instead of helping?", "Content design"),
           ("A team that needs someone who researches and designs?", "Joining the team")],
    "es": [("¿Necesitás entrevistas en profundidad?", "Entrevistas en profundidad"),
           ("¿Un test de usabilidad antes de lanzar?", "Test de usabilidad"),
           ("¿Una encuesta que la gente sí termine?", "Encuesta"),
           ("¿Un flujo que la gente abandona a la mitad?", "Un flujo que se abandona"),
           ("¿Textos que confunden en vez de ayudar?", "Content design"),
           ("¿Un equipo que necesita a alguien que investigue y diseñe?", "Sumarme al equipo")],
}


def footer(lang):
    from urllib.parse import quote
    t = UI[lang]
    talk = "Let's talk" if lang == "en" else "Hablemos"
    write = "Write to me" if lang == "en" else "Escribime"
    mail = SITE["email"]
    qs = "".join(f'<li><a href="mailto:{mail}?subject={quote(subj)}"><span class="fq-q">{q}</span><span class="fq-cta">{talk} <span aria-hidden="true">→</span></span></a></li>'
                 for q, subj in FOOT_Q[lang])
    return f"""<footer id="contact" class="pop-foot"><div class="wrap">
<div class="pf-id"><img src="/assets/face.png" alt=""><span>@guidogiamba</span></div>
<ul class="pf-q">{qs}</ul>
<div class="pf-cta"><p>{write}</p><a class="pf-mail" href="mailto:{mail}">{mail}</a>
<div class="pf-links"><a href="{SITE['linkedin']}" target="_blank" rel="noopener">LinkedIn ↗</a><a href="/assets/cv/Guido-Giambartolomei-CV-{lang.upper()}.pdf" target="_blank" rel="noopener">{t['cv']} ↓</a></div></div>
<div class="pf-bottom"><span>© 2026 Guido Giambartolomei</span><span>{t["footer"]}</span></div>
</div></footer>"""


def meta_line(c):
    return " · ".join(x for x in [c["company"], c["year"]] if x)


def card(c, lang, pre):
    d = c[lang]
    t = UI[lang]
    href = f"{pre}work/{c['slug']}.html"
    img = f'<img src="{pre if lang=="en" else "../"}assets/img/{c["cover"]}" alt="" loading="lazy">' if c["cover"] else ""
    outcome = f'<p class="outcome">{d["outcome"]}</p>' if d["outcome"] else ""
    return f"""<a class="card" href="{href}">
<div class="card-img">{img}</div>
<div class="card-body">
<p class="eyebrow">{meta_line(c)} · {d['role']}</p>
<h3>{d['title']}</h3>
<p>{d['summary']}</p>
{outcome}
<span class="more">{t['case_cta']} →</span>
</div></a>"""


def home(lang):
    t = UI[lang]
    depth = 0 if lang == "en" else 1
    pre = "" if lang == "en" else ""  # work/ is relative to the language root
    alt = "es/" if lang == "en" else "../"
    homehref = "./"
    feats = "".join(card(c, lang, pre) for c in CASES if c["featured"])
    others = "".join(
        f'<a class="row" href="work/{c["slug"]}.html"><span class="row-t">{c[lang]["title"]}</span><span class="row-m">{meta_line(c)}</span><span class="row-d">{c[lang]["summary"]}</span><span class="arrow">→</span></a>'
        for c in CASES if not c["featured"])
    apre = "" if lang == "en" else "../"
    def logo(co):
        f = next((v for k, v in LOGOS.items() if co.startswith(k)), None)
        inner = f'<img src="{apre}assets/logos/{f}" alt="">' if f else f'<span>{co[0]}</span>'
        return f'<span class="logo">{inner}</span>'
    exp = "".join(f'<div class="exp"><span class="yrs">{y}</span><div class="who">{logo(co)}<div><h3>{r}</h3><p class="co">{co}</p></div></div><p>{d}</p></div>' for y, r, co, d in EXPERIENCE[lang])
    lst = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    feat_w = "".join(
        f'<a class="piece" href="{pick(w["url"], lang)}" target="_blank" rel="noopener"><p class="eyebrow">{w["outlet"]}</p>'
        f'<h3>“{pick(w["title"], lang)}”</h3><p>{pick(w["desc"], lang)}</p><span class="more">{t["read"]} ↗</span></a>'
        for w in WRITING["featured"])
    jour = ""
    for w in WRITING["journalism"]:
        links = "".join(f'<li><a href="{pick(u, lang)}" target="_blank" rel="noopener">{pick(l, lang)} ↗</a></li>' for l, u in w["links"] if "421.news/author" in u)
        jour += f'<div class="col"><p class="eyebrow">{pick(w["years"], lang)}</p><h3>{w["outlet"]}</h3><p>{pick(w["desc"], lang)}</p>{"<ul class=links>"+links+"</ul>" if links else ""}</div>'
    acad = "".join(f'<li>{pick(a, lang)}</li>' for a, _ in WRITING["academic"])
    body = f"""{header(lang, depth, alt, homehref)}
<main>
<section class="hero wrap">
<p class="eyebrow">{t['location']}</p>
<h1>{t['hero_h']}</h1>
<p class="hero-role">{t['hero_role']}</p>
<p class="hero-sub">{t['hero_sub']}</p>
<div class="btns"><a class="btn" href="#work">{t['cta_work']}</a><a class="btn ghost" href="#writing">{t['cta_writing']}</a><a class="btn ghost" href="{SITE['linkedin']}" target="_blank" rel="noopener">LinkedIn ↗</a></div>
<div class="stats">{"".join(f'<div class="stat"><span class="stat-n">{n}</span><span class="stat-l">{l}</span></div>' for n, l in t["stats"])}</div>
</section>

<section id="work" class="wrap sec">
<div class="sec-h"><h2>{t['featured_h']}</h2><p>{t['featured_sub']}</p></div>
<div class="cards">{feats}</div>
<div class="sec-h by-theme"><h2 class="sub-h">{t['theme_h']}</h2><p>{t['theme_sub']}</p></div>
{theme_decks(lang, apre, "work/")}
</section>

<section id="writing" class="writing">
<div class="wrap">
<div class="sec-h"><p class="eyebrow">{t['writing_h']}</p><h2 class="lead">{WRITING_LEAD[lang]}</h2><p>{t['writing_sub']}</p></div>
<div class="pieces">{feat_w}</div>
<h3 class="mini-h">{t['columns']}</h3>
<div class="cols">{jour}</div>
<h3 class="mini-h">{t['academic']}</h3>
<ul class="acad">{acad}</ul>
</div>
</section>
{blog_home(lang)}
<section id="experience" class="wrap sec">
<div class="sec-h"><h2>{t['exp_h']}</h2></div>
<div class="exps">{exp}</div>
<div class="cols3">
<div><h3 class="mini-h">{t['skills_h']}</h3>{lst(SKILLS[lang])}</div>
<div><h3 class="mini-h">{t['edu_h']}</h3>{lst(EDUCATION[lang])}</div>
<div><h3 class="mini-h">{t['lang_h']}</h3>{lst(LANGS[lang])}</div>
</div>
</section>


</main>
{footer(lang)}"""
    desc = t["hero_sub"]
    canonical = "" if lang == "en" else "es/"
    alt_abs = SITE["url"] + ("es/" if lang == "en" else "")
    return page(lang, f"Guido Giambartolomei · {t['title']}", desc, body, depth, alt_abs, canonical)


def post_row(p, lang, href):
    t = UI[lang]
    return (f'<a class="post-row" href="{href}"><span class="post-d">{nice_date(p["date"], lang)}</span>'
            f'<span class="post-t">{html.escape(p["title"])} <span class="tag">{t["blog_lang"][p["lang"]]}</span></span>'
            f'<span class="post-s">{html.escape(p["summary"])}</span><span class="arrow">→</span></a>')


def blog_home(lang):
    if not POSTS:
        return ""
    t = UI[lang]
    rows = "".join(post_row(p, lang, f"blog/{p['slug']}.html") for p in POSTS[:3])
    return f"""<section id="blog" class="wrap sec">
<div class="sec-h split"><div><h2>{t['blog_home']}</h2><p>{t['blog_sub']}</p></div><a class="more" href="blog/">{t['blog_all']} →</a></div>
<div class="posts">{rows}</div>
</section>"""


def blog_index(lang):
    t = UI[lang]
    depth = 1 if lang == "en" else 2
    alt = "../es/blog/" if lang == "en" else "../../blog/"
    rows = "".join(post_row(p, lang, f"{p['slug']}.html") for p in POSTS)
    body = f"""{header(lang, depth, alt, "../")}
<main class="case">
<div class="wrap narrow">
<h1>{t['blog_h']}</h1>
<p class="lede">{t['blog_sub']}</p>
<div class="posts">{rows}</div>
</div>
</main>
{footer(lang)}"""
    canonical = ("" if lang == "en" else "es/") + "blog/"
    alt_abs = SITE["url"] + ("es/" if lang == "en" else "") + "blog/"
    return page(lang, f"Blog · Guido Giambartolomei", t["blog_sub"], body, depth, alt_abs, canonical)


def post_page(p, lang):
    t = UI[lang]
    depth = 1 if lang == "en" else 2
    alt = f"../es/blog/{p['slug']}.html" if lang == "en" else f"../../blog/{p['slug']}.html"
    body = f"""{header(lang, depth, alt, "../")}
<main class="case">
<div class="wrap narrow">
<a class="back" href="./">← {t['blog_back']}</a>
<p class="eyebrow">{nice_date(p['date'], lang)} · {t['blog_lang'][p['lang']]}</p>
<h1>{html.escape(p['title'])}</h1>
<p class="lede">{html.escape(p['summary'])}</p>
</div>
<article class="wrap narrow prose post" lang="{p['lang']}">
{p['html']}
</article>
<div class="wrap narrow"><a class="next" href="./"><span class="eyebrow">Blog</span><span class="next-t">{t['blog_back']} →</span></a></div>
</main>
{footer(lang)}"""
    canonical = ("" if lang == "en" else "es/") + f"blog/{p['slug']}.html"
    alt_abs = SITE["url"] + ("es/" if lang == "en" else "") + f"blog/{p['slug']}.html"
    return page(lang, f"{p['title']} · Guido Giambartolomei", p["summary"], body, depth, alt_abs, canonical)


def rss():
    items = "".join(
        f"<item><title>{html.escape(p['title'])}</title><link>{SITE['url']}blog/{p['slug']}.html</link>"
        f"<guid>{SITE['url']}blog/{p['slug']}.html</guid><pubDate>{p['date']}</pubDate>"
        f"<description>{html.escape(p['summary'])}</description></item>" for p in POSTS)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Guido Giambartolomei · Blog</title>'
            f"<link>{SITE['url']}blog/</link><description>Notes on research, games and products</description>{items}</channel></rss>\n")


def case_page(c, lang, nxt):
    t = UI[lang]
    d = c[lang]
    depth = 1 if lang == "en" else 2
    pre = "../" * depth
    home_href = "../"
    alt = f"../../work/{c['slug']}.html" if lang == "es" else f"../es/work/{c['slug']}.html"
    out = []
    for b in d["blocks"]:
        k = b[0]
        if k == "h":
            out.append(f"<h2>{b[1]}</h2>")
        elif k == "p":
            out.append(f"<p>{b[1]}</p>")
        elif k == "ul":
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in b[1]) + "</ul>")
        elif k == "quote":
            out.append(f"<blockquote>{b[1]}</blockquote>")
        elif k == "img":
            cap = f"<figcaption>{b[2]}</figcaption>" if b[2] else ""
            out.append(f'<figure><img src="{pre}assets/img/{b[1]}" alt="{html.escape(b[2])}" loading="lazy">{cap}</figure>')
        elif k == "link":
            out.append(f'<p><a class="btn ghost" href="{b[1]}" target="_blank" rel="noopener">{t[b[2]]} ↗</a></p>')
    tags = "".join(f"<span class=tag>{x}</span>" for x in d["tags"])
    cover = f'<figure class="cover"><img src="{pre}assets/img/{c["cover"]}" alt=""></figure>' if c["cover"] else ""
    facts = [(t["company"], c["company"]), (t["role"], d["role"])]
    if c["year"]:
        facts.append((t["year"], c["year"]))
    facts_html = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in facts)
    outcome = f'<p class="outcome big">{d["outcome"]}</p>' if d["outcome"] else ""
    body = f"""{header(lang, depth, alt, home_href)}
<main class="case">
<div class="wrap narrow">
<a class="back" href="{home_href}#work">← {t['back']}</a>
<h1>{d['title']}</h1>
<p class="lede">{d['summary']}</p>
<dl class="facts">{facts_html}</dl>
<div class="tags">{tags}</div>
{outcome}
</div>
<div class="wrap wide">{cover}</div>
<article class="wrap narrow prose">
{''.join(out)}
</article>
<div class="wrap narrow">
<a class="next" href="{nxt['slug']}.html"><span class="eyebrow">{t['next']}</span><span class="next-t">{nxt[lang]['title']} →</span></a>
</div>
</main>
{footer(lang)}"""
    canonical = ("" if lang == "en" else "es/") + f"work/{c['slug']}.html"
    alt_abs = SITE["url"] + ("es/" if lang == "en" else "") + f"work/{c['slug']}.html"
    return page(lang, f"{d['title']} · Guido Giambartolomei", d["summary"], body, depth, alt_abs, canonical)


def write(rel, s):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


if __name__ == "__main__":
    import shutil  # rebuild the blog from scratch so a deleted post also disappears from the site
    for d in ("blog", "es/blog"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    if os.path.exists(os.path.join(ROOT, "feed.xml")):
        os.remove(os.path.join(ROOT, "feed.xml"))
    for lang, base in (("en", ""), ("es", "es/")):
        write(base + "index.html", home(lang))
        for i, c in enumerate(CASES):
            write(f"{base}work/{c['slug']}.html", case_page(c, lang, CASES[(i + 1) % len(CASES)]))
        if POSTS:
            write(base + "blog/index.html", blog_index(lang))
            for p in POSTS:
                write(f"{base}blog/{p['slug']}.html", post_page(p, lang))
    if POSTS:
        write("feed.xml", rss())
    print("built", 2 * (1 + len(CASES) + (1 + len(POSTS) if POSTS else 0)), "pages")
