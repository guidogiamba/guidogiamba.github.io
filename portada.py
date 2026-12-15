"""Portada del sitio: cuatro puertas de color, y cada una abre su sección. La usa build.py."""
from build import (CASES, EDUCATION, EXPERIENCE, LANGS, SITE, SKILLS, UI, WRITING,
                   blog_home, cajonera_section, chat, meta_line, page, pick)
from explore import TILES

# (ancla, color, tinta, símbolo, {idioma: (nombre, bajada)})
SECTIONS = [
    ("work", "#4A5FB5", "#FFFFFF", "UX",
     {"es": ("Trabajos", "Research y diseño de producto"), "en": ("Work", "Product research and design")}),
    ("apps", "#D4FF3F", "#14140F", "&lt;/&gt;",
     {"es": ("Mis apps", "Vibecodeadas, para usar acá"), "en": ("My apps", "Vibe-coded, try them here")}),
    ("writing", "#FF6B4A", "#14140F", "“Aa”",
     {"es": ("Lo que escribo", "Juegos, cultura y tecnología"), "en": ("Writing", "Games, culture and technology")}),
    ("experience", "#14140F", "#F6F5F1", "+7",
     {"es": ("Experiencia", "+7 años en research y diseño de producto"), "en": ("Experience", "7+ years in research and product design")}),
]

TEXT = {
    "es": {"hello": "Hola, soy Guido.", "about": "sobre_mi", "close": "Cerrar", "other": "English",
           "write": "Escribime", "sections": "Secciones", "columns": "Columnas y colaboraciones",
           "intro": "UX researcher que también diseña. Investigo cómo las personas entienden y deciden, y armo los flujos que responden a eso."},
    "en": {"hello": "Hi, I'm Guido.", "about": "about_me", "close": "Close", "other": "Español",
           "write": "Write to me", "sections": "Sections", "columns": "Columns and collaborations",
           "intro": "A UX researcher who also designs. I study how people understand and decide, and I build the flows that answer to that."},
}

ROLE = {"es": "UX researcher y diseñador · Buenos Aires", "en": "UX researcher and designer · Buenos Aires"}
LEAD = {"es": "Investigo cómo las personas entienden y deciden dentro de un producto, y diseño los flujos que responden a eso.",
        "en": "I study how people understand and decide inside a product, and I design the flows that answer to that."}

BASE_CSS = """
:root{--bg:#fff;--surface:#F7F7F9;--ink:#14140F;--muted:#55545C;--line:#E1E3E8;--accent:#4A5FB5;--accent-soft:#E8EBF8;--on-accent:#fff;color-scheme:light}
.page{display:none;position:fixed;z-index:20;left:50%;top:56px;bottom:96px;width:min(1080px,calc(100% - 32px));transform:translateX(-50%);flex-direction:column}
.page:target{display:flex;animation:open .28s cubic-bezier(.2,.8,.2,1)}
@keyframes open{from{opacity:0;transform:translateX(-50%) scale(.96)}}
.page .win-bar{justify-content:space-between}
.page .win-bar span.name{display:flex;align-items:center}
.x{display:flex;align-items:center;justify-content:center;min-height:32px;padding:0 14px;border:2px solid var(--ink);border-radius:999px;text-decoration:none}
.x:hover{background:var(--ink);color:#fff}
.page-in{overflow:auto;overscroll-behavior:contain;padding:28px clamp(18px,4vw,44px) 48px}
.page-in>h2{font-size:clamp(30px,4vw,44px);margin-bottom:20px}
.page-in .wrap{padding:0;max-width:none}.page-in .sec{padding:0;margin:0}.page-in .sec-h>h2{display:none}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:28px 20px}
.tile{text-decoration:none;display:block}.tile img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:12px;border:1px solid var(--line);transition:transform .25s}
.tile:hover img{transform:translateY(-4px)}.tile h3{font-size:18px;line-height:1.25;margin:10px 0 2px}.tile p{font-size:14px;color:var(--muted);margin:0}
.page .pieces{margin:0 0 36px}
.page .piece{background:#FFF1ED;border:1px solid #FFD3C9;color:var(--ink)}.page .piece:hover{border-color:#FF6B4A;background:#FFE7E1}
.page .piece p:not(.eyebrow){color:var(--muted)}.page .piece .eyebrow{color:var(--muted)}
.page .notes .col p,.page .notes .acad li{color:var(--muted)}.page .piece .more,.page .notes .links a{color:#A8321A}
.page{display:none;position:fixed;z-index:20;flex-direction:column;overflow:hidden}
.page-in{overflow:auto;overscroll-behavior:contain;padding:28px clamp(18px,4vw,44px) 48px}
.page-in>h2{font-size:clamp(30px,4vw,44px);margin-bottom:20px}
.page-in .wrap{padding:0;max-width:none}.page-in .sec{padding:0;margin:0}.page-in .sec-h>h2{display:none}
.page .pieces{margin:0 0 36px}
.page .piece{background:#FFF1ED;border:1px solid #FFD3C9;color:var(--ink)}.page .piece:hover{border-color:#FF6B4A;background:#FFE7E1}
.page .piece p:not(.eyebrow){color:var(--muted)}.page .piece .eyebrow{color:var(--muted)}
.page .notes .col p,.page .notes .acad li{color:var(--muted)}.page .piece .more,.page .notes .links a{color:#A8321A}
.page-in #blog{margin-top:32px}.page-in #blog .sec-h>div>h2{display:block}
.legal{margin:32px 0 0;font-size:13px;color:var(--muted)}
"""

DOORS_CSS = """
.doorsite h1,.doorsite h2{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}
body.doorsite{background:#F6F5F1;height:100vh;height:100dvh;display:flex;flex-direction:column;overflow:hidden}
.top-b{padding:clamp(16px,3vh,30px) clamp(20px,4vw,48px) clamp(18px,3.5vh,36px)}
.top-row{display:flex;justify-content:space-between;align-items:center;gap:16px;font-size:15px}
.who-b{display:flex;gap:14px;align-items:center}
.face{flex:none;width:68px;height:78px;display:block}
.face img{width:100%;height:100%;object-fit:contain;transform-origin:50% 80%;transition:transform .25s cubic-bezier(.3,1.6,.5,1)}
.face:hover img,.face:active img{transform:rotate(-10deg)}
.links-b .write{padding:0;border:0;background:none;color:inherit;font:inherit;cursor:pointer}.links-b .write:hover{text-decoration:underline}
.links-b{display:flex;align-items:center;gap:24px}.links-b a{text-decoration:none}.links-b a:hover{text-decoration:underline}
.top-b h1{margin:clamp(12px,3.5vh,34px) 0 clamp(8px,2vh,18px);font-size:clamp(46px,min(9.6vw,15vh),124px);line-height:.92;letter-spacing:-.055em}
.top-b p{margin:0;font-size:clamp(17px,min(2vw,3vh),25px);line-height:1.35;max-width:46ch}
.doors{flex:1;display:flex;min-height:0}
.door{flex:1;min-width:0;min-height:0;display:flex;flex-direction:column;justify-content:space-between;gap:12px;padding:28px 24px;text-decoration:none;overflow:hidden;transition:flex-grow .45s cubic-bezier(.2,.8,.2,1)}
.door:hover,.door:focus-visible{flex-grow:2}
.door:focus-visible{outline:3px solid #14140F;outline-offset:-10px}
.glyph{font-size:clamp(56px,min(8vw,15vh),110px);font-weight:700;line-height:.9;letter-spacing:-.05em;white-space:nowrap;transform-origin:left center;transition:transform .45s cubic-bezier(.2,.8,.2,1)}
.door:hover .glyph,.door:focus-visible .glyph{transform:rotate(-4deg) scale(1.08)}
.lab b{display:block;font-size:clamp(22px,2.4vw,30px);letter-spacing:-.025em;line-height:1.05}.lab small{font-size:14px;line-height:1.35}
/* la sección abierta ocupa toda la pantalla y entra desde abajo */
.page{background:#fff;inset:0;left:0;top:0;bottom:0;width:100%;transform:none;border:0;border-radius:0;box-shadow:none}
.page:target{animation:up .35s cubic-bezier(.2,.8,.2,1)}
@keyframes up{from{transform:translateY(100%)}}
.sheet-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px clamp(16px,4vw,48px);flex:none;font-weight:700}
.tabs{display:flex;gap:8px}
.tab-b{display:flex;align-items:center;justify-content:center;min-width:52px;height:40px;padding:0 10px;border-radius:999px;border:2px solid currentColor;text-decoration:none;font-size:16px;font-weight:700}
.tab-b[aria-current]{background:#fff;color:#14140F;border-color:#fff}
.sheet-bar .x{gap:6px;border-color:currentColor}.sheet-bar .x:hover{background:#fff;color:#14140F}
.page-in{flex:1}.page-in>*{max-width:1080px;margin-left:auto;margin-right:auto}
@media (max-width:860px){
 .doorsite .face{width:52px;height:60px}
 .links-b{flex-wrap:wrap;justify-content:flex-end;gap:4px 14px;font-size:14px}.links-b>*{min-height:28px;display:flex;align-items:center}.who-b span:not(.face){display:none}
 .doors{flex-direction:column}
 .door{flex-direction:row-reverse;align-items:center;padding:8px 20px}
 .lab{flex:1}.lab b{font-size:23px}.lab small{font-size:13px}
 .glyph{font-size:clamp(34px,7vh,52px);transform-origin:right center}
 .page{width:100%;top:0;bottom:0}
 .sheet-bar{padding:8px 10px;gap:8px}.tabs{flex:1;display:grid;grid-template-columns:repeat(4,1fr);gap:4px}
 .tab-b{min-width:0;height:40px;padding:0 2px;font-size:11.5px;line-height:1.1;text-align:center;border-radius:12px}
 .x-t{display:none}.sheet-bar .x{min-width:36px;min-height:40px;padding:0;border-radius:12px}
}
.page .acad .pdf{display:inline-block;margin:6px 16px 0 0;padding:6px 0;color:#A8321A;font-weight:600;white-space:nowrap;text-decoration:underline;text-underline-offset:3px}
/* pantallas angostas o bajas (celular apaisado): las puertas no se aplastan, la portada scrollea */
@media (max-width:860px),(max-height:560px){
 body.doorsite{height:auto;min-height:100vh;min-height:100dvh;overflow:visible}
 .doors{flex:1 0 auto;min-height:auto}.door{min-height:170px}
}
@media (max-width:860px){.door{flex-shrink:0;flex-basis:auto;min-height:76px}}
@media (max-width:340px){.doorsite .face{width:40px;height:46px}.links-b{column-gap:9px;font-size:13px}.tab-b{font-size:10.5px}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""



def work(lang, pre):
    base = "work/"
    tiles = "".join(
        f'<a class="tile" href="{base}{c["slug"]}.html"><img src="{pre}assets/img/{c["cover"] or TILES[c["slug"]]}" alt="" loading="lazy">'
        f'<h3>{c[lang]["title"]}</h3><p>{meta_line(c)}</p></a>' for c in CASES)
    return f'<div class="tiles">{tiles}</div><p class="legal">{UI[lang]["footer"]}</p>'


def apps(lang, pre):
    return cajonera_section(lang, pre).replace('id="apps"', "")


def writing(lang, pre):
    t = UI[lang]
    feat = "".join(
        f'<a class="piece" href="{pick(w["url"], lang)}" target="_blank" rel="noopener"><p class="eyebrow">{w["outlet"].replace(" · ", ", ")}</p>'
        f'<h3>“{pick(w["title"], lang)}”</h3><p>{pick(w["desc"], lang)}</p><span class="more">{t["read"]} ↗</span></a>'
        for w in WRITING["featured"])
    cols = ""
    for w in WRITING["journalism"]:
        links = "".join(f'<li><a href="{pick(u, lang)}" target="_blank" rel="noopener">{pick(l, lang)} ↗</a></li>'
                        for l, u in w["links"] if "421.news/author" in u)
        cols += (f'<div class="col"><p class="eyebrow">{pick(w["years"], lang)}</p><h3>{w["outlet"]}</h3>'
                 f'<p>{pick(w["desc"], lang)}</p>{"<ul class=links>" + links + "</ul>" if links else ""}</div>')
    acad = "".join(
        f"<li>{pick(a, lang)}" + "".join(f' <a class="pdf" href="{pre}{u}" target="_blank" rel="noopener">{pick(l, lang)} ↓</a>' for l, u in (links or [])) + "</li>"
        for a, links in WRITING["academic"])
    return (f'<div class="notes"><div class="pieces">{feat}</div><h3 class="mini-h">{TEXT[lang]["columns"]}</h3><div class="cols">{cols}</div>'
            f'<h3 class="mini-h">{t["academic"]}</h3><ul class="acad">{acad}</ul></div>{blog_home(lang)}')


def experience(lang, pre):
    t = UI[lang]
    rows = "".join(f'<div class="exp"><span class="yrs">{y}</span><div class="who"><div><h3>{r}</h3><p class="co">{co}</p></div></div><p>{d}</p></div>'
                   for y, r, co, d in EXPERIENCE[lang])
    lst = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    cols = "".join(f'<div><h3 class="mini-h">{t[k]}</h3>{lst(v[lang])}</div>'
                   for k, v in (("skills_h", SKILLS), ("edu_h", EDUCATION), ("lang_h", LANGS)))
    return f'<div class="exps">{rows}</div><div class="cols3">{cols}</div>'


BODIES = {"trabajos": work, "apps": apps, "escribo": writing, "experiencia": experience}


BODIES = {"work": work, "apps": apps, "writing": writing, "experience": experience}


def home(lang):
    x, t = TEXT[lang], UI[lang]
    es = lang == "es"
    pre = "../" if es else ""
    other = "../" if es else "es/"
    cv = f"{pre}assets/cv/Guido-Giambartolomei-CV-{lang.upper()}.pdf"
    doors, pages = "", ""
    for key, bg, ink, glyph, names in SECTIONS:
        name, sub = names[lang]
        doors += (f'<a class="door" href="#{key}" style="background:{bg};color:{ink}"><span class="glyph" aria-hidden="true">{glyph}</span>'
                  f'<span class="lab"><b>{name}</b><small>{sub}</small></span></a>')
        tabs = "".join(
            f'<a class="tab-b" href="#{k}"{" aria-current=page" if k == key else ""}>{n[lang][0]}</a>'
            for k, _, _, _, n in SECTIONS)
        pages += (f'<section class="page" id="{key}" aria-labelledby="h-{key}"><div class="sheet-bar" style="background:{bg};color:{ink}">'
                  f'<nav class="tabs" aria-label="{x["sections"]}">{tabs}</nav><a class="x" href="#_" aria-label="{x["close"]}"><span class="x-t">{x["close"]} </span>✕</a></div>'
                  f'<div class="page-in" tabindex="-1"><h2 id="h-{key}">{name}</h2>{BODIES[key](lang, pre)}</div></section>')
    body = f"""<style>{BASE_CSS}{DOORS_CSS}</style>
<header class="top-b">
<div class="top-row"><div class="who-b"><span class="face"><img src="{pre}assets/face-line.png" alt=""></span><span>{ROLE[lang]}</span></div>
<nav class="links-b"><a href="{cv}" target="_blank" rel="noopener">CV ↓</a><a href="{SITE['linkedin']}" target="_blank" rel="noopener">LinkedIn ↗</a><button type="button" class="write" popovertarget="chat">{x['write']}</button><a href="{other}">{x['other']}</a></nav></div>
<h1>{x['hello']}</h1>
<p>{LEAD[lang]}</p>
</header>
<main class="doors">{doors}</main>
{pages}
{chat(lang, pre)}
<script>
addEventListener("touchstart", () => {{}}, {{ passive: true }});  // así :active inclina la carita en iPhone
addEventListener("keydown", e => {{ if (e.key === "Escape" && !document.querySelector("#chat:popover-open") && location.hash.length > 2) location.hash = "_"; }});
addEventListener("hashchange", () => document.querySelector(".page:target .page-in")?.focus({{ preventScroll: true }}));
</script>"""
    canonical = "es/" if es else ""
    alt_abs = SITE["url"] + ("" if es else "es/")
    doc = page(lang, f"Guido Giambartolomei · {t['title']}", t["hero_sub"], body, 1 if es else 0, alt_abs, canonical)
    return doc.replace("<body>", '<body class="doorsite">', 1)
