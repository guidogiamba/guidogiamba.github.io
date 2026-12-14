#!/usr/bin/env python3
"""Builds the static portfolio from content.py. Run: python3 build.py"""
import html, os
from content import SITE, UI, HOW, EXPERIENCE, SKILLS, EDUCATION, LANGS, WRITING, WRITING_LEAD, CASES

ROOT = os.path.dirname(os.path.abspath(__file__))
from blog import load_posts, nice_date
from cajonera_content import DECISIONS
POSTS = load_posts()
import hashlib
LOGOS = {"itti": "itti.png", "Etermax": "etermax.svg", "UADE": "uade.png", "Neuronal": "neuronal.png"}
CSS_V = hashlib.sha1(open(os.path.join(ROOT, "assets", "style.css"), "rb").read()).hexdigest()[:8]  # cache busting
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..700&display=swap">'
OG_V = {l: hashlib.sha1(open(os.path.join(ROOT, "assets", f"og-{l}.png"), "rb").read()).hexdigest()[:8] for l in ("en", "es")}  # para que LinkedIn pida la imagen nueva
ANCHORS = ["work", "writing", "experience", "contact"]  # #contact es el pie de cada página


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
<meta property="og:image" content="{SITE['url']}assets/og-{lang}.png?v={OG_V[lang]}">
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
    links = [f'<a href="{"" if a == "contact" else home}#{a}">{n}</a>' for a, n in zip(ANCHORS, t["nav"])]
    if POSTS:
        links.insert(2, f'<a href="{home}blog/">{t["blog"]}</a>')
    links.insert(1, f'<a href="{home}#apps">{"My apps" if lang == "en" else "Mis apps"}</a>')
    links = "".join(links)
    return f"""<header class="top"><div class="wrap top-in">
<a class="brand" href="{home}" aria-label="Home"><img src="{pre}assets/face.png" alt="">Guido Giambartolomei</a>
<nav class="nav">{links}<a class="lang" href="{alt_href}">{t['lang_switch']}</a><a class="cv" href="{pre}assets/cv/Guido-Giambartolomei-CV-{lang.upper()}.pdf" target="_blank" rel="noopener">{t['cv']} ↓</a></nav>
</div><nav class="subnav wrap" aria-label="Secciones">{links}</nav></header>"""


def chat(lang, pre):
    """Mini conversación con el mail. Reemplaza los mailto: no abre ninguna app ni pestaña."""
    es = lang == "es"
    x = lambda en, sp: sp if es else en
    return f"""<div id="chat" class="chat" popover aria-label="{x('Contact', 'Contacto')}">
<div class="chat-h"><img src="{pre}assets/face-line.png" alt=""><b>Guido</b><button type="button" popovertarget="chat" popovertargetaction="hide" aria-label="{x('Close', 'Cerrar')}">✕</button></div>
<p class="msg">{x("Want to talk?", "¿Querés que hablemos?")}</p>
<p class="msg">{x("Email me at", "Mandame un correo a")}<b class="mail">{SITE['email']}</b></p>
<button type="button" class="copy" data-done="{x('Copied ✓', 'Copiado ✓')}">{x("Copy email", "Copiar mail")}</button>
</div>
<script>
(() => {{
  const c = document.getElementById("chat"), copy = c.querySelector(".copy"), label = copy.textContent;
  let from;
  // El chat sale de donde se tocó: debajo del botón, o arriba si no entra.
  document.addEventListener("click", e => {{ const b = e.target.closest('[popovertarget="chat"]'); if (b && !c.contains(b)) from = b; }}, true);
  c.addEventListener("toggle", e => {{
    if (e.newState !== "open" || !from) return;
    copy.textContent = label;
    const r = from.getBoundingClientRect(), w = c.offsetWidth, h = c.offsetHeight;
    const below = r.bottom + 10 + h < innerHeight;
    c.style.left = Math.max(12, Math.min(r.left + r.width / 2 - w / 2, innerWidth - w - 12)) + "px";
    c.style.top = Math.max(12, below ? r.bottom + 10 : r.top - h - 10) + "px";
  }});
  copy.addEventListener("click", () => {{
    const mail = c.querySelector(".mail");
    // Si el navegador no deja copiar, queda el mail seleccionado.
    navigator.clipboard.writeText(mail.textContent).then(() => copy.textContent = copy.dataset.done, () => getSelection().selectAllChildren(mail));
  }});
}})();
</script>"""


def footer(lang):
    t = UI[lang]
    write = "Write to me" if lang == "en" else "Escribime"
    mail = SITE["email"]
    return f"""<footer id="contact" class="pop-foot"><div class="wrap">
<div class="pf-cta"><p>{write}</p><button type="button" class="pf-mail" popovertarget="chat">{mail}</button>
<div class="pf-links"><a href="{SITE['linkedin']}" target="_blank" rel="noopener">LinkedIn ↗</a><a href="/assets/cv/Guido-Giambartolomei-CV-{lang.upper()}.pdf" target="_blank" rel="noopener">{t['cv']} ↓</a></div></div>
<div class="pf-bottom"><span>© 2026 Guido Giambartolomei</span><span>{t["footer"]}</span></div>
</div></footer>
{chat(lang, "/")}"""


def meta_line(c):
    return ", ".join(x for x in [c["company"].replace(" · ", ", "), c["year"]] if x)


def cajonera_section(lang, pre):
    """Cajonera como sección propia: para qué sirve y la app para usar, en un celular y una compu."""
    es = lang == "es"
    x = lambda en, sp: sp if es else en
    steps = [
        (x("Save it on your phone", "Guardalo en el celu"), x("From the share menu, without typing anything.", "Desde el menú de compartir, sin escribir nada.")),
        (x("Open it on your computer", "Abrilo en la compu"), x("It is already there, sorted into its drawer.", "Ya está ahí, ordenado en su cajón.")),
        (x("Mark it as seen", "Marcalo como visto"), x("It leaves the list and stays in your history.", "Sale de la lista y queda en el historial.")),
    ]
    items = "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in steps)
    phone, desk = x("Phone", "Celular"), x("Computer", "Compu")
    return f"""<section id="apps" class="wrap sec">
<div class="sec-h"><h2>{x("My apps", "Mis apps")}</h2></div>
<div class="app-intro"><h3><img src="{pre}assets/img/cajonera-icon.svg" alt="">Cajonera</h3>
<p>{x("I designed this app and I use it every day to pass links between my devices: computer, tablet and iPhone.", "Es una app que diseñé yo y que uso todos los días para pasarme links entre mis dispositivos: la computadora, la tablet y el iPhone.")}</p>
<p>{x("It started from a need of my own: I kept sending myself links to open them on another screen. So I built it for myself.", "Nació de una necesidad propia: me la pasaba mandándome links para abrirlos en otra pantalla. Por eso me la armé para mí.")}</p></div>
<ol class="steps">{items}</ol>
<p class="try">{x("Try the demo: add a link on the phone and watch it appear on the computer.", "Probá la demo: agregá un enlace en el celular y mirá cómo aparece en la compu.")}</p>
<div class="devices">
<figure class="dev-phone"><div class="screen"><iframe src="{pre}cajonera/" title="Cajonera, {phone}" loading="lazy" allow="clipboard-read; clipboard-write"></iframe></div><figcaption>{phone}</figcaption></figure>
<figure class="dev-desk"><div class="screen"><iframe src="{pre}cajonera/" title="Cajonera, {desk}" loading="lazy" tabindex="-1"></iframe></div><figcaption>{desk}</figcaption></figure>
</div>
<p class="demo-note">{x("This is a demo with sample links, in Spanish. Both screens share your browser's storage; in the real app they sync through your account.", "Es una demo con enlaces de ejemplo. Las dos pantallas comparten el almacenamiento de tu navegador; en la app real se sincronizan con tu cuenta.")}</p>
<div class="btns"><a class="btn ghost" href="{pre}cajonera/" target="_blank" rel="noopener">{x("Open full screen", "Abrir en pantalla completa")} ↗</a><a class="textlink" href="cajonera-{x("design", "diseno")}.html">{x("How I designed it", "Cómo la diseñé")}</a></div>
<script>
// La pantalla de compu se arma a 1000 px y se achica hasta entrar.
(() => {{ const box = document.querySelector(".dev-desk .screen"), f = box.firstElementChild;
  new ResizeObserver(() => {{ const k = box.clientWidth / 1000; f.style.transform = `scale(${{k}})`; f.style.height = `${{box.clientHeight / k}}px`; }}).observe(box); }})();
</script>
</section>"""


def decisions_page(lang):
    t = UI[lang]
    d = DECISIONS[lang]
    es = lang == "es"
    depth = 1 if es else 0
    pre = "../" * depth
    name = "cajonera-diseno.html" if es else "cajonera-design.html"
    alt = "../cajonera-design.html" if es else "es/cajonera-diseno.html"
    back = "Volver a Cajonera" if es else "Back to Cajonera"
    body = f"""{header(lang, depth, alt, "./")}
<main class="case">
<div class="wrap narrow">
<a class="back" href="./#apps">← {back}</a>
<h1>{d['title']}</h1>
<p class="lede">{d['summary']}</p>
</div>
<article class="wrap narrow prose">
{render_blocks(d["blocks"], t, pre)}
</article>
</main>
{footer(lang)}"""
    canonical = ("es/" if es else "") + name
    alt_abs = SITE["url"] + ("cajonera-design.html" if es else "es/cajonera-diseno.html")
    return page(lang, f"{d['title']} · Guido Giambartolomei", d["summary"], body, depth, alt_abs, canonical)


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
<div class="sec-h split"><div><h2>{t['blog_home']}</h2><p>{t['blog_sub']}</p></div><a class="more" href="blog/">{t['blog_all']}</a></div>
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
<div class="wrap narrow"><a class="next" href="./"><span class="eyebrow">Blog</span><span class="next-t">{t['blog_back']}</span></a></div>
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


def zoom(src, alt, t, lazy=False):
    """Imagen de un caso que se amplía en la misma página. Sin JS, el link abre la imagen."""
    en = t is UI["en"]
    label = ("Enlarge" if en else "Ampliar") + (f": {alt}" if alt else (" image" if en else " imagen"))
    load = ' loading="lazy"' if lazy else ""
    return f'<a class="zoom" href="{src}" aria-label="{html.escape(label)}"><img src="{src}" alt="{html.escape(alt)}"{load}></a>'


def viewer(lang):
    es = lang == "es"
    return f"""<dialog id="viewer" aria-label="{'Imagen ampliada' if es else 'Enlarged image'}">
<div class="v-bar"><span>{'Tocá la imagen para acercar o alejar' if es else 'Tap the image to zoom in or out'}</span><button type="button" autofocus>{'Cerrar' if es else 'Close'} ✕</button></div>
<div class="v-scroll"><img alt=""></div>
</dialog>
<script>
(() => {{
  const d = document.getElementById("viewer"), img = d.querySelector("img");
  document.querySelectorAll("a.zoom").forEach(a => a.addEventListener("click", e => {{
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    img.src = a.href; img.alt = a.querySelector("img").alt; img.classList.remove("full");
    d.showModal(); d.querySelector(".v-scroll").scrollTo(0, 0);
  }}));
  img.addEventListener("click", () => img.classList.toggle("full"));
  d.querySelector("button").addEventListener("click", () => d.close());
}})();
</script>"""


def render_blocks(blocks, t, pre):
    out = []
    for b in blocks:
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
            out.append(f'<figure>{zoom(pre + "assets/img/" + b[1], b[2], t, lazy=True)}{cap}</figure>')
        elif k == "link":
            out.append(f'<p><a class="btn ghost" href="{b[1]}" target="_blank" rel="noopener">{t[b[2]]} ↗</a></p>')
    return "".join(out)


def case_page(c, lang, nxt):
    t = UI[lang]
    d = c[lang]
    depth = 1 if lang == "en" else 2
    pre = "../" * depth
    home_href = "../"
    alt = f"../../work/{c['slug']}.html" if lang == "es" else f"../es/work/{c['slug']}.html"
    tags = "".join(f"<span class=tag>{x}</span>" for x in d["tags"])
    cover = f'<figure class="cover">{zoom(pre + "assets/img/" + c["cover"], "", t)}</figure>' if c["cover"] else ""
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
{render_blocks(d["blocks"], t, pre)}
</article>
<div class="wrap narrow">
<a class="next" href="{nxt['slug']}.html"><span class="eyebrow">{t['next']}</span><span class="next-t">{nxt[lang]['title']}</span></a>
</div>
</main>
{viewer(lang)}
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
    from portada import home
    import shutil  # rebuild the blog from scratch so a deleted post also disappears from the site
    for d in ("blog", "es/blog"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    if os.path.exists(os.path.join(ROOT, "feed.xml")):
        os.remove(os.path.join(ROOT, "feed.xml"))
    for lang, base in (("en", ""), ("es", "es/")):
        write(base + "index.html", home(lang))
        write(base + ("cajonera-diseno.html" if lang == "es" else "cajonera-design.html"), decisions_page(lang))
        for i, c in enumerate(CASES):
            write(f"{base}work/{c['slug']}.html", case_page(c, lang, CASES[(i + 1) % len(CASES)]))
        if POSTS:
            write(base + "blog/index.html", blog_index(lang))
            for p in POSTS:
                write(f"{base}blog/{p['slug']}.html", post_page(p, lang))
    if POSTS:
        write("feed.xml", rss())
    print("built", 2 * (1 + len(CASES) + (1 + len(POSTS) if POSTS else 0)), "pages")
