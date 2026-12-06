"""Projects grouped by theme as decks of rounded-square tiles (app-icon style)."""
import html
from content import CASES

THEMES = [
    ("research", "User research", "Investigación de usuarios",
     "Interviews, usability tests and surveys that changed decisions.",
     "Entrevistas, tests de usabilidad y encuestas que cambiaron decisiones.",
     ["user-persona", "preguntados-redesign", "trivia-challengers", "subscriptions", "returning-users", "pet-survey", "pedidosya"]),
    ("content", "Content design", "Content design",
     "Words as product: narrative, microcopy and content systems.",
     "Las palabras como producto: narrativa, microcopy y sistemas de contenido.",
     ["wrapped", "trivia-pass", "word-crack", "user-access"]),
    ("design", "UX design", "Diseño UX",
     "Flows, hierarchy and the states around the happy path.",
     "Flujos, jerarquía y los estados alrededor del camino feliz.",
     ["home", "digital-signature"]),
]
# square tiles for cases whose cover is missing or doesn't crop well to a square
TILES = {s: f"tile-{s}.webp" for s in ["preguntados-redesign", "trivia-challengers", "subscriptions", "returning-users", "pet-survey", "user-access", "pedidosya", "digital-signature"]}
ROT = [-8, 5, -3, 7]


def tile_img(c, img_pre):
    f = TILES.get(c["slug"]) or c["cover"]
    return f'<img src="{img_pre}assets/img/{f}" alt="" loading="lazy">'


def deck(key, name, sub, items, lang, img_pre, link_pre):
    stack = "".join(f'<span class="dk-c" style="--i:{i};--r:{ROT[i]}deg">{tile_img(c, img_pre)}</span>' for i, c in enumerate(items[:4]))
    n = len(items)
    count = (f"{n} project" + ("s" if n != 1 else "")) if lang == "en" else (f"{n} proyecto" + ("s" if n != 1 else ""))
    tiles = "".join(
        f'<a class="tl" href="{link_pre}{c["slug"]}.html" style="--r:{ROT[i % 4]}deg"><span class="tl-img">{tile_img(c, img_pre)}</span>'
        f'<span class="tl-t">{html.escape(c[lang]["title"])}</span><span class="tl-m">{" · ".join(x for x in [c["company"], c["year"]] if x)}</span></a>'
        for i, c in enumerate(items))
    btn = (f'<button class="dk" aria-expanded="false" aria-controls="p-{key}">'
           f'<span class="dk-stack">{stack}</span>'
           f'<span class="dk-n">{name}</span><span class="dk-s">{sub}</span><span class="dk-k">{count} <span aria-hidden="true">↓</span></span></button>')
    panel = f'<div class="dk-panel" id="p-{key}" hidden><div class="tls">{tiles}</div></div>'
    return btn, panel


def theme_decks(lang, img_pre, link_pre):
    L = 0 if lang == "en" else 1
    by = {c["slug"]: c for c in CASES}
    parts = [deck(k, (en, es)[L], (den, des)[L], [by[s] for s in slugs if s in by], lang, img_pre, link_pre)
             for k, en, es, den, des, slugs in THEMES]
    decks = "".join(b for b, _ in parts)
    panels = "".join(p for _, p in parts)
    return f"""<div class="decks">{decks}</div>
<div class="dk-panels">{panels}</div>
<script>
document.querySelectorAll('.dk').forEach(b => b.onclick = () => {{
  const open = b.getAttribute('aria-expanded') === 'true';
  document.querySelectorAll('.dk').forEach(x => {{ x.setAttribute('aria-expanded', 'false'); document.getElementById(x.getAttribute('aria-controls')).hidden = true; }});
  if (!open) {{ b.setAttribute('aria-expanded', 'true'); document.getElementById(b.getAttribute('aria-controls')).hidden = false; }}
}});
</script>"""
