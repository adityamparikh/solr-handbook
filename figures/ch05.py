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


@fig("ndcg", 330, "Your order of four shows beside the best order. Higher places count more, and a poor show in first place costs the most.")
def _(f):
    mine, best = [1, 3, 0, 2], [3, 2, 1, 0]
    names = {3: "Stranger Things", 2: "Black Mirror", 1: "Westworld", 0: "Bridgerton"}
    f.note(20, 28, "Grades for the search \"stranger things\", from 0 (wrong) to 3 (exactly right)", color=INK)
    f.head(20, 62, "How much it counts")
    f.head(200, 62, "Your order")
    f.head(500, 62, "The best order")
    for i in range(4):
        y = 98 + i * 44
        w = 1 / math.log2(i + 2)
        f.text(20, y, str(i + 1), 16, "mono", True)
        f.rect(42, y - 12, w * 120, 24, INK, INK, 3)
        for x, g in ((200, mine[i]), (500, best[i])):
            f.box(x, y - 16, 160, 32, names[g], STORE, 15, "sans")
            f.box(x + 166, y - 16, 34, 32, str(g), INK if g == 3 else None, 16, bold=True, solid=g == 3)
    f.line(20, 266, 780, 266)
    f.text(200, 296, f"NDCG {dcg(mine) / dcg(best):.2f}", 18, "mono", True)
    f.text(500, 296, "NDCG 1.00", 18, "mono", True)
    f.note(20, 296, "Your score", color=INK)


@fig("signals-rollup", 290, "Single clicks on the left are grouped by search text and show, and become rows with a count: stranger things and Stranger Things 940, stranger things and Black Mirror 62.")
def _(f):
    f.head(20, 30, "Clicks, as they happen")
    f.head(430, 30, "One row for each pair, every hour")
    raw = [("stranger things", "ST-001"), ("stranger things", "ST-001"), ("stranger things", "BM-001"), ("the office", "TO-001"), ("stranger things", "ST-001")]
    for i, (q, d) in enumerate(raw):
        y = 66 + i * 34
        f.rect(20, y - 14, 270, 28, WHITE, LINE, 5)
        f.text(30, y, q, 15)
        f.text(280, y, d, 15, "mono", True, anchor="end")
    f.note(20, 240, "... and thousands more")
    f.arrow(306, 134, 412, 134, INK, 3)
    f.note(359, 116, "count", 15, "middle", INK)
    for i, (q, d, n) in enumerate([("stranger things", "ST-001", 940), ("stranger things", "BM-001", 62), ("the office", "TO-001", 510)]):
        y = 74 + i * 56
        f.rect(430, y - 20, 350, 42, TINT[STORE], STORE, 6)
        f.text(444, y, q, 16)
        f.text(600, y, d, 16, "mono", True)
        f.text(766, y, str(n), 18, "mono", True, anchor="end")
    f.note(430, 240, "Pairs without recent clicks are removed.", color=INK)


@fig("signals-boost", 340, "Text scores alone put Black Mirror first. Multiplying each score by one plus its click weight moves Stranger Things to the top and leaves unclicked shows unchanged.")
def _(f):
    rows = [("Black Mirror", 9.4, .605), ("Stranger Things", 8.9, 1.0), ("Westworld", 7.0, 0)]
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
    f.head(20, 262, "Why the 1 matters")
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


@fig("relatedness", 290, "Share of shows by genre. Drama: 67 percent on Netflix and 63 percent overall, nearly the same. Crime: 42 percent on Netflix and 20 percent overall, about double.")
def _(f):
    from ch02_data import share
    f.head(20, 30, "How common is each genre?")
    f.rect(330, 21, 18, 18, INK, INK, 3)
    f.note(356, 30, "on Netflix", color=INK)
    f.rect(470, 21, 18, 18, WHITE, MUTED, 3)
    f.note(496, 30, "in the whole catalog", color=INK)
    for i, (g, why) in enumerate([("drama", "Most common, but common everywhere"), ("crime", "Twice as common here: characteristic")]):
        y = 96 + i * 84
        a, b = share(g)
        f.text(20, y, g, 17, bold=True)
        f.rect(110, y - 22, a * 380, 20, INK, INK, 3)
        f.text(118 + a * 380, y - 12, f"{a:.0%}", 15, "mono", True)
        f.rect(110, y + 2, b * 380, 20, WHITE, MUTED, 3)
        f.text(118 + b * 380, y + 12, f"{b:.0%}", 15, "mono", color=MUTED)
        f.note(480, y, why, color=INK)
    f.note(20, 262, "Sorting by count puts drama first. Sorting by relatedness puts crime first.", color=INK)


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
