"""Build the CS Fundamentals static site.

    python3 tools/build.py [--playbook ../dsv-playbook/site] [--github URL]

Renders index.html from src/home.html (hand-drawn art from tools/art.py) and copies the
Data Science & Visualization playbook into /data-science-visualization/ as a standalone page.
The output is plain static files, deployed as-is (no build step on Vercel).
"""
import argparse
import html
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from art import ART  # noqa: E402

DSV_DIR = "data-science-visualization"

PLANNED = [
    ("dsa", "Data Structures &amp; Algorithms", "Arrays to graphs, complexity, sorting and searching, with every algorithm traced step by step.", "Big-O · trees · graphs · DP"),
    ("os", "Operating Systems", "Processes, scheduling, synchronisation, memory and file systems, drawn as timelines and state machines.", "scheduling · deadlock · paging"),
    ("dbms", "Database Management Systems", "ER models, normalisation, SQL and transactions, run against a real SQLite database.", "ER · SQL · normal forms · ACID"),
    ("cn", "Computer Networks", "Layers, addressing, routing and TCP, traced one packet at a time.", "OSI · subnetting · TCP/IP"),
    ("oop", "Object-Oriented Programming", "Classes, inheritance, polymorphism and design principles, with runnable examples.", "classes · inheritance · SOLID"),
    ("toc", "Theory of Computation", "Automata, grammars and Turing machines, with every machine drawn and simulated.", "DFA · NFA · CFG · Turing"),
    ("coa", "Computer Organization &amp; Architecture", "Number systems, datapaths, pipelining and the memory hierarchy, built up from logic gates.", "ALU · pipelining · cache"),
]

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<path d="M33 4C49 3 61 15 60 32C59 48 47 61 31 60C15 59 3 47 4 31C5 16 17 5 33 4Z" fill="#ffec99" stroke="#1e1e1e" stroke-width="4" stroke-linejoin="round"/>
<text x="32" y="42" text-anchor="middle" font-family="Comic Sans MS, Segoe Print, cursive" font-size="26" font-weight="700" fill="#1e1e1e">CS</text>
</svg>
"""

CRUMB = """<style>
.cs-crumb{max-width:1240px;margin:0 auto;padding-top:18px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;font:600 14px var(--font-hand);color:var(--muted)}
.cs-crumb a{color:var(--ink);text-decoration:none;border:1.5px solid var(--line);border-radius:var(--wobble);padding:4px 12px;background:var(--bg)}
.cs-crumb a:hover{border-color:var(--ink)}
</style>
"""


def planned_card(key, title, blurb, topics):
    return f"""        <article class="card planned">
          <span class="stamp">planned</span>
          <div class="card-art">{ART['icon_' + key]()}</div>
          <h3>{title}</h3>
          <p>{blurb}</p>
          <p class="topics">{topics}</p>
        </article>"""


def build_playbook(src_dir):
    page = open(os.path.join(src_dir, "index.html"), encoding="utf-8").read()
    page = page.replace("<title>DSV Playbook</title>\n", "")
    page = page.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    page = page.replace('src="img/', f'src="/{DSV_DIR}/img/')
    crumb = ('<nav class="cs-crumb" aria-label="Breadcrumb"><a href="/">← CS Fundamentals</a>'
             '<span aria-hidden="true">/</span><span>Data Science &amp; Visualization</span></nav>\n')
    assert '<div class="layout">' in page
    page = page.replace('<div class="layout">', crumb + '<div class="layout">', 1)
    doc = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
           '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
           '<title>Data Science &amp; Visualization Playbook · CS Fundamentals</title>\n'
           '<meta name="description" content="Every BCSE1563 Data Science and Visualization topic, explained, '
           'sketched and run in Python with real outputs.">\n'
           '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n' + CRUMB +
           '</head>\n<body>\n' + page + '\n</body>\n</html>\n')
    out = os.path.join(ROOT, DSV_DIR)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(doc)
    shutil.copytree(os.path.join(src_dir, "img"), os.path.join(out, "img"))
    stats = {
        "n_topics": len(re.findall(r'<section class="topic" id="s\d+"', page)),
        "n_diagrams": page.count('<svg class="sk"'),
        "n_cells": page.count('<div class="cell"'),
        "n_charts": len(os.listdir(os.path.join(src_dir, "img"))),
    }
    peek = re.search(r'<svg class="sk"[^>]*aria-label="groupby works in three steps.*?</svg>', page, re.S)
    return stats, peek.group(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--playbook", default=os.path.join(os.path.dirname(ROOT), "dsv-playbook", "site"))
    ap.add_argument("--github", default="https://github.com/")
    args = ap.parse_args()

    if os.path.exists(os.path.join(args.playbook, "index.html")):
        stats, peek = build_playbook(args.playbook)
    else:  # rebuild home only, reading the committed playbook copy
        existing = open(os.path.join(ROOT, DSV_DIR, "index.html"), encoding="utf-8").read()
        stats = {"n_topics": len(re.findall(r'<section class="topic" id="s\d+"', existing)),
                 "n_diagrams": existing.count('<svg class="sk"'), "n_cells": existing.count('<div class="cell"'),
                 "n_charts": len(os.listdir(os.path.join(ROOT, DSV_DIR, "img")))}
        peek = re.search(r'<svg class="sk"[^>]*aria-label="groupby works in three steps.*?</svg>', existing, re.S).group(0)

    home = open(os.path.join(ROOT, "src", "home.html"), encoding="utf-8").read()
    home = re.sub(r"\{\{svg:(\w+)\}\}", lambda m: ART[m.group(1)](), home)
    home = home.replace("{{planned_cards}}", "\n".join(planned_card(*p) for p in PLANNED))
    home = home.replace("{{peek_svg}}", peek)
    home = home.replace("{{github}}", html.escape(args.github))
    for k, v in stats.items():
        home = home.replace("{{" + k + "}}", str(v))
    left = re.findall(r"\{\{[^}]+\}\}", home)
    if left:
        raise SystemExit(f"unresolved markers: {left}")
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(home)
    open(os.path.join(ROOT, "favicon.svg"), "w", encoding="utf-8").write(FAVICON)
    print("built index.html and", DSV_DIR, stats)


if __name__ == "__main__":
    main()
