"""Chapter 5 figures."""
import math

from kit import BAD, DOCV, INK, LINE, MUTED, POST, STORE, TINT, WHITE, figure

fig = lambda name, h, alt, w=800: figure("05-relevance", name, w, h, alt)  # noqa: E731


@fig("relevance-loop", 440, "The relevance loop: a query is retrieved, reranked and shown. Clicks are logged and aggregated. The totals boost the next retrieval, and judgments train and check the reranker.")
def _(f):
    f.head(20, 26, "Every search, in milliseconds")
    top = [("Retrieve", ["BM25 or hybrid", "top 500"], POST), ("Rerank", ["learned model", "top 50"], INK), ("Results page", ["what the user", "sees"], None)]
    for i, (t, ls, c) in enumerate(top):
        f.card(40 + i * 270, 44, 180, 82, t, ls, c, align="middle")
        if i:
            f.arrow(224 + (i - 1) * 270, 85, 304 + (i - 1) * 270, 85, INK, 3)
    f.head(430, 190, "Later, in batch jobs")
    f.card(580, 224, 180, 82, "Log clicks", ["shows_signals"], STORE, align="middle")
    f.card(310, 224, 180, 82, "Add them up", ["hourly job"], STORE, align="middle")
    f.card(40, 224, 180, 82, "Boost", ["popular for this", "exact query"], DOCV, align="middle")
    f.arrow(670, 130, 670, 220, INK, 3)
    f.text(682, 166, "clicks", 15)
    f.arrow(576, 265, 496, 265, INK, 3)
    f.arrow(306, 265, 226, 265, INK, 3)
    f.arrow(130, 220, 130, 130, INK, 3)
    f.text(142, 166, "better ranking", 15)
    f.card(310, 344, 180, 72, "Judge and train", ["NDCG in CI"], INK, align="middle")
    f.path("M670 310C670 372 620 380 500 380", INK, 3)
    f.arrow(506, 380, 494, 380, INK, 3)
    f.path("M306 380C262 380 262 300 262 240C262 170 330 170 380 136", INK, 3, dash="7 6")
    f.arrow(376, 139, 384, 131, INK, 3)
    f.note(20, 362, "The dashed line is the", color=MUTED)
    f.note(20, 384, "slow loop: it updates", color=MUTED)
    f.note(20, 406, "the model itself.", color=MUTED)


def dcg(g):
    return sum((2 ** x - 1) / math.log2(i + 2) for i, x in enumerate(g))


@fig("ndcg", 370, "NDCG compares your order of results with the ideal order. Higher places count more, so putting a poor result first costs the most.")
def _(f):
    mine, best = [1, 3, 0, 2], [3, 2, 1, 0]
    names = {3: "Stranger Things", 2: "Black Mirror", 1: "Westworld", 0: "Bridgerton"}
    f.note(20, 28, "Grades for the query \"stranger things\", from 0 (wrong) to 3 (perfect)", color=INK)
    f.head(20, 62, "Rank and weight")
    f.head(170, 62, "Your order")
    f.head(480, 62, "Ideal order")
    for i in range(4):
        y = 98 + i * 44
        w = 1 / math.log2(i + 2)
        f.text(20, y, str(i + 1), 16, "mono", True)
        f.rect(42, y - 12, w * 60, 24, INK, INK, 3)
        f.text(48 + w * 60, y, f"{w:.2f}", 15, "mono", color=MUTED)
        for x, g in ((170, mine[i]), (480, best[i])):
            ok = mine[i] == best[i] or x == 480
            f.box(x, y - 16, 150, 32, names[g], STORE, 15, "sans")
            f.box(x + 156, y - 16, 30, 32, str(g), None, 15, bold=True)
            f.text(x + 198, y, f"+{(2 ** g - 1) * w:.2f}", 15, "mono", color=INK if ok else BAD)
    a, b = dcg(mine), dcg(best)
    f.line(20, 274, 780, 274)
    f.text(170, 296, f"DCG {a:.2f}", 16, "mono", True)
    f.text(480, 296, f"DCG {b:.2f}", 16, "mono", True)
    f.text(20, 336, f"NDCG = {a:.2f} / {b:.2f} = {a / b:.2f}", 18, "mono", True)
    f.note(330, 336, "1.00 is perfect. Swapping ranks 1 and 2 alone would fix most of it.", 14.5, color=INK)


@fig("signals-rollup", 330, "Raw clicks are grouped by query and show, counted, then scaled so the most-clicked show for each query gets weight one.")
def _(f):
    f.head(20, 30, "Raw clicks")
    f.head(300, 30, "Count each pair")
    f.head(580, 30, "Scale to 0 to 1")
    raw = [("stranger things", "ST-001"), ("stranger things", "ST-001"), ("stranger things", "BM-001"), ("the office", "TO-001"), ("stranger things", "ST-001")]
    for i, (q, d) in enumerate(raw):
        y = 66 + i * 34
        f.rect(20, y - 14, 220, 28, WHITE, LINE, 5)
        f.text(30, y, q, 14)
        f.text(230, y, d, 14, "mono", True, anchor="end")
    f.note(20, 240, "... thousands more")
    agg = [("stranger things", "ST-001", 940), ("stranger things", "BM-001", 62), ("the office", "TO-001", 510)]
    mx = {"stranger things": 940, "the office": 510}
    f.arrow(246, 134, 292, 134, INK, 3)
    f.arrow(524, 134, 572, 134, INK, 3)
    for i, (q, d, n) in enumerate(agg):
        y = 78 + i * 54
        f.rect(300, y - 22, 218, 44, TINT[STORE], STORE, 6)
        f.text(310, y - 8, q, 14)
        f.text(310, y + 10, d, 14, "mono", True)
        f.text(508, y, str(n), 17, "mono", True, anchor="end")
        w = math.log1p(n) / math.log1p(mx[q])
        f.rect(580, y - 13, w * 130, 26, DOCV, DOCV, 3)
        f.text(588 + w * 130, y, f"{w:.2f}", 16, "mono", True)
    f.note(20, 278, "Black Mirror has 62 clicks against 940 but keeps a weight of 0.61, because the scale is logarithmic. That stops", color=INK)
    f.note(20, 300, "one runaway hit from flattening everything else.", color=INK)


@fig("signals-boost", 340, "Text scores alone put Black Mirror first. Multiplying each score by one plus its click weight moves Stranger Things to the top and leaves unclicked shows unchanged.")
def _(f):
    rows = [("Black Mirror", 9.4, .15), ("Stranger Things", 8.9, 1.0), ("Westworld", 7.0, 0)]
    f.head(20, 30, "Text score")
    f.head(290, 30, "x (1 + weight)")
    f.head(500, 30, "Final order")
    fin = sorted(rows, key=lambda r: -r[1] * (1 + r[2]))
    for i, (n, s, w) in enumerate(rows):
        y = 74 + i * 58
        f.text(20, y - 15, n, 15, bold=True)
        f.rect(20, y - 3, s * 18, 22, POST, POST, 3)
        f.text(28 + s * 18, y + 8, f"{s:.1f}", 15, "mono")
        f.box(290, y - 16, 110, 34, f"x {1 + w:.2f}", DOCV if w else None, 16, bold=bool(w), solid=w == 1)
        n2, s2, w2 = fin[i]
        t = s2 * (1 + w2)
        f.text(500, y - 15, n2, 15, bold=True)
        f.rect(500, y - 3, t * 12, 22, INK, INK, 3)
        f.text(508 + t * 12, y + 8, f"{t:.1f}", 15, "mono", True)
    f.arrow(420, 130, 484, 130, INK, 3)
    f.head(20, 262, "Why the 1 matters", BAD)
    f.note(20, 288, "The boost multiplies. Without the 1, every show that nobody has clicked yet is multiplied by zero, and", color=INK)
    f.note(20, 310, "new releases vanish from the results. (Scores are illustrative.)", color=INK)


@fig("ltr-rerank", 350, "BM25 picks 200 candidates cheaply. The model scores only those using five features and their weights, and the best 20 are shown.")
def _(f):
    for x, w, h, n, t, c in ((20, 120, 180, "50M", "all shows", None), (190, 110, 120, "200", "BM25 picks", POST), (620, 100, 70, "20", "shown", INK)):
        f.rect(x, 130 - h / 2, w, h, TINT[c] if c else WHITE, c or LINE, 8, 2)
        f.text(x + w / 2, 120, n, 20, "mono", True, anchor="middle")
        f.text(x + w / 2, 146, t, 15, anchor="middle")
    f.arrow(146, 130, 184, 130, INK, 3)
    f.arrow(306, 130, 344, 130, INK, 3)
    f.arrow(576, 130, 614, 130, INK, 3)
    f.rect(350, 26, 220, 212, WHITE, INK, 10, 2)
    f.head(364, 48, "The model scores each")
    for i, (n, w) in enumerate([("originalScore", .5), ("titleMatch", 1.2), ("popularity", .3), ("rating", .4), ("isOngoing", 1.0)]):
        y = 80 + i * 32
        f.text(364, y, n, 14, "mono")
        f.rect(486, y - 9, w * 36, 18, INK, INK, 2)
        f.text(490 + w * 36, y, f"{w}", 14, "mono")
    f.note(20, 274, "The model is far too slow for 50 million shows and quick enough for 200. The catch is that it can only", color=INK)
    f.note(20, 296, "reorder what BM25 found: a great show that missed the first 200 stays missed.", color=INK)
    f.note(20, 328, "With several shards, each one reranks its own 200.")


@fig("relatedness", 350, "Drama is the most frequent genre in the group but just as frequent everywhere. Supernatural is rarer in the group yet almost absent elsewhere, so it is the more characteristic genre.")
def _(f):
    f.head(20, 30, "How common is each genre?")
    f.rect(330, 20, 18, 18, INK, INK, 3)
    f.note(356, 30, "in the chosen group", color=INK)
    f.rect(530, 20, 18, 18, WHITE, MUTED, 3)
    f.note(556, 30, "in the whole catalog", color=INK)
    rows = [("drama", 90, 88, "0.02", "frequent, but everywhere"), ("sci-fi", 75, 22, "0.55", "distinctive"), ("supernatural", 50, 4, "0.78", "most distinctive")]
    f.text(620, 62, "relatedness", 15, color=MUTED)
    for i, (g, a, b, r, why) in enumerate(rows):
        y = 96 + i * 66
        f.text(20, y, g, 16, bold=True)
        f.rect(140, y - 20, a * 4.2, 18, INK, INK, 3)
        f.text(148 + a * 4.2, y - 11, f"{a}%", 14, "mono")
        f.rect(140, y + 2, b * 4.2, 18, WHITE, MUTED, 3)
        f.text(148 + b * 4.2, y + 11, f"{b}%", 14, "mono", color=MUTED)
        f.text(620, y - 10, r, 18, "mono", True, INK if i else MUTED)
        f.note(620, y + 13, why)
    f.note(20, 294, "Sorting by count puts drama first and tells you nothing. Sorting by relatedness ranks by the gap between", color=INK)
    f.note(20, 316, "the two bars, which is what makes this group different. (Values are illustrative.)", color=INK)


@fig("query-elevation", 300, "For the query the office, an editor's rule pins the US version first and the UK version second, above whatever the scores say.")
def _(f):
    f.head(20, 30, "Ranked by score")
    f.head(480, 30, "What the user sees")
    for i, (n, s) in enumerate([("The Office (UK)", "8.8"), ("The Office (US)", "8.7"), ("Severance", "3.1")]):
        y = 70 + i * 48
        f.box(20, y - 18, 210, 36, n, None, 16, "sans")
        f.text(244, y, s, 15, "mono", color=MUTED)
    f.card(300, 56, 130, 72, "elevate.xml", ["pin TO-001", "pin FLG-001"], INK, 14, tsize=15, align="middle")
    f.arrow(434, 92, 474, 92, INK, 3)
    for i, (n, p) in enumerate([("The Office (US)", 1), ("The Office (UK)", 1), ("Severance", 0)]):
        y = 70 + i * 48
        f.box(480, y - 18, 210, 36, n, INK if p else None, 16, "sans", bool(p), solid=bool(p))
        f.text(704, y, "pinned" if p else "by score", 15, bold=bool(p), color=INK if p else MUTED)
    f.note(20, 230, "A rule fires only when the whole query matches its text, and pinned shows sit above every scored result.", color=INK)
    f.note(20, 252, "Use it for editorial promises, and use boosts for tendencies.", color=INK)
    f.note(20, 280, "(Scores are illustrative.)")
