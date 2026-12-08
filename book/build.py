#!/usr/bin/env python3
"""Assemble the book: Markdown chapters -> one self-contained, printable HTML file."""
import base64
import html
import pathlib
import re
import sys

import markdown
from markdown.extensions.codehilite import CodeHiliteExtension

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "the-cpp-leap.html"
VENDOR = ROOT / "vendor"

PARTS = [
    ("I", "The Machine Underneath",
     "What your source code turns into, where objects live, and what a pointer really is.",
     ["ch01", "ch02", "ch03", "ch04"]),
    ("II", "Owning Things",
     "Who cleans up, when, and what happens when something goes wrong halfway.",
     ["ch05", "ch06", "ch07"]),
    ("III", "Building Abstractions",
     "Classes, templates and the standard library: abstraction that costs nothing at run time.",
     ["ch08", "ch09", "ch10"]),
    ("IV", "Many Threads",
     "Sharing data between cores without races, deadlocks or surprises.",
     ["ch11", "ch12"]),
    ("V", "Going Fast",
     "Caches, latency and the habits of code that answers in microseconds.",
     ["ch13", "ch14"]),
    ("VI", "The Engineer's Craft",
     "Tools, idioms, the operating system and systems bigger than one process.",
     ["ch15", "ch16", "ch17", "ch18"]),
]

MD_EXT = [
    "fenced_code", "tables", "attr_list", "md_in_html", "sane_lists",
    CodeHiliteExtension(css_class="hl", guess_lang=False, use_pygments=True),
]


def md(text):
    return markdown.markdown(text, extensions=MD_EXT, output_format="html")


def md_inline(text):
    out = md(text.strip())
    if out.startswith("<p>") and out.endswith("</p>") and out.count("<p>") == 1:
        out = out[3:-4]
    return out


def parse_quiz(block):
    items, cur = [], None
    for line in block.strip("\n").split("\n"):
        m = re.match(r"^(Q|A):\s?(.*)$", line)
        if m:
            if m.group(1) == "Q":
                cur = {"q": m.group(2), "a": ""}
                items.append(cur)
            else:
                cur["a"] = m.group(2)
                cur["mode"] = "a"
        elif cur is not None:
            key = "a" if cur.get("mode") == "a" else "q"
            cur[key] += "\n" + line
    return items


ARROW = ('<marker id="{id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
         'markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="{c}"/></marker>')
svg_counter = [0]


def fix_svg(m):
    svg = m.group(0)
    svg_counter[0] += 1
    n = svg_counter[0]
    defs = []

    def tag(el):
        s = el.group(0)
        cls = re.search(r'class="([^"]*)"', s)
        if not cls:
            return s
        words = cls.group(1).split()
        if "ar" not in words and "ar2" not in words:
            return s
        red = "r" in words
        mid = f"m{n}{'r' if red else ''}"
        if mid not in defs:
            defs.append(mid)
        add = f' marker-end="url(#{mid})"'
        if "ar2" in words:
            add += f' marker-start="url(#{mid})"'
        return s[:-2] + add + "/>" if s.endswith("/>") else s[:-1] + add + ">"

    svg = re.sub(r"<(?:line|path|polyline)\b[^>]*>", tag, svg)
    if defs:
        d = "".join(ARROW.format(id=i, c="#e4002b" if i.endswith("r") else "#1b1b1b") for i in defs)
        svg = re.sub(r"(<svg\b[^>]*>)", r"\1<defs>" + d.replace("\\", "\\\\") + "</defs>", svg, count=1)
    if 'role="img"' not in svg:
        svg = svg.replace("<svg", '<svg role="img"', 1)
    return svg


def chapter(num, key, quizzes, toc):
    text = (SRC / f"{key}.md").read_text()
    title = re.match(r"#\s+(.+)", text).group(1).strip()
    body = text.split("\n", 1)[1]
    qblocks = re.findall(r"<quiz>(.*?)</quiz>", body, re.S)
    body = re.sub(r"<quiz>.*?</quiz>", "", body, flags=re.S)
    items = [it for b in qblocks for it in parse_quiz(b)]
    quizzes.append((num, title, items))

    h = md(body)
    h = h.replace("<p>", '<p class="lede">', 1)

    secs = []

    def h2(m):
        secs.append(m.group(1))
        i = len(secs)
        return (f'<h2 id="s{num}-{i}"><span class="sn">{num}.{i}</span> '
                f'<span class="st">{m.group(1)}</span></h2>')

    h = re.sub(r"<h2>(.*?)</h2>", h2, h)
    figs = [0]

    def cap(m):
        figs[0] += 1
        return f'<figcaption><b>Figure {num}.{figs[0]}</b> '

    h = re.sub(r"<figcaption>", cap, h)
    h = re.sub(r"<svg\b.*?</svg>", fix_svg, h, flags=re.S)

    toc.append(("ch", f"ch{num}", f"{num}", title, [(f"s{num}-{i+1}", f"{num}.{i+1}", s) for i, s in enumerate(secs)]))

    q = "".join(f'<li id="q{num}-{i+1}"><span class="qn">{num}.{i+1}</span>{md(it["q"])}</li>' for i, it in enumerate(items))
    quiz = (f'<section class="quiz"><h3>Quick check</h3><ol>{q}</ol>'
            f'<p class="pref">Answers start on page <a href="#ans{num}"></a>.</p></section>') if items else ""
    return (f'<section class="chapter" id="ch{num}"><header class="opener">'
            f'<div class="cnum">{num}</div><h1><span class="kick">Chapter {num}</span>'
            f'<span class="title">{md_inline(title)}</span></h1></header>{h}{quiz}</section>')


def simple(key, cls, idv, toc, kind="fm"):
    text = (SRC / f"{key}.md").read_text()
    title = re.match(r"#\s+(.+)", text).group(1).strip()
    body = md(text.split("\n", 1)[1])
    body = re.sub(r"<svg\b.*?</svg>", fix_svg, body, flags=re.S)
    toc.append((kind, idv, "", title, []))
    return f'<section class="{cls}" id="{idv}"><h1 class="plain"><span class="title">{md_inline(title)}</span></h1>{body}</section>'


def font_css():
    faces = [
        ("Source Serif 4", "fontsource-source-serif-4-5.3.2", "source-serif-4-latin-{w}-{s}.woff2",
         [(400, "normal"), (400, "italic"), (600, "normal"), (600, "italic"), (700, "normal")]),
        ("Archivo", "fontsource-archivo-5.3.1", "archivo-latin-{w}-{s}.woff2", [(500, "normal"), (700, "normal"), (800, "normal")]),
        ("JetBrains Mono", "fontsource-jetbrains-mono-5.3.1", "jetbrains-mono-latin-{w}-{s}.woff2", [(400, "normal"), (700, "normal")]),
    ]
    out = []
    for fam, pkg, pat, variants in faces:
        for w, s in variants:
            data = (VENDOR / pkg / "package" / "files" / pat.format(w=w, s=s)).read_bytes()
            b64 = base64.b64encode(data).decode()
            out.append(f"@font-face{{font-family:'{fam}';font-style:{s};font-weight:{w};font-display:block;"
                       f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return "\n".join(out)


def toc_html(toc):
    rows = []
    for kind, idv, num, title, secs in toc:
        t = md_inline(title)
        if kind == "part":
            rows.append(f'<li class="tp"><a href="#{idv}"><span class="n">Part {num}</span><span class="t">{t}</span><span class="d"></span></a></li>')
        elif kind == "ch":
            rows.append(f'<li class="tc"><a href="#{idv}"><span class="n">{num}</span><span class="t">{t}</span><span class="d"></span></a></li>')
            for sid, sn, st in secs:
                rows.append(f'<li class="ts"><a href="#{sid}"><span class="n">{sn}</span><span class="t">{md_inline(st)}</span><span class="d"></span></a></li>')
        else:
            rows.append(f'<li class="tf"><a href="#{idv}"><span class="n"></span><span class="t">{t}</span><span class="d"></span></a></li>')
    return '<section class="toc" id="contents"><h1 class="plain"><span class="title">Contents</span></h1><ol>' + "".join(rows) + "</ol></section>"


def answers_html(quizzes):
    out = ['<section class="answers" id="answers"><h1 class="plain"><span class="title">Answers to the quick checks</span></h1>',
           '<p class="lede">Try each question before you look. If your answer differs, reread the section; the numbers match the questions at the end of each chapter.</p>']
    for num, title, items in quizzes:
        if not items:
            continue
        li = "".join(f'<li><span class="qn">{num}.{i+1}</span>{md(it["a"])}</li>' for i, it in enumerate(items))
        out.append(f'<div class="ansch" id="ans{num}"><h2 class="ah">Chapter {num} · {md_inline(title)}</h2><ol>{li}</ol></div>')
    out.append("</section>")
    return "".join(out)


def main():
    toc, quizzes, parts_html = [], [], []
    preface = simple("preface", "front prose", "preface", toc)
    ch = 0
    written = 0
    missing = []
    for roman, ptitle, blurb, keys in PARTS:
        pid = f"part{roman}"
        present = [k for k in keys if (SRC / f"{k}.md").exists()]
        if present:
            toc.append(("part", pid, roman, ptitle, []))
        # The part title is a banner at the top of its first chapter's opening page.
        banner = (f'<div class="pbanner" id="{pid}"><span class="pnum">Part {roman}</span>'
                  f'<span class="ptitle">{ptitle}</span><span class="pblurb">{blurb}</span></div>') if present else ""
        for key in keys:
            ch += 1
            if key in present:
                written += 1
                html = chapter(ch, key, quizzes, toc)
                if banner:
                    html = html.replace('<header class="opener">', banner + '<header class="opener">', 1)
                    banner = ""
                parts_html.append(html)
            else:
                missing.append(ch)
    answers = answers_html(quizzes)
    toc.append(("bm", "answers", "", "Answers to the quick checks", []))
    back = [answers]
    for key, idv in (("cheats", "cheats"), ("reading", "reading")):
        if (SRC / f"{key}.md").exists():
            back.append(simple(key, "back prose", idv, toc, "bm"))

    tpl = (ROOT / "template.html").read_text()
    book = (tpl.replace("%%COVER%%", (SRC / "cover.html").read_text())
               .replace("%%TOC%%", toc_html(toc))
               .replace("%%PREFACE%%", preface)
               .replace("%%BODY%%", "".join(parts_html))
               .replace("%%BACK%%", "".join(back))
               .replace("%%BOOKCSS%%", (ROOT / "book.css").read_text())
               .replace("%%FONTS%%", font_css())
               .replace("%%PAGED%%", (VENDOR / "pagedjs-0.4.3/package/dist/paged.polyfill.min.js").read_text()))
    nq = sum(len(i) for _, _, i in quizzes)
    nfig = sum(len(re.findall(r"<b>Figure ", x)) for x in parts_html)
    status = ""
    if missing:
        status = (f"<b>Draft edition.</b> Chapters 1–{written} of {ch} are written; "
                  f"chapters {missing[0]}–{missing[-1]} are still in progress.<br>")
        print(f"draft: missing chapters {missing}", file=sys.stderr)
    book = book.replace("%%STATUS%%", status)
    book = book.replace("%%NCH%%", str(written) if not missing else f"{written} of {ch}").replace("%%NFIG%%", str(nfig)).replace("%%NQ%%", str(nq))
    OUT.write_text(book)
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB), {ch} chapters, {nq} questions, {nfig} figures")


if __name__ == "__main__":
    main()
