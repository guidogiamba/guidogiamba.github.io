"""Blog: Markdown posts in blog/*.md with a small front matter (title, date, lang, summary)."""
import glob, html, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
# Posts live in the job-search workspace so the candidate drops Markdown files there; "_" files are skipped.
POSTS_DIR = os.path.join(os.path.dirname(ROOT), "ia-job-search", "documents", "blog")


def _inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def md(text):
    """Paragraphs, ## headings, - lists, > quotes, **bold**, *italic*, [links](url)."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        if lines[0].startswith("## "):
            out.append(f"<h2>{_inline(lines[0][3:])}</h2>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{_inline(l[2:])}</li>" for l in lines) + "</ul>")
        elif all(l.startswith(">") for l in lines):
            out.append(f"<blockquote>{_inline(' '.join(l.lstrip('> ') for l in lines))}</blockquote>")
        else:
            out.append(f"<p>{_inline(' '.join(lines))}</p>")
    return "\n".join(out)


def load_posts():
    posts = []
    for path in glob.glob(os.path.join(POSTS_DIR, "*.md")):
        if os.path.basename(path).startswith("_"):
            continue
        raw = open(path, encoding="utf-8").read()
        m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
        if not m:
            continue
        meta = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        slug = os.path.splitext(os.path.basename(path))[0]
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", slug)
        posts.append({"slug": slug, "title": meta.get("title", slug), "date": meta.get("date", ""),
                      "lang": meta.get("lang", "en"), "summary": meta.get("summary", ""), "html": md(m.group(2))})
    return sorted(posts, key=lambda p: p["date"], reverse=True)


MONTHS = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
          "es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]}


def nice_date(d, lang):
    try:
        y, m, dd = d.split("-")
        return f"{int(dd)} {MONTHS[lang][int(m) - 1]} {y}"
    except ValueError:
        return d
