"""Chapter 3 figures. Millisecond values in query-cost-measured are real measurements (section 3.13)."""
import math

from kit import BAD, DICT, DOCV, INK, LINE, MUTED, POST, STORE, TINT, VEC, WHITE, figure

fig = lambda name, h, alt, w=800: figure("03-search", name, w, h, alt)  # noqa: E731


@fig("query-lifecycle", 330, "A query moves through five stations: parse, match, filter, score and collect, then fetch and facet, each reading a different structure.")
def _(f):
    st = [("Parse", ["text becomes", "a query tree"], None), ("Match", ["terms, then", "doc lists"], POST), ("Filter", ["keep only", "what fq allows"], None), ("Score", ["rank, keep", "the top 20"], None), ("Facet", ["count over", "all matches"], DOCV), ("Fetch", ["read titles", "for the page"], STORE)]
    n = ["", "207,965", "31,400", "20", "31,400", "20"]
    for i, (t, ls, c) in enumerate(st):
        x = 16 + i * 130
        f.card(x, 70, 118, 96, t, ls, c, align="middle")
        if i:
            f.arrow(x - 13, 118, x - 1, 118, INK, 2)
        if n[i]:
            f.text(x + 59, 196, n[i], 16, "mono", True, INK, "middle")
    f.chip(16, 34, "q=title:stranger  fq=platforms:Netflix", INK)
    f.note(16, 196, "Shows touched")
    f.note(16, 250, "Matching and faceting work on every hit. Scoring keeps only the best few, and fetching reads only those.", color=INK)
    f.note(16, 274, "That is why a page of 20 stays cheap even when 200,000 shows match. (Counts are illustrative.)", color=INK)
    f.note(16, 306, "Colours: blue is postings, green is doc values, brown is stored fields.")


@fig("filter-cache", 340, "Three searches with the same Netflix filter. The first computes the filter and caches it, and the next two reuse it.")
def _(f):
    f.head(20, 30, "Your search")
    f.head(236, 30, "q: scored every time")
    f.head(500, 30, "fq=platforms:Netflix")
    for i, q in enumerate(["stranger things", "crime drama", "the crown"]):
        y = 76 + i * 64
        f.box(20, y - 20, 180, 40, q, INK, 15, "sans")
        f.arrow(204, y, 240, y)
        f.box(246, y - 20, 200, 40, "match and score", POST, 15, "sans")
        f.arrow(450, y, 494, y)
        f.box(500, y - 20, 160, 40, "compute, store" if i == 0 else "reuse", None if i else POST, 15, "sans", bool(i))
        if i:
            f.check(690, y)
            f.note(710, y, "cached")
    f.head(20, 272, "Same bytes, same entry", INK)
    f.note(20, 296, "status:ongoing and status:\"ongoing\" are stored as two entries. NOW changes every millisecond, so", color=INK)
    f.note(20, 318, "a filter that uses it is never reused. Round it to NOW/DAY.", color=INK)


@fig("filter-order", 330, "Cheap filters shrink fifty million shows first, so the expensive post-filter function runs on only a few thousand.")
def _(f):
    st = [("All shows", "50,000,000", 740, None, ""), ("fq=platforms:Netflix", "6,000,000", 560, POST, "cached"), ("q=stranger things", "9,000", 360, POST, "postings"), ("{!frange cost=200}", "2,100", 200, DOCV, "runs per show, last")]
    for i, (t, n, w, c, why) in enumerate(st):
        y = 22 + i * 62
        f.rect(400 - w / 2, y, w, 46, TINT[c] if c else WHITE, c or LINE, 8, 2)
        if w > 300:
            f.text(400 - w / 2 + 14, y + 23, t, 15, "mono")
            f.text(400 + w / 2 - 14, y + 23, n, 16, "mono", True, anchor="end")
        else:
            f.text(400, y + 23, n, 16, "mono", True, anchor="middle")
            f.text(290, y + 14, t, 15, "mono", anchor="end")
            f.text(290, y + 35, why, 15, color=MUTED, anchor="end")
    f.note(20, 290, "A cost of 100 or more turns the function into a post-filter: it checks only the 9,000 shows still standing,", color=INK)
    f.note(20, 312, "not all 50 million. (Counts are illustrative.)", color=INK)


@fig("deep-paging", 360, "To show results 100,001 to 100,010, each of three shards must return 100,010 rows. With cursorMark each returns ten.")
def _(f):
    f.head(20, 30, "start=100000, rows=10", BAD, 17)
    f.head(420, 30, "cursorMark, rows=10", INK, 17)
    for i in range(3):
        y = 56 + i * 56
        f.box(20, y, 80, 40, f"Shard {i + 1}", STORE, 15, "sans")
        f.rect(108, y, 200, 40, TINT[BAD], BAD, 5)
        f.text(208, y + 20, "100,010 rows", 15, "mono", anchor="middle")
        f.box(420, y, 80, 40, f"Shard {i + 1}", STORE, 15, "sans")
        f.rect(508, y, 200, 40, WHITE, LINE, 5, dash="4 4")
        f.rect(508, y, 12, 40, INK, INK, 3)
        f.text(534, y + 20, "10 rows", 15, "mono")
    f.line(400, 20, 400, 296)
    f.arrow(208, 224, 208, 248, BAD, 2.5)
    f.note(20, 266, "Merge 300,030 rows, throw away 300,020", color=BAD)
    f.arrow(514, 224, 514, 248, INK, 2.5)
    f.note(420, 266, "Merge 30 rows, keep 10", color=INK)
    f.note(20, 322, "The cursor remembers the last sort value seen, so each shard starts just past it. The price is that you can", color=INK)
    f.note(20, 344, "only move forward, one page at a time.", color=INK)


@fig("edismax-scoring", 390, "eDisMax scores each word against each field, keeps the best field for each word, adds the words, then adds phrase boosts and multiplies by recency.")
def _(f):
    f.chip(20, 34, "stranger things", INK)
    f.note(178, 34, "qf=title^3 cast^2 description^1, tie=0")
    cols = ["title^3", "cast^2", "description^1", "best field"]
    for j, c in enumerate(cols):
        f.text(210 + j * 150, 78, c, 15, "mono" if j < 3 else "sans", True, anchor="middle")
    for i, (w, vs) in enumerate([("stranger", [9.0, 0, 2.1]), ("things", [5.4, 0, 1.3])]):
        y = 114 + i * 50
        f.text(24, y, w, 16, "mono", True, DICT)
        for j, v in enumerate(vs):
            top = v == max(vs)
            f.box(150 + j * 150, y - 18, 120, 36, f"{v:.1f}" if v else "no match", INK if top else None, 15, "mono" if v else "sans", top, solid=top, ink=None if top else MUTED)
        f.arrow(574, y, 604, y)
        f.box(610, y - 18, 100, 36, f"{max(vs):.1f}", INK, 16, bold=True)
    f.path("M720 100C738 100 738 139 750 139C738 139 738 178 720 178", INK, 2)
    f.line(20, 206, 780, 206)
    parts = [("words", "14.4"), ("+ pf phrase", "6.0"), ("+ bq ongoing", "1.5"), ("x boost recency", "0.8")]
    x = 20
    for t, v in parts:
        w = 158
        f.card(x, 226, w, 64, t, [v], None, 16, align="middle", font="mono", tsize=15)
        x += w + 12
    f.arrow(702, 258, 716, 258)
    f.text(722, 258, "17.5", 18, "mono", True)
    assert abs((14.4 + 6.0 + 1.5) * .8 - 17.52) < .01
    f.note(20, 322, "Taking the best field stops a show from winning just by repeating one word everywhere. pf then rewards", color=INK)
    f.note(20, 344, "the words sitting together, and boost scales the total, so it must never be zero.", color=INK)
    f.note(20, 372, "(Scores are illustrative.)")


PLATFORMS = [("Netflix", 12), ("Max", 4), ("Hulu", 3), ("Prime Video", 3), ("Disney+", 3), ("Apple TV+", 2), ("Peacock", 2), ("BritBox", 1)]
assert sum(n for _, n in PLATFORMS) == 30


@fig("facet-counting", 360, "Faceting reads the platforms column for every matching show and adds one to that platform's counter, giving Netflix 12, Max 4 and so on.")
def _(f):
    f.head(20, 30, "platforms column", DOCV)
    for i, (d, p) in enumerate([("ST-001", "Netflix"), ("TBR-001", "Hulu"), ("SVR-001", "Apple TV+"), ("BB-001", "Netflix"), ("LK-001", "Disney+")]):
        y = 66 + i * 42
        f.text(20, y, d, 15, "mono", color=MUTED)
        f.box(100, y - 16, 120, 32, p, DOCV, 15, "sans")
    for i in range(3):
        f.circle(160, 266 + i * 10, 2.5, MUTED, MUTED)
    f.arrow(236, 150, 330, 150, DOCV, 3)
    f.head(283, 126, "add 1", DOCV, anchor="middle")
    f.head(350, 30, "Counts for all 30 seed shows")
    for i, (p, n) in enumerate(PLATFORMS):
        y = 64 + i * 32
        f.text(456, y, p, 15, anchor="end")
        f.rect(468, y - 11, n * 22, 22, DOCV, DOCV, 3)
        f.text(476 + n * 22, y, str(n), 15, "mono", True)
    f.note(20, 340, "One pass down one column, with no text to read. Without doc values Solr must rebuild this column in memory first.", 14, color=INK)


@fig("bm25-parts", 340, "The BM25 score of one term is its rarity multiplied by a frequency part that is squashed below one and adjusted for document length.")
def _(f):
    f.text(20, 40, "score", 20, "mono", True)
    f.text(92, 40, "=", 20, "mono")
    f.box(120, 14, 160, 52, "IDF(t)", DICT, 20, bold=True)
    f.text(300, 40, "x", 20, "mono", anchor="middle")
    f.rect(322, 14, 458, 52, TINT[POST], POST, 8, 2)
    f.text(551, 40, "tf / (tf + k1 x length factor)", 19, "mono", True, anchor="middle")
    f.head(120, 100, "How rare?", DICT)
    f.head(322, 100, "How often, and in how long a text?", POST)
    rows = [("stranger", 9000, 1, 1), ("season", 20_000_000, 1, 1), ("stranger x5", 9000, 5, 1), ("stranger, 4x longer", 9000, 1, 4)]
    N = 50_000_000
    f.note(20, 134, "In 50M shows")
    f.note(200, 134, "IDF", anchor="middle")
    f.note(400, 134, "tf part", anchor="middle")
    f.note(560, 134, "score")
    for i, (n, df, tf, L) in enumerate(rows):
        y = 164 + i * 38
        idf = math.log(1 + (N - df + .5) / (df + .5))
        t = tf / (tf + 1.2 * (.25 + .75 * L))
        f.text(20, y, n, 15, "mono" if " 4" not in n else "sans")
        f.text(200, y, f"{idf:.2f}", 16, "mono", color=DICT, anchor="middle")
        f.text(400, y, f"{t:.2f}", 16, "mono", color=POST, anchor="middle")
        f.rect(460, y - 12, idf * t * 34, 24, INK, INK, 3)
        f.text(468 + idf * t * 34, y, f"{idf * t:.1f}", 15, "mono", True)
    f.note(20, 322, "Five mentions do not score five times one. The common word scores almost nothing however often it appears.", color=INK)


@fig("lexical-vector-pipelines", 400, "One show description feeds two structures. The analyzer produces terms for the inverted index, and the embedding model produces a vector for the HNSW graph.")
def _(f):
    f.card(230, 16, 340, 56, "Severance", ["Workers divide their memories..."], STORE, align="middle")
    f.arrow(320, 76, 200, 106, DICT, 2.5)
    f.arrow(480, 76, 600, 106, VEC, 2.5)
    f.card(60, 110, 280, 54, "Analyzer", ["splits and stems, inside Solr"], DICT, align="middle")
    f.card(460, 110, 280, 54, "Embedding model", ["called by your app or by Solr"], VEC, align="middle")
    f.arrow(200, 168, 200, 192, DICT, 2.5)
    f.arrow(600, 168, 600, 192, VEC, 2.5)
    x = 76
    for t in ["worker", "divid", "memori"]:
        x = f.chip(x, 212, t, DICT) + 8
    f.box(468, 198, 264, 28, "[0.12, -0.45, 0.78, ...]", VEC, 15)
    f.arrow(200, 230, 200, 254, DICT, 2.5)
    f.arrow(600, 230, 600, 254, VEC, 2.5)
    f.rect(20, 260, 760, 90, WHITE, INK, 10, 2)
    f.head(400, 280, "one segment", anchor="middle")
    f.box(60, 296, 280, 40, "Inverted index", DICT, 17, "sans", True, solid=True)
    f.box(460, 296, 280, 40, "HNSW graph", VEC, 17, "sans", True, solid=True)
    f.note(200, 374, "Finds the same words", anchor="middle", color=INK)
    f.note(600, 374, "Finds the same meaning", anchor="middle", color=INK)


@fig("hnsw-graph-walk", 430, "The HNSW walk starts at an entry point on a sparse top layer, hops towards the query, drops a layer, and repeats until the dense bottom layer, where it searches the neighbourhood.")
def _(f):
    pts = [(90, 40), (170, 18), (235, 52), (300, 22), (360, 50), (425, 20), (475, 48), (140, 58), (400, 62)]
    layers = [(20, "Layer 2", "few nodes, long jumps", [0, 4]), (140, "Layer 1", "more nodes", [0, 2, 4, 6]), (260, "Layer 0", "every show", list(range(9)))]
    E = {0: [(0, 4)], 1: [(0, 2), (2, 4), (4, 6)], 2: [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (0, 7), (7, 2), (4, 8), (8, 6), (3, 5)]}
    hot = {0: [(0, 4)], 1: [(4, 6)], 2: [(6, 5)]}
    ox = 200
    for k, (y, n, why, ids) in enumerate(layers):
        f.path(f"M{ox + 40} {y}L{ox + 560} {y}L{ox + 520} {y + 84}L{ox} {y + 84}Z", LINE, 1.5, WHITE)
        f.head(20, y + 32, n, VEC)
        f.note(20, y + 54, why)
        for a, b in E[k]:
            on = (a, b) in hot[k] or (b, a) in hot[k]
            f.line(ox + pts[a][0], y + pts[a][1], ox + pts[b][0], y + pts[b][1], VEC if on else LINE, 3.5 if on else 1.5)
        for i in ids:
            on = (k == 0 and i in (0, 4)) or (k == 1 and i in (4, 6)) or (k == 2 and i in (5, 6))
            f.circle(ox + pts[i][0], y + pts[i][1], 9, VEC if on else TINT[VEC], VEC, 2)
    f.arrow(ox + 360, 82, ox + 360, 178, VEC, 2.5, dash="6 5")
    f.arrow(ox + 475, 200, ox + 475, 296, VEC, 2.5, dash="6 5")
    f.path(f"M{ox + 448} 262L{ox + 456} 254M{ox + 448} 254L{ox + 456} 262", INK, 3)
    f.text(ox + 90, 78, "start", 15, anchor="middle")
    f.text(ox + 444, 240, "query", 15, bold=True, anchor="middle")
    f.note(20, 372, "On each layer, hop to whichever neighbour is closer to the query, and drop down when none is. Only the", color=INK)
    f.note(20, 394, "bottom layer is searched widely, so a handful of comparisons replaces one per show. The answer is", color=INK)
    f.note(20, 416, "approximate: a close neighbour the walk never reaches is missed.", color=INK)


@fig("knn-filter-placement", 370, "Asking for four Netflix neighbours. Filtering first walks only Netflix shows and returns four. Filtering afterwards takes the four nearest shows and discards three.")
def _(f):
    P = [(0, 26, 0), (30, -14, 1), (-32, -10, 0), (12, -42, 0), (-62, 34, 1), (64, 36, 1), (-66, -48, 0), (72, -40, 1), (-96, 0, 0), (100, 4, 0), (26, 66, 0), (-24, 70, 1)]
    order = sorted(range(12), key=lambda i: math.hypot(*P[i][:2]))
    near = set(order[:4])
    nf = set([i for i in order if P[i][2]][:4])
    for x, title, pick, good, note in ((20, "Filter first, then walk", nf, nf, "4 asked for, 4 returned"), (410, "Walk first, then filter", near, {i for i in near if P[i][2]}, "4 asked for, 1 returned")):
        c = INK if good == pick else BAD
        f.rect(x, 16, 370, 262, WHITE, c, 10, 2)
        f.head(x + 16, 40, title, c, 17)
        cx, cy = x + 185, 152
        f.path(f"M{cx - 6} {cy - 6}l12 12m0 -12l-12 12", INK, 3)
        for i, (dx, dy, n) in enumerate(P):
            px, py = cx + dx * 1.35, cy + dy
            if i in pick:
                f.line(cx, cy, px, py, VEC if i in good else BAD, 2)
            f.circle(px, py, 10, VEC if n else WHITE, VEC if n else MUTED, 2, None if n else "3 3")
            if i in pick and i not in good:
                f.cross(px, py, s=1.1)
        f.head(x + 185, 256, note, c, anchor="middle")
    f.circle(32, 306, 9, VEC, VEC)
    f.note(50, 306, "on Netflix", color=INK)
    f.circle(152, 306, 9, WHITE, MUTED, 2, "3 3")
    f.note(170, 306, "elsewhere", color=INK)
    f.note(20, 334, "With {!knn} as the main query, Solr filters first. Put {!knn} inside an fq and it silently does the opposite.", color=INK)


@fig("cosine-angle", 360, "Four shows drawn as directions from one point. Severance points almost the same way as the query, and Bridgerton is nearly at right angles.")
def _(f):
    ox, oy, R = 60, 320, 290
    f.path(f"M{ox + R} {oy}A{R} {R} 0 0 0 {ox} {oy - R}", LINE, 1.5, dash="5 5")
    f.arrow(ox, oy, ox + R, oy, INK, 4)
    f.head(ox + R + 12, oy, "query")
    for n, c, w in (("Severance", .90, 5), ("Black Mirror", .75, 4), ("Mindhunter", .38, 3), ("Bridgerton", .10, 2)):
        a = math.acos(c)
        x, y = ox + R * math.cos(a), oy - R * math.sin(a)
        f.arrow(ox, oy, x, y, VEC, w - 1)
        f.text(x + 12, y - 4, n, 16, bold=True, color=VEC)
        f.text(x + 12, y + 16, f"{c:.2f}", 15, "mono", color=MUTED)
    f.head(480, 40, "Small angle, similar meaning")
    for i, s in enumerate(["Cosine similarity is the cosine", "of the angle to the query:", "1 is the same direction, 0 is", "a right angle, unrelated."]):
        f.note(480, 68 + i * 22, s, color=INK)
    f.note(480, 176, "Length is ignored, so a tagline", color=INK)
    f.note(480, 198, "and a long synopsis can tie.", color=INK)
    f.note(480, 240, "(Values are illustrative.)")


@fig("vector-quantization", 290, "Storage per dimension: a full float uses 32 bits, scalar quantization 7 bits, binary 1 bit.")
def _(f):
    for i, (n, b, t, q) in enumerate([("Full float", 32, "1,536 bytes", "exact values"), ("Scalar, 7-bit", 7, "about 384 bytes", "small loss"), ("Binary", 1, "48 bytes", "larger loss")]):
        y = 60 + i * 62
        f.head(20, y - 9, n)
        f.note(20, y + 12, q)
        for k in range(b):
            f.rect(160 + k * 14.5, y - 14, 12, 28, VEC, VEC, 2)
        f.text(780, y, t, 16, "mono", True, anchor="end")
    f.note(160, 24, "Bits for each dimension")
    f.text(780, 24, "384-dim vector", 15, color=MUTED, anchor="end")
    f.note(20, 246, "The graph is only fast while its vectors fit in memory. Fewer bits let far more shows fit, at the cost of", color=INK)
    f.note(20, 268, "rougher distances.", color=INK)


@fig("knn-vs-threshold", 290, "knn always returns the nearest three shows, however far away. vectorSimilarity returns every show above the threshold, which may be none.")
def _(f):
    S = [("Severance", .92), ("Black Mirror", .84), ("Westworld", .61), ("Bridgerton", .12)]
    for x, t, q, keep in ((20, "The nearest 3", "{!knn topK=3}", lambda i, v: i < 3), (410, "Everything above 0.8", "{!vectorSimilarity minReturn=0.8}", lambda i, v: v >= .8)):
        f.head(x, 28, t, size=17)
        f.note(x, 52, q)
        for i, (n, v) in enumerate(S):
            y = 88 + i * 38
            on = keep(i, v)
            f.text(x, y, n, 15, color=INK if on else MUTED)
            f.rect(x + 104, y - 12, v * 200, 24, VEC if on else WHITE, VEC if on else LINE, 3, dash=None if on else "4 4")
            f.text(x + 112 + v * 200, y, f"{v:.2f}", 15, "mono", on, INK if on else MUTED)
    f.line(674, 70, 674, 144, BAD, 2, "5 4")
    f.line(395, 20, 395, 216)
    f.note(20, 254, "The left list always fills its slots, even with a weak match. The right list would rather be short than wrong.", color=INK)


@fig("rrf-fusion", 420, "RRF worked example: Mindhunter ranks first and second, so its two reciprocal ranks add up to the highest fused score. Severance appears in only one list and comes fifth.")
def _(f):
    bm, kn = ["MH", "BB", "BM", "WW", "BRG"], ["SVR", "MH", "BM", "BB", "WW"]
    names = {"MH": "Mindhunter", "BB": "Breaking Bad", "BM": "Black Mirror", "WW": "Westworld", "BRG": "Bridgerton", "SVR": "Severance"}
    f.head(20, 30, "Keyword list", POST)
    f.head(210, 30, "Vector list", VEC)
    f.head(420, 30, "Fused by 1 / (60 + rank)")
    for i in range(5):
        y = 70 + i * 50
        f.text(20, y, str(i + 1), 16, "mono", color=MUTED)
        f.box(40, y - 17, 136, 34, names[bm[i]], POST, 15, "sans")
        f.text(210, y, str(i + 1), 16, "mono", color=MUTED)
        f.box(230, y - 17, 136, 34, names[kn[i]], VEC, 15, "sans")
    sc = {d: (1 / (61 + bm.index(d)) if d in bm else 0, 1 / (61 + kn.index(d)) if d in kn else 0) for d in names}
    rank = sorted(sc, key=lambda d: -sum(sc[d]))
    assert rank == ["MH", "BB", "BM", "WW", "SVR", "BRG"]
    for i, d in enumerate(rank):
        y = 66 + i * 44
        a, b = sc[d]
        f.text(526, y, names[d], 15, bold=True, anchor="end")
        f.rect(538, y - 14, a * 5000, 28, POST, POST, 2) if a else None
        f.rect(538 + a * 5000, y - 14, b * 5000, 28, VEC, VEC, 2) if b else None
        f.text(546 + (a + b) * 5000, y, f"{a + b:.4f}", 15, "mono")
    f.arrow(376, 170, 408, 170, INK, 3)
    f.note(20, 350, "Each list contributes one bar, sized by rank alone, so the raw scores never have to be compared.", color=INK)
    f.note(20, 374, "Appearing in both lists beats being first in one: Severance tops the vector list and still lands fifth.", color=INK)
    f.note(20, 398, "Severance is still found, though the keyword search missed it completely.", color=INK)


@fig("collapse-expand", 320, "Four matching shows collapse to one per franchise, keeping the highest rated. Expand brings the hidden sibling back alongside.")
def _(f):
    f.head(20, 30, "Matches")
    for i, (n, r, g) in enumerate([("The Mandalorian", "8.6", "STAR-WARS"), ("Andor", "8.4", "STAR-WARS"), ("Loki", "8.2", "MCU")]):
        y = 74 + i * 60
        gone = n == "Andor"
        f.rect(20, y - 24, 250, 48, WHITE if gone else TINT[STORE], LINE if gone else STORE, 8, dash="5 4" if gone else None)
        f.text(34, y - 8, n, 16, bold=not gone, color=MUTED if gone else INK)
        f.text(34, y + 12, g, 14, "mono", color=MUTED)
        f.text(256, y - 8, r, 16, "mono", True, anchor="end", color=MUTED if gone else INK)
    f.arrow(284, 104, 400, 104, INK, 3)
    f.head(342, 82, "collapse", anchor="middle")
    f.head(420, 30, "One row per franchise")
    f.card(420, 50, 220, 48, "The Mandalorian", ["best rated in STAR-WARS"], STORE)
    f.card(660, 50, 120, 48, "+ Andor", ["from expand"], None, dash="5 4")
    f.card(420, 116, 220, 48, "Loki", ["only one in MCU"], STORE)
    f.note(20, 256, "Collapse picks a winner on each shard separately. If two Star Wars shows live on different shards, both", color=INK)
    f.note(20, 278, "win and you see a duplicate, so give them a shared id prefix such as STAR-WARS!TM-001.", color=INK)


@fig("autocomplete-choice", 330, "A search box dropdown with two parts: suggested query phrases from the SuggestComponent, and matching shows from an edge n-gram field.")
def _(f):
    f.box(20, 20, 330, 42, "stra", None, 18, align="start")
    f.rect(20, 66, 330, 244, WHITE, LINE, 8)
    f.note(36, 88, "Searches")
    for i, t in enumerate(["stranger things", "strange new worlds"]):
        f.text(36, 116 + i * 28, t, 16)
    f.line(32, 166, 338, 166)
    f.note(36, 186, "Shows")
    for i, t in enumerate(["Stranger Things", "Strange New Worlds"]):
        f.rect(36, 204 + i * 50, 28, 38, TINT[STORE], STORE, 4)
        f.text(76, 223 + i * 50, t, 16, bold=True)
    f.arrow(410, 116, 356, 122, INK, 2.5)
    f.arrow(410, 240, 356, 240, DICT, 2.5)
    f.card(414, 66, 366, 100, "SuggestComponent", ["Returns phrases to search for, ranked by", "popularity, from its own small structure.", "Click runs a search."], INK)
    f.card(414, 190, 366, 100, "Edge n-gram field", ["Returns real documents: \"stra\" is already", "an indexed term for each of these shows.", "Click opens the show."], DICT)


@fig("partial-exact-fields", 380, "The title The Strangers is indexed four ways, from the whole title as one term down to every prefix of every word.")
def _(f):
    f.card(20, 140, 134, 70, "title", ["The Strangers"], INK, align="middle")
    rows = [("title_exact", "Whole title, lower-cased", ["the strangers"], "matches only the full title"),
            ("title_words", "Each word as typed", ["the", "strangers"], "matches whole words"),
            ("title", "Stemmed words", ["stranger"], "also matches stranger, singular"),
            ("title_prefix", "Every prefix of each word", ["th", "the", "st", "str", "...", "strangers"], "matches while they are still typing")]
    for i, (n, why, ts, m) in enumerate(rows):
        y = 52 + i * 86
        f.arrow(158, 175, 204, y, DICT, 2)
        f.rect(210, y - 38, 570, 76, WHITE, LINE, 8)
        f.text(224, y - 16, n, 16, "mono", True)
        f.note(224, y + 10, why)
        x = 420
        for t in ts:
            x = f.chip(x, y - 14, t, DICT, 14, h=26) + 4
        f.note(420, y + 18, m, color=INK)
    f.text(30, 40, "strictest", 15, bold=True)
    f.arrow(60, 54, 60, 128, MUTED)
    f.arrow(60, 222, 60, 320, MUTED)
    f.text(30, 336, "loosest", 15, bold=True)


@fig("partial-exact-ranking", 330, "For the input stranger, Stranger ranks first as an exact title, then Stranger Things, The Strangers and Strangerland, each matched by a looser field. Scores are from Solr 10.0.0.")
def _(f):
    f.head(20, 32, "The user types")
    f.chip(146, 32, "stranger", INK)
    f.head(250, 76, "Strictest field that matched")
    f.text(780, 76, "score", 15, color=MUTED, anchor="end")
    for i, (t, fld, why, s) in enumerate([("Stranger", "title_exact", "the whole title", "1006.2"), ("Stranger Things", "title_words", "a whole word", "4.8"), ("The Strangers", "title", "the same stem", "1.0"), ("Strangerland", "title_prefix", "the start of a word", "0.4")]):
        y = 112 + i * 48
        f.text(20, y, str(i + 1), 17, "mono", True, MUTED)
        f.text(44, y, t, 17, bold=True)
        f.box(250, y - 17, 140, 34, fld, DICT, 15, solid=i == 0)
        f.note(406, y, why, color=INK)
        f.text(780, y, s, 16, "mono", True, anchor="end")
    f.note(20, 308, "One query, nothing missed, and the closest match comes first. (Scores measured on Solr 10.0.0.)", color=INK)


@fig("query-cost-stages", 400, "A query can spend time in five places: walking terms, reading postings, doing work per match, keeping rows in order, and repeating it all on every shard.")
def _(f):
    st = [("1  Walk terms", DICT, "How many dictionary entries are tested?", "*ranger", "tests all 2.6 million"),
          ("2  Read postings", POST, "How many matching documents are listed?", "s*", "matches 713,369"),
          ("3  Work per match", DOCV, "What must be computed for each one?", "{!frange}", "runs a function per show"),
          ("4  Keep in order", INK, "How many rows must stay sorted?", "start=100000", "holds 100,010 rows"),
          ("5  Repeat per shard", STORE, "How many shards do all of the above?", "16 shards", "16 times, wait for slowest")]
    for i, (t, c, q, ex, why) in enumerate(st):
        y = 22 + i * 64
        f.rect(20, y, 760, 54, WHITE, c, 8, 2)
        f.rect(20, y, 190, 54, c, c, 8)
        f.text(34, y + 27, t, 16, bold=True, color=WHITE)
        f.text(226, y + 27, q, 15)
        f.text(766, y + 16, ex, 15, "mono", True, anchor="end")
        f.text(766, y + 38, why, 14, color=MUTED, anchor="end")
    f.note(20, 360, "A term query barely touches stage 1 and stays small in the rest. Every expensive query is expensive because", color=INK)
    f.note(20, 382, "it blows up at least one of these. Find which one and you know the fix.", color=INK)


@fig("query-cost-measured", 420, "Measured times: exact term 7.8 milliseconds, prefix 6.9, reversed field 6.3, single-letter prefix 56.5, leading wildcard 72.1, and a leading wildcard that matches nothing 56.5.")
def _(f):
    f.head(20, 30, "Same index, one query at a time")
    f.text(780, 30, "matches", 15, color=MUTED, anchor="end")
    rows = [("title:stranger", 7.8, "207,965", "one term"), ("title:strang*", 6.9, "347,014", "a few neighbouring terms"), ("title_rev:*ranger", 6.3, "207,965", "reversed, so a prefix again"),
            ("title:s*", 56.5, "713,369", "a huge run of terms"), ("title:*ranger", 72.1, "207,965", "every term in the dictionary"), ("title:*qqq", 56.5, "0", "every term, for nothing")]
    for i, (q, ms, n, why) in enumerate(rows):
        y = 72 + i * 48
        bad = ms > 20
        f.text(20, y - 8, q, 15, "mono", True)
        f.note(20, y + 13, why, 14)
        f.rect(240, y - 14, ms * 5, 28, BAD if bad else DICT, BAD if bad else DICT, 3)
        f.text(248 + ms * 5, y, f"{ms:.1f} ms", 15, "mono", True)
        f.text(780, y, n, 15, "mono", color=MUTED, anchor="end")
    f.note(20, 362, "Compare rows 1 and 5. They return the same 207,965 shows, so the extra 64 ms is spent finding the terms.", color=INK)
    f.note(20, 384, "Row 6 matches nothing and still pays. Row 3 shows the fix.", color=INK)
    f.note(20, 406, "Solr 10.0.0, 1 million synthetic titles, 2.6 million distinct terms. Median of 21 runs, about 3 ms of it HTTP.", 14)


@fig("leading-wildcard-why", 330, "A term lookup narrows a sorted dictionary by its first letters. A leading wildcard has no first letter, so every block must be opened.")
def _(f):
    blocks = ["cr..", "ma..", "oz..", "st..", "su..", "th..", "wo.."]
    for y, q, hit, t, c in ((84, "stranger", {3}, "First letters pick the block. Open one.", INK), (216, "*ranger", set(range(7)), "No first letters. Open every block and test every term.", BAD)):
        f.chip(20, y, q, INK, 17, 36)
        for i, b in enumerate(blocks):
            x = 170 + i * 88
            on = i in hit
            f.box(x, y - 26, 78, 52, b, DICT if on and c == INK else (BAD if on else None), 16, solid=on, ink=None if on else MUTED)
        f.note(170, y + 46, t, color=c)
    f.head(170, 30, "Sorted dictionary, stored in blocks by prefix", DICT)
    f.note(20, 306, "The work grows with the number of distinct words in the field, not with the number of matches.", color=INK)
