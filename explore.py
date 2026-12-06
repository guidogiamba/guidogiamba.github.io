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


def sheet_img(c, img_pre):
    return f'{img_pre}assets/img/{c["cover"] or TILES.get(c["slug"])}'


def folder(key, name, sub, items, lang, img_pre):
    n = len(items)
    count = (f"{n} project" + ("s" if n != 1 else "")) if lang == "en" else (f"{n} proyecto" + ("s" if n != 1 else ""))
    sheets = "".join(f'<span class="fs fs-{i + 1}" style="background-image:url(\'{sheet_img(c, img_pre)}\')"></span>' for i, c in enumerate(items[:3]))
    chips = "".join(f'<span class="fchip">{tile_img(c, img_pre)}</span>' for c in items[:3])
    more = f'<span class="fchip fchip-more">+{n - 3}</span>' if n > 3 else ""
    return (f'<button class="folder" type="button" data-cat="{key}">'
            f'<span class="folder-sheets" aria-hidden="true">{sheets}</span>'
            f'<span class="folder-front"><span class="folder-tab" aria-hidden="true">{chips}{more}</span>'
            f'<span class="folder-label"><span class="folder-name">{name}</span><span class="folder-desc">{sub}</span>'
            f'<span class="folder-sub">{count} <span aria-hidden="true">→</span></span></span></span></button>')


def view(key, name, sub, items, lang, img_pre, link_pre):
    back = "All projects" if lang == "en" else "Todos los proyectos"
    tiles = "".join(
        f'<a class="tl" href="{link_pre}{c["slug"]}.html" style="--r:{ROT[i % 4]}deg"><span class="tl-img">{tile_img(c, img_pre)}</span>'
        f'<span class="tl-t">{html.escape(c[lang]["title"])}</span><span class="tl-m">{" · ".join(x for x in [c["company"], c["year"]] if x)}</span></a>'
        for i, c in enumerate(items))
    return (f'<div class="folder-view" data-cat="{key}" hidden><button class="fv-back" type="button"><span aria-hidden="true">←</span> {back}</button>'
            f'<div class="fv-head"><h3>{name}</h3><p>{sub}</p></div><div class="tls">{tiles}</div></div>')


def theme_decks(lang, img_pre, link_pre):
    L = 0 if lang == "en" else 1
    by = {c["slug"]: c for c in CASES}
    rows = [(k, (en, es)[L], (den, des)[L], [by[s] for s in slugs if s in by]) for k, en, es, den, des, slugs in THEMES]
    folders = "".join(folder(k, n, d, it, lang, img_pre) for k, n, d, it in rows)
    views = "".join(view(k, n, d, it, lang, img_pre, link_pre) for k, n, d, it in rows)
    return f"""<div class="folders-box"><div class="folders">{folders}</div>{views}</div>
<script>
(() => {{
  const box = document.querySelector('.folders-box'), grid = box.querySelector('.folders');
  const show = cat => {{
    grid.hidden = !!cat;
    box.querySelectorAll('.folder-view').forEach(v => v.hidden = v.dataset.cat !== cat);
    if (cat) box.querySelector('.folder-view:not([hidden]) .fv-back').focus({{preventScroll: true}});
  }};
  box.querySelectorAll('.folder').forEach(f => f.onclick = () => show(f.dataset.cat));
  box.querySelectorAll('.fv-back').forEach(b => b.onclick = () => {{ show(null); box.querySelector(`.folder[data-cat="${{b.parentElement.dataset.cat}}"]`).focus({{preventScroll: true}}); }});
}})();
</script>"""
