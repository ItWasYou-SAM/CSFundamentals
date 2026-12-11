"""Tiny hand-drawn (Excalidraw-like) SVG toolkit.

Every shape is drawn twice with a little deterministic jitter so lines look
sketched. Colours come from page CSS classes, so diagrams follow light/dark.
"""
import math
import random
from html import escape

CHAR_W = {"hd": 7.6, "mono": 7.2}  # rough width per char at 13px


class Sketch:
    def __init__(self, name, w, h, label, seed=7):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.r = random.Random(seed)
        self.items, self.defs = [], []

    # ---------- primitives ----------
    def j(self, a=1.1):
        return self.r.uniform(-a, a)

    def _line_d(self, x1, y1, x2, y2):
        L = math.hypot(x2 - x1, y2 - y1) or 1
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        b = self.r.uniform(-1, 1) * min(L * 0.012, 2.6)
        mx, my = (x1 + x2) / 2 + nx * b, (y1 + y2) / 2 + ny * b
        return (f"M{x1 + self.j():.1f} {y1 + self.j():.1f} "
                f"Q{mx:.1f} {my:.1f} {x2 + self.j():.1f} {y2 + self.j():.1f}")

    def path(self, d, cls="s-ink", w=1.7, fill="none", extra=""):
        f = f' class="{cls}"' if fill == "none" else f' class="{cls} {fill}"'
        nofill = ' fill="none"' if fill == "none" else ""
        self.items.append(
            f'<path d="{d}"{f}{nofill} stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')

    def line(self, x1, y1, x2, y2, cls="s-ink", w=1.7, dashed=False, double=True):
        extra = ' stroke-dasharray="6 6"' if dashed else ""
        self.path(self._line_d(x1, y1, x2, y2), cls, w, extra=extra)
        if double and not dashed:
            self.path(self._line_d(x1, y1, x2, y2), cls, w * 0.55)

    def _rrect_d(self, x, y, w, h, r):
        r = min(r, w / 2, h / 2)
        j = self.j
        return (f"M{x + r + j():.1f} {y + j():.1f} L{x + w - r + j():.1f} {y + j():.1f} "
                f"Q{x + w:.1f} {y:.1f} {x + w + j():.1f} {y + r + j():.1f} "
                f"L{x + w + j():.1f} {y + h - r + j():.1f} "
                f"Q{x + w:.1f} {y + h:.1f} {x + w - r + j():.1f} {y + h + j():.1f} "
                f"L{x + r + j():.1f} {y + h + j():.1f} "
                f"Q{x:.1f} {y + h:.1f} {x + j():.1f} {y + h - r + j():.1f} "
                f"L{x + j():.1f} {y + r + j():.1f} Q{x:.1f} {y:.1f} {x + r + j():.1f} {y + j():.1f}")

    def rect(self, x, y, w, h, fill=None, cls="s-ink", r=10, sw=1.7, dashed=False, ghost=False):
        extra = ' stroke-dasharray="7 6"' if dashed else ""
        if ghost:
            extra += ' opacity="0.45"'
        self.path(self._rrect_d(x, y, w, h, r), cls, sw, fill=f"f-{fill}" if fill else "none", extra=extra)
        if not dashed:
            self.path(self._rrect_d(x, y, w, h, r), cls, sw * 0.5, extra=extra)

    def ellipse(self, cx, cy, rx, ry, fill=None, cls="s-ink", sw=1.7, clip=None):
        k = 0.5523
        def d():
            j = self.j
            a, b = rx + j(1.5), ry + j(1.5)
            return (f"M{cx + a:.1f} {cy:.1f} "
                    f"C{cx + a:.1f} {cy + b * k:.1f} {cx + a * k:.1f} {cy + b:.1f} {cx + j():.1f} {cy + b:.1f} "
                    f"C{cx - a * k:.1f} {cy + b:.1f} {cx - a:.1f} {cy + b * k:.1f} {cx - a:.1f} {cy + j():.1f} "
                    f"C{cx - a:.1f} {cy - b * k:.1f} {cx - a * k:.1f} {cy - b:.1f} {cx + j():.1f} {cy - b:.1f} "
                    f"C{cx + a * k:.1f} {cy - b:.1f} {cx + a + j():.1f} {cy - b * k:.1f} {cx + a + 2:.1f} {cy + 3:.1f}")
        extra = f' clip-path="url(#{clip})"' if clip else ""
        self.path(d(), cls, sw, fill=f"f-{fill}" if fill else "none", extra=extra)
        if not clip:
            self.path(d(), cls, sw * 0.5)

    def diamond(self, cx, cy, w, h, label, fill="yellow", size=14):
        pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
        d = "M" + " L".join(f"{x + self.j():.1f} {y + self.j():.1f}" for x, y in pts) + " Z"
        self.path(d, "s-ink", 1.7, fill=f"f-{fill}")
        d2 = "M" + " L".join(f"{x + self.j():.1f} {y + self.j():.1f}" for x, y in pts) + " Z"
        self.path(d2, "s-ink", 0.9)
        self.text(cx, cy, label, size=size)
        return dict(cx=cx, cy=cy, w=w, h=h, l=cx - w / 2, r=cx + w / 2, t=cy - h / 2, b=cy + h / 2)

    def text(self, x, y, s, size=15, anchor="middle", cls="hd", color="tx", weight=None, rotate=None):
        lines = s.split("\n")
        y0 = y - (len(lines) - 1) * size * 0.62
        wt = f' font-weight="{weight}"' if weight else ""
        rot = f' transform="rotate({rotate} {x} {y})"' if rotate else ""
        spans = "".join(
            f'<tspan x="{x}" y="{y0 + i * size * 1.24:.1f}">{escape(t)}</tspan>' for i, t in enumerate(lines))
        self.items.append(
            f'<text class="{cls} {color}" font-size="{size}" text-anchor="{anchor}" '
            f'dominant-baseline="central"{wt}{rot}>{spans}</text>')

    # ---------- composites ----------
    def box(self, x, y, w, h, label, fill="blue", sub=None, size=16, r=10, dashed=False):
        self.rect(x, y, w, h, fill=fill, r=r, dashed=dashed)
        if sub:
            self.text(x + w / 2, y + h / 2 - 10, label, size=size, weight=600)
            self.text(x + w / 2, y + h / 2 + 14, sub, size=11.5, cls="mono", color="tx2")
        else:
            self.text(x + w / 2, y + h / 2, label, size=size, weight=600)
        return dict(x=x, y=y, w=w, h=h, cx=x + w / 2, cy=y + h / 2, l=x, r=x + w, t=y, b=y + h)

    def label_at(self, x, y, s, size=13, cls="hd"):
        lines = s.split("\n")
        width = max(len(t) for t in lines) * CHAR_W[cls] * size / 13 + 10
        height = size * 1.3 * len(lines) + 4
        self.items.append(
            f'<rect x="{x - width / 2:.1f}" y="{y - height / 2:.1f}" width="{width:.1f}" '
            f'height="{height:.1f}" rx="4" class="f-bg"/>')
        self.text(x, y, s, size=size, cls=cls, color="tx2" if cls == "hd" else "tx")

    def arrow(self, pts, label=None, pos=0.5, dx=0, dy=0, cls="s-ink", dashed=False,
              lsize=13, lcls="hd", head=True, both=False):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.line(x1, y1, x2, y2, cls=cls, w=1.7, dashed=dashed)
        if head:
            self._head(pts[-2], pts[-1], cls)
        if both:
            self._head(pts[1], pts[0], cls)
        if label:
            # point at fraction `pos` of total length
            segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
            target, acc = sum(segs) * pos, 0
            for (a, b), L in zip(zip(pts, pts[1:]), segs):
                if acc + L >= target:
                    t = (target - acc) / (L or 1)
                    lx, ly = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                    break
                acc += L
            self.label_at(lx + dx, ly + dy, label, size=lsize, cls=lcls)

    def _head(self, p1, p2, cls):
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        for s in (-1, 1):
            a = ang + math.pi + s * 0.45
            self.line(p2[0], p2[1], p2[0] + 13 * math.cos(a), p2[1] + 13 * math.sin(a), cls=cls, w=1.7)

    def cell(self, x, y, w, h, val, fill=None, size=14, cls="mono", ghost=False, dashed=False, bold=False):
        self.rect(x, y, w, h, fill=fill, r=3, sw=1.3, ghost=ghost, dashed=dashed)
        if val != "":
            self.text(x + w / 2, y + h / 2, str(val), size=size, cls=cls,
                      color="tx2" if ghost else "tx", weight=700 if bold else None)

    def table(self, x, y, widths, rows, h=30, header=True, fills=None, size=13):
        """rows: list of lists. fills: dict (r,c)->fill or r->fill"""
        fills = fills or {}
        cy = y
        for ri, row in enumerate(rows):
            cx = x
            for ci, (wd, v) in enumerate(zip(widths, row)):
                f = fills.get((ri, ci), fills.get(ri))
                if header and ri == 0 and f is None:
                    f = "gray"
                self.cell(cx, cy, wd, h, v, fill=f, size=size,
                          cls="hd" if (header and ri == 0) else "mono", bold=header and ri == 0)
                cx += wd
            cy += h
        return dict(x=x, y=y, w=sum(widths), h=h * len(rows), r=x + sum(widths), b=y + h * len(rows))

    def raw(self, s):
        self.items.append(s)

    def svg(self):
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg class="sk" viewBox="0 0 {self.w} {self.h}" role="img" '
                f'aria-label="{escape(self.label)}" xmlns="http://www.w3.org/2000/svg">'
                f'{defs}{"".join(self.items)}</svg>')
