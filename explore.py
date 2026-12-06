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
    return (f'<button class="folder" type="button" data-cat="{key}" aria-expanded="false" aria-controls="fv-{key}">'
            f'<span class="folder-sheets" aria-hidden="true">{sheets}</span>'
            f'<span class="folder-front"><span class="folder-tab" aria-hidden="true">{chips}{more}</span>'
            f'<span class="folder-label"><span class="folder-name">{name}</span><span class="folder-desc">{sub}</span>'
            f'<span class="folder-sub">{count} <span aria-hidden="true">→</span></span></span></span></button>')


def view(key, name, sub, items, lang, img_pre, link_pre):
    close = "Close" if lang == "en" else "Cerrar"
    tiles = "".join(
        f'<a class="tl" href="{link_pre}{c["slug"]}.html" style="--r:{ROT[i % 4]}deg;--d:{i * 0.045:.3f}s"><span class="tl-img">{tile_img(c, img_pre)}</span>'
        f'<span class="tl-t">{html.escape(c[lang]["title"])}</span><span class="tl-m">{" · ".join(x for x in [c["company"], c["year"]] if x)}</span></a>'
        for i, c in enumerate(items))
    return (f'<div class="folder-view" id="fv-{key}" data-cat="{key}" hidden><div class="fv-in">'
            f'<div class="fv-head"><div><h3>{name}</h3><p>{sub}</p></div><button class="fv-close" type="button" aria-label="{close}">×</button></div>'
            f'<div class="tls">{tiles}</div></div></div>')


def theme_decks(lang, img_pre, link_pre):
    L = 0 if lang == "en" else 1
    by = {c["slug"]: c for c in CASES}
    rows = [(k, (en, es)[L], (den, des)[L], [by[s] for s in slugs if s in by]) for k, en, es, den, des, slugs in THEMES]
    folders = "".join(folder(k, n, d, it, lang, img_pre) for k, n, d, it in rows)
    views = "".join(view(k, n, d, it, lang, img_pre, link_pre) for k, n, d, it in rows)
    return f"""<div class="folders">{folders}{views}</div>
<script>
(() => {{
  const grid = document.querySelector('.folders');
  const folders = [...grid.querySelectorAll('.folder')];
  let current = null;
  const place = () => {{
    if (!current) return;
    const view = document.getElementById(current.getAttribute('aria-controls'));
    // put the panel right after the last folder in the clicked folder's row
    const top = current.offsetTop;
    const rowEnd = folders.filter(f => f.offsetTop === top).pop();
    rowEnd.after(view);
    const g = grid.getBoundingClientRect(), r = current.getBoundingClientRect();
    view.style.setProperty('--x', (r.left - g.left + r.width / 2) + 'px');
  }};
  const close = () => {{
    if (!current) return;
    current.setAttribute('aria-expanded', 'false');
    document.getElementById(current.getAttribute('aria-controls')).hidden = true;
    grid.classList.remove('has-open'); current = null;
  }};
  folders.forEach(f => f.onclick = () => {{
    const same = current === f; close();
    if (same) return;
    current = f; f.setAttribute('aria-expanded', 'true'); grid.classList.add('has-open');
    const view = document.getElementById(f.getAttribute('aria-controls'));
    view.hidden = false; place();
    const r = view.getBoundingClientRect();
    if (r.bottom > innerHeight) view.scrollIntoView({{behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest'}});
  }});
  grid.querySelectorAll('.fv-close').forEach(b => b.onclick = () => {{ const f = current; close(); f && f.focus({{preventScroll: true}}); }});
  addEventListener('keydown', e => {{ if (e.key === 'Escape' && current) {{ const f = current; close(); f.focus({{preventScroll: true}}); }} }});
  addEventListener('resize', place);
}})();
</script>"""
