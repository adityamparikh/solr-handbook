"""Drawing kit for the handbook's illustrations.

One rule holds the book together: a colour always means the same Lucene
structure. Amber is the term dictionary, blue is postings, green is doc values,
brown is documents and stored fields, purple is vectors. Dark ink is the query and
its result. Red only ever means wasted work, no match or deleted.

Text is written as outlines, so HTML, PDF and EPUB look identical and need no
fonts installed. finish() lints the figure: text that leaves the canvas, leaves
its box, or collides with other text raises instead of rendering.
"""
import math
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE.parent / "chapters" / "figures"

INK, MUTED, LINE, PAPER, WHITE = "#22303C", "#5F6C78", "#C9D1D8", "#FBFAF6", "#FFFFFF"
DICT, POST, DOCV, STORE, VEC = "#AD5208", "#2463A6", "#26784A", "#80603C", "#7346AE"
BAD = "#B93226"
OK = INK  # results and successes: never green, because green is doc values
TINT = {DICT: "#FCE9D6", POST: "#DDEAF7", DOCV: "#DBF0E3", STORE: "#EFE6DA",
        VEC: "#EAE1F6", BAD: "#F9E0DD", MUTED: "#ECEFF1", INK: "#E6EAED"}


class Font:
    def __init__(self, name):
        self.f = TTFont(HERE / "fonts" / name)
        self.cmap, self.gs = self.f.getBestCmap(), self.f.getGlyphSet()
        self.upm = self.f["head"].unitsPerEm
        self.cap = self.f["OS/2"].sCapHeight or 0.7 * self.upm

    def glyphs(self, s):
        missing = [ch for ch in s if ord(ch) not in self.cmap]
        if missing:
            raise ValueError(f"no glyph for {missing} in {s!r}")
        return [self.gs[self.cmap[ord(ch)]] for ch in s]

    def width(self, s, size):
        return sum(g.width for g in self.glyphs(s)) * size / self.upm


FONTS = {(fam, b): Font(f"{file}-latin-{700 if b else 400}-normal.woff2")
         for fam, file in (("sans", "atkinson-hyperlegible"), ("mono", "jetbrains-mono"))
         for b in (False, True)}


def text_width(s, size=16, font="sans", bold=False):
    return FONTS[font, bold].width(s, size)


class Fig:
    def __init__(self, w, h, alt):
        self.w, self.h, self.alt = w, h, alt
        self.items, self.boxes = [], []

    def raw(self, s):
        self.items.append(s)

    # -- text ---------------------------------------------------------------
    def text(self, x, y, s, size=16, font="sans", bold=False, color=INK, anchor="start"):
        """Draw s with its cap-height centred on y. Returns the right edge."""
        f = FONTS[font, bold]
        w, k = f.width(s, size), size / f.upm
        x0 = x - {"start": 0, "middle": w / 2, "end": w}[anchor]
        base, pen, cx = y + f.cap * k / 2, SVGPathPen(f.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), x0
        for g in f.glyphs(s):
            g.draw(TransformPen(pen, (k, 0, 0, -k, cx, base)))
            cx += g.width * k
        self.raw(f'<path fill="{color}" d="{pen.getCommands()}"/>')
        self.boxes.append((x0, y - size * .42, x0 + w, y + size * .42, s))
        return x0 + w

    def lines(self, x, y, ss, size=16, lead=1.35, **kw):
        for i, s in enumerate(ss):
            self.text(x, y + i * size * lead, s, size, **kw)

    # -- shapes -------------------------------------------------------------
    def rect(self, x, y, w, h, fill=WHITE, stroke=LINE, rx=6, sw=1.5, dash=None, op=1):
        for x0, y0, x1, y1, t in self.boxes:
            if fill != "none" and x0 < x + w and x < x1 and y0 < y + h and y < y1:
                raise ValueError(f"a box covers the text {t!r}")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"{d}/>')

    def circle(self, x, y, r, fill=WHITE, stroke=LINE, sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def path(self, d, color=INK, sw=2, fill="none", dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round"{da}/>')

    def line(self, x1, y1, x2, y2, color=LINE, sw=1.5, dash=None):
        self.path(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", color, sw, dash=dash)

    def arrow(self, x1, y1, x2, y2, color=INK, sw=2, bend=0, dash=None):
        """Arrow to (x2, y2); bend bows it sideways by that many units."""
        mx, my, L = (x1 + x2) / 2, (y1 + y2) / 2, math.hypot(x2 - x1, y2 - y1)
        qx, qy = mx - (y2 - y1) / L * bend * 2, my + (x2 - x1) / L * bend * 2
        a, s = math.atan2(y2 - qy, x2 - qx), 9
        self.path(f"M{x1:.1f} {y1:.1f}Q{qx:.1f} {qy:.1f} {x2 - 5 * math.cos(a):.1f} {y2 - 5 * math.sin(a):.1f}", color, sw, dash=dash)
        p = [(x2 - s * math.cos(a + t), y2 - s * math.sin(a + t)) for t in (.45, -.45)]
        self.path(f"M{x2:.1f} {y2:.1f}L{p[0][0]:.1f} {p[0][1]:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}Z", color, 1, fill=color)

    def check(self, x, y, color=OK, s=1):
        self.path(f"M{x - 7 * s} {y}l{5 * s} {6 * s}l{9 * s} {-12 * s}", color, 3)

    def cross(self, x, y, color=BAD, s=1):
        self.path(f"M{x - 6 * s} {y - 6 * s}l{12 * s} {12 * s}m0 {-12 * s}l{-12 * s} {12 * s}", color, 3)

    # -- composites ---------------------------------------------------------
    def box(self, x, y, w, h, s, color=None, size=15, font="mono", bold=False, solid=False,
            align="middle", dash=None, ink=None):
        """Labelled box; raises if the label does not fit."""
        if text_width(s, size, font, bold) > w - 8:
            raise ValueError(f"{s!r} is wider than its box ({w})")
        fill = color if solid else (TINT[color] if color else WHITE)
        self.rect(x, y, w, h, fill, color or LINE, dash=dash)
        tx = x + w / 2 if align == "middle" else x + 10
        self.text(tx, y + h / 2, s, size, font, bold, ink or (WHITE if solid else INK),
                  "middle" if align == "middle" else "start")

    def chip(self, x, y, s, color=None, size=15, h=28, **kw):
        """Box sized to its text, vertically centred on y. Returns the right edge."""
        w = text_width(s, size, kw.get("font", "mono"), kw.get("bold", False)) + 18
        self.box(x, y - h / 2, w, h, s, color, size, **kw)
        return x + w

    def head(self, x, y, s, color=INK, size=16, anchor="start"):
        return self.text(x, y, s, size, bold=True, color=color, anchor=anchor)

    def note(self, x, y, s, size=15, anchor="start", color=MUTED):
        return self.text(x, y, s, size, color=color, anchor=anchor)

    def card(self, x, y, w, h, title=None, lines=(), color=None, size=15, solid=False, dash=None, tsize=16, align="start", lead=20, font="sans"):
        """Panel with a bold title and short lines; raises if any of it does not fit."""
        fill = color if solid else (TINT[color] if color else WHITE)
        self.rect(x, y, w, h, fill, color or LINE, 8, 2 if color else 1.5, dash)
        ink = WHITE if solid else INK
        rows = ([(title, tsize, True, "sans")] if title else []) + [(ln, size, False, font) for ln in lines]
        if (len(rows) - 1) * lead + 22 > h:
            raise ValueError(f"card {title!r} is too short for {len(rows)} lines")
        ty = y + h / 2 - (len(rows) - 1) * lead / 2
        for s, sz, b, fnt in rows:
            if text_width(s, sz, fnt, b) > w - 14:
                raise ValueError(f"{s!r} is wider than its card ({w})")
            self.text(x + w / 2 if align == "middle" else x + 12, ty, s, sz, fnt, b, ink, "middle" if align == "middle" else "start")
            ty += lead

    def seq(self, actors, msgs, top=30, step=40, hw=70):
        """Sequence diagram. actors: [(x, label)]; msgs: (from, to, text[, colour[, dash]])
        with to=None for a note on the actor's own lane."""
        end = top + 34 + step * len(msgs) + 4
        for x, label in actors:
            self.line(x, top + 17, x, end, LINE, 2)
            self.box(x - hw, top - 17, hw * 2, 34, label, INK, 15, "sans", True, solid=True)
        for i, m in enumerate(msgs):
            a, b, t = m[:3]
            c = m[3] if len(m) > 3 else INK
            y = top + 34 + step * (i + 1) - 10
            x1 = actors[a][0]
            if b is None:
                w = text_width(t, 15) + 22
                self.rect(x1 - w / 2, y - 24, w, 28, TINT.get(c, WHITE), c)
                self.text(x1, y - 10, t, 15, anchor="middle")
                continue
            x2 = actors[b][0]
            w = text_width(t, 15)
            mid = (x1 + x2) / 2
            self.rect(mid - w / 2 - 4, y - 23, w + 8, 19, PAPER, "none", 0)
            self.text(mid, y - 13, t, 15, anchor="middle")
            d = 1 if x2 > x1 else -1
            self.arrow(x1 + 2 * d, y + 2, x2 - 2 * d, y + 2, c, 2, dash=m[4] if len(m) > 4 else None)
        return end

    def ladder(self, qs, final, y0=44, step=86, qw=400):
        """Decision ladder: qs = [(question, answer lines)], final = (title, line)."""
        for i, (q, a) in enumerate(qs):
            y = y0 + i * step
            self.card(30, y - 27, qw, 54, None, q if isinstance(q, list) else [q], None, 16, align="middle")
            self.arrow(qw + 34, y, qw + 106, y, OK, 2.5)
            self.text(qw + 68, y - 14, "yes", 15, bold=True, anchor="middle")
            self.card(qw + 112, y - 27, 770 - qw - 112, 54, a[0], a[1:], INK, 15, align="middle")
            self.arrow(30 + qw / 2, y + 29, 30 + qw / 2, y + step - 30, MUTED, 2.5)
            self.text(46 + qw / 2, y + step / 2, "no", 15, bold=True, color=MUTED)
        y = y0 + len(qs) * step
        self.card(30, y - 27, 740, 56, final[0], final[1:], INK, 15, solid=True, tsize=17, align="middle", lead=23)

    # -- output -------------------------------------------------------------
    def svg(self):
        for x0, y0, x1, y1, s in self.boxes:
            if x0 < 8 or y0 < 4 or x1 > self.w - 8 or y1 > self.h - 4:
                raise ValueError(f"{s!r} leaves the canvas ({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f})")
        for i, a in enumerate(self.boxes):
            for b in self.boxes[:i]:
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    raise ValueError(f"text collides: {a[4]!r} and {b[4]!r}")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img"><title>{escape(self.alt)}</title>'
                f'<rect width="{self.w}" height="{self.h}" rx="12" fill="{PAPER}"/>'
                + "\n".join(self.items) + "</svg>\n")


REGISTRY = []


def figure(folder, name, w, h, alt):
    """Decorator: register draw(f) as chapters/figures/<folder>/<name>.svg (+ .pdf)."""
    def deco(fn):
        REGISTRY.append((folder, name, w, h, alt, fn))
        return fn
    return deco


def render(only=None):
    failed = 0
    for folder, name, w, h, alt, fn in REGISTRY:
        if only and name not in only:
            continue
        f = Fig(w, h, alt)
        try:
            fn(f)
            svg = f.svg()
        except ValueError as e:
            failed += 1
            print(f"FAIL {name}: {e}")
            continue
        out = OUT / folder / f"{name}.svg"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(svg)
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", out.with_suffix(".pdf"), out], check=True)
    print(f"{len(REGISTRY)} registered, {failed} failed")
    return failed
