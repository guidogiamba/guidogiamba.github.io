"""Preview: projects grouped as postcard decks, by theme or by company. Built to work/explore.html."""
import html, hashlib
from content import CASES

THEMES = {
    "research": ("User research", "Investigación de usuarios",
                 "Interviews, usability tests and surveys that changed decisions.",
                 "Entrevistas, tests de usabilidad y encuestas que cambiaron decisiones.",
                 ["user-persona", "preguntados-redesign", "trivia-challengers", "subscriptions", "returning-users", "pet-survey", "pedidosya"]),
    "content": ("Content design", "Content design",
                "Words as product: narrative, microcopy and content systems.",
                "Las palabras como producto: narrativa, microcopy y sistemas de contenido.",
                ["wrapped", "trivia-pass", "word-crack", "user-access"]),
    "design": ("UX design", "Diseño UX",
               "Flows, hierarchy and the states around the happy path.",
               "Flujos, jerarquía y los estados alrededor del camino feliz.",
               ["home", "digital-signature"]),
}
COMPANIES = {
    "ueno": ("ueno bank", "ueno bank", "Fintech · 2025–2026", "Fintech · 2025–2026", lambda c: c["company"].startswith("ueno")),
    "etermax": ("Etermax", "Etermax", "Games · 2022–2025", "Juegos · 2022–2025", lambda c: c["company"].startswith("Etermax")),
    "other": ("Other projects", "Otros proyectos", "Outside a full-time role", "Fuera de un trabajo en relación de dependencia", lambda c: not c["company"].startswith(("ueno", "Etermax"))),
}
TINTS = ["#E8EBF8", "#E6F2EC", "#FBEFE3", "#F3E8F6", "#E7F1F6", "#F6F0D9"]
ROT = [-7, 4, -2, 6, -4]


def _by_slug():
    return {c["slug"]: c for c in CASES}


def face(c, lang, img_pre):
    if c["cover"]:
        return f'<img src="{img_pre}assets/img/{c["cover"]}" alt="" loading="lazy">'
    tint = TINTS[int(hashlib.md5(c["slug"].encode()).hexdigest(), 16) % len(TINTS)]
    return f'<div class="pc-type" style="--tint:{tint}"><span>{html.escape(c[lang]["title"])}</span></div>'


def postcard(c, lang, img_pre, i=0):
    d = c[lang]
    meta = " · ".join(x for x in [c["company"], c["year"]] if x)
    return (f'<a class="pc" href="{c["slug"]}.html" style="--r:{ROT[i % len(ROT)]}deg">'
            f'<div class="pc-img">{face(c, lang, img_pre)}</div>'
            f'<span class="pc-m">{meta}</span><span class="pc-t">{html.escape(d["title"])}</span></a>')


def deck(key, name, sub, items, lang, img_pre):
    stack = "".join(f'<div class="dk-c" style="--i:{i};--r:{ROT[i]}deg">{face(c, lang, img_pre)}</div>'
                    for i, c in enumerate(items[:4]))
    n = len(items)
    count = (f"{n} project" + ("s" if n != 1 else "")) if lang == "en" else (f"{n} proyecto" + ("s" if n != 1 else ""))
    cards = "".join(postcard(c, lang, img_pre, i) for i, c in enumerate(items))
    return (f'<div class="dk-wrap"><button class="dk" data-g="{key}" aria-expanded="false">'
            f'<div class="dk-stack">{stack}</div>'
            f'<span class="dk-n">{name}</span><span class="dk-s">{sub}</span><span class="dk-k">{count}</span></button>'
            f'<div class="dk-panel" id="p-{key}" hidden><div class="pcs">{cards}</div></div></div>')


def explore_body(lang, img_pre):
    L = 0 if lang == "en" else 1
    bs = _by_slug()
    themes = "".join(deck("t-" + k, v[L], v[2 + L], [bs[s] for s in v[4] if s in bs], lang, img_pre) for k, v in THEMES.items())
    comps = "".join(deck("c-" + k, v[L], v[2 + L], [c for c in CASES if v[4](c)], lang, img_pre) for k, v in COMPANIES.items())
    t = {"en": ("Work", "Pick an axis. Hover a deck to shuffle it, click to open it.", "By theme", "By company", "Preview · not linked from the site yet"),
         "es": ("Proyectos", "Elegí un eje. Pasá el mouse por un mazo para mezclarlo y hacé clic para abrirlo.", "Por tema", "Por empresa", "Vista previa · todavía no está enlazada en el sitio")}[lang]
    return f"""<section class="wrap sec explore">
<p class="eyebrow">{t[4]}</p>
<div class="sec-h"><h2>{t[0]}</h2><p>{t[1]}</p></div>
<div class="axis" role="tablist"><button role="tab" aria-selected="true" data-axis="theme">{t[2]}</button><button role="tab" aria-selected="false" data-axis="company">{t[3]}</button></div>
<div class="decks" data-axis="theme">{themes}</div>
<div class="decks" data-axis="company" hidden>{comps}</div>
</section>
<script>
document.querySelectorAll('.axis button').forEach(b => b.onclick = () => {{
  document.querySelectorAll('.axis button').forEach(x => x.setAttribute('aria-selected', x === b));
  document.querySelectorAll('.decks').forEach(d => d.hidden = d.dataset.axis !== b.dataset.axis);
}});
document.querySelectorAll('.dk').forEach(b => b.onclick = () => {{
  const p = b.nextElementSibling, open = b.getAttribute('aria-expanded') === 'true';
  b.closest('.decks').querySelectorAll('.dk').forEach(x => {{ x.setAttribute('aria-expanded', 'false'); x.nextElementSibling.hidden = true; x.parentElement.classList.remove('open'); }});
  if (!open) {{ b.setAttribute('aria-expanded', 'true'); p.hidden = false; b.parentElement.classList.add('open'); }}
}});
</script>"""
