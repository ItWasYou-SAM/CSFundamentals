"""Hand-drawn illustrations for the CS Fundamentals home page (same toolkit as the playbooks)."""
import math

from sketch import Sketch

SUBJECTS = [
    # key, label (map), live?
    ("dsv", "Data Science &\nVisualization", True),
    ("dsa", "Data Structures\n& Algorithms", False),
    ("os", "Operating\nSystems", False),
    ("dbms", "DBMS", False),
    ("cn", "Computer\nNetworks", False),
    ("oop", "OOP", False),
    ("toc", "Theory of\nComputation", False),
    ("coa", "Computer\nArchitecture", False),
]


def concept_map():
    s = Sketch("map", 600, 520, "A hand-drawn map of CS Fundamentals: a central node connected to eight "
               "subjects. Data Science and Visualization is live; the other seven are planned.", seed=21)
    cx, cy = 300, 260
    n = len(SUBJECTS)
    pos = []
    for i in range(n):
        a = -math.pi / 2 + i * 2 * math.pi / n
        pos.append((cx + 215 * math.cos(a), cy + 190 * math.sin(a)))
    for (key, label, live), (x, y) in zip(SUBJECTS, pos):
        dx, dy = x - cx, y - cy
        L = math.hypot(dx, dy)
        sx, sy = cx + dx / L * 78, cy + dy / L * 46
        ex, ey = x - dx / L * 66, y - dy / L * 34
        if live:
            s.arrow([(sx, sy), (ex, ey)], None, cls="s-accent")
        else:
            s.line(sx, sy, ex, ey, cls="s-muted", w=1.3, dashed=True)
    s.box(cx - 92, cy - 34, 184, 68, "CS Fundamentals", fill="yellow", size=19)
    for (key, label, live), (x, y) in zip(SUBJECTS, pos):
        w, h = 132, 62
        if live:
            s.box(x - w / 2, y - h / 2, w, h, label, fill="violet", size=14)
            s.raw(f'<g transform="rotate(-8 {x + 52} {y - 40})">')
            s.rect(x + 22, y - 54, 62, 26, fill="green", r=6, sw=1.4)
            s.text(x + 53, y - 41, "live", size=14, weight=700)
            s.raw("</g>")
        else:
            s.rect(x - w / 2, y - h / 2, w, h, fill="bg", r=10, dashed=True, cls="s-muted")
            s.text(x, y, label, size=13.5, color="tx2")
    return s.svg()


def icon(key):
    s = Sketch(f"icon-{key}", 160, 100, f"{key} icon", seed=len(key) * 7 + 3)
    if key == "dsv":
        s.line(20, 86, 140, 86, w=1.5)
        for i, h in enumerate([26, 44, 34, 60, 52]):
            s.rect(30 + i * 22, 86 - h, 16, h, fill="violet", r=2, sw=1.2)
        pts = [(38, 54), (60, 38), (82, 46), (104, 20), (126, 28)]
        for p, q in zip(pts, pts[1:]):
            s.line(*p, *q, cls="s-accent", w=2.2)
    elif key == "dsa":
        nodes = {"a": (80, 18), "b": (48, 50), "c": (112, 50), "d": (30, 82), "e": (64, 82), "f": (128, 82)}
        for u, v in [("a", "b"), ("a", "c"), ("b", "d"), ("b", "e"), ("c", "f")]:
            s.line(*nodes[u], *nodes[v], w=1.4)
        for k, (x, y) in nodes.items():
            s.ellipse(x, y, 12, 12, fill="green" if k == "a" else "bg", sw=1.4)
    elif key == "os":
        for i, (t, f) in enumerate([("apps", "blue"), ("kernel", "yellow"), ("hardware", "gray")]):
            s.rect(30, 10 + i * 28, 100, 24, fill=f, r=5, sw=1.3)
            s.text(80, 22 + i * 28, t, size=12, cls="mono")
    elif key == "dbms":
        s.rect(46, 26, 68, 56, fill="orange", r=2, sw=0)
        s.line(46, 26, 46, 82, w=1.5)
        s.line(114, 26, 114, 82, w=1.5)
        s.ellipse(80, 82, 34, 10, sw=1.4)
        s.ellipse(80, 54, 34, 10, sw=1.0)
        s.ellipse(80, 26, 34, 10, fill="orange", sw=1.5)
    elif key == "cn":
        nodes = [(30, 30), (80, 16), (130, 34), (52, 80), (112, 80), (80, 52)]
        for i, j in [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 3), (2, 4), (0, 1)]:
            s.line(*nodes[i], *nodes[j], w=1.3)
        for i, (x, y) in enumerate(nodes):
            s.ellipse(x, y, 9, 9, fill="blue" if i == 5 else "bg", sw=1.3)
    elif key == "oop":
        s.rect(45, 8, 70, 86, fill="bg", r=4, sw=1.4)
        s.rect(45, 8, 70, 24, fill="red", r=4, sw=1.4)
        s.text(80, 20, "Order", size=12, weight=700)
        s.line(45, 60, 115, 60, w=1.2)
        s.text(80, 46, "- total", size=11, cls="mono")
        s.text(80, 76, "+ pay()", size=11, cls="mono")
    elif key == "toc":
        s.ellipse(48, 52, 20, 20, fill="bg", sw=1.4)
        s.ellipse(116, 52, 20, 20, fill="yellow", sw=1.4)
        s.ellipse(116, 52, 14, 14, sw=1.1)
        s.text(48, 52, "q0", size=12, cls="mono")
        s.text(116, 52, "q1", size=12, cls="mono")
        s.arrow([(70, 46), (94, 46)], None)
        s.arrow([(94, 60), (70, 60)], None, cls="s-muted")
        s.arrow([(6, 52), (26, 52)], None)
    elif key == "coa":
        s.rect(52, 22, 56, 56, fill="gray", r=4, sw=1.5)
        s.rect(64, 34, 32, 32, fill="blue", r=2, sw=1.2)
        for i in range(4):
            y = 30 + i * 13
            s.line(38, y, 52, y, w=1.3, double=False)
            s.line(108, y, 122, y, w=1.3, double=False)
            x = 60 + i * 13
            s.line(x, 8, x, 22, w=1.3, double=False)
            s.line(x, 78, x, 92, w=1.3, double=False)
    return s.svg()


def how_it_works():
    s = Sketch("how", 980, 190, "How every playbook is built: an idea in plain words, a hand-drawn sketch of "
               "the mechanism, runnable code, its real output, then practice and viva questions.", seed=5)
    steps = [("Idea", "plain-words concept", "yellow"), ("Sketch", "diagram · flowchart", "blue"),
             ("Code", "copy-ready Python", "green"), ("Output", "really executed", "violet"),
             ("Practice", "lab tasks · viva", "orange")]
    xs = [20, 215, 410, 605, 800]
    bs = [s.box(x, 50, 160, 80, t, fill=f, sub=sub, size=18) for x, (t, sub, f) in zip(xs, steps)]
    for a, b in zip(bs, bs[1:]):
        s.arrow([(a["r"] + 5, a["cy"]), (b["l"] - 5, b["cy"])])
    s.arrow([(bs[3]["cx"], bs[3]["b"] + 6), (bs[3]["cx"], 168), (bs[2]["cx"], 168), (bs[2]["cx"], bs[2]["b"] + 6)],
            "rebuilt on every change", pos=0.5, dashed=True, cls="s-muted")
    s.text(490, 22, "the same five blocks, for every concept", size=14, color="tx2")
    return s.svg()


ART = {"concept_map": concept_map, "how_it_works": how_it_works}
ART.update({f"icon_{k}": (lambda k=k: icon(k)) for k, _, _ in SUBJECTS})
