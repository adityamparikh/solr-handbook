"""Chapter 3 figures. Millisecond values in query-cost-measured are real measurements (section 3.13)."""
import math

from kit import BAD, DICT, DOCV, INK, LINE, MUTED, POST, STORE, TINT, VEC, WHITE, figure, text_width

fig = lambda name, h, alt, w=800: figure("03-search", name, w, h, alt)  # noqa: E731


@fig("query-lifecycle", 330, "A query moves through six stations: parse, match, filter, score, facet and fetch, each reading a different structure.")
def _(f):
    st = [("Parse", ["text becomes", "a query tree"], None), ("Match", ["terms, then", "doc lists"], POST), ("Filter", ["keep only", "what fq allows"], None), ("Score", ["rank all, keep", "the top 20"], None), ("Facet", ["count over", "all matches"], DOCV), ("Fetch", ["read titles", "for the page"], STORE)]
    n = ["", "200,000", "30,000", "30,000", "30,000", "20"]
    for i, (t, ls, c) in enumerate(st):
        x = 16 + i * 130
        f.card(x, 70, 118, 96, t, ls, c, align="middle")
        if i:
            f.arrow(x - 13, 118, x - 1, 118, INK, 2)
        if n[i]:
            f.text(x + 59, 196, n[i], 16, "mono", True, INK, "middle")
    f.chip(16, 34, "q=title:stranger  fq=platforms:Netflix", INK)
    f.note(16, 196, "Shows touched")
    f.note(16, 250, "Matching, scoring and counting touch every hit. Only the best 20 are kept and fetched.", color=INK)
    f.note(16, 274, "So the size of the page matters less than the number of shows that match. (Counts are illustrative.)", color=INK)
    f.note(16, 306, "Colors: blue is postings, green is doc values, brown is stored fields.")


@fig("filter-cache", 318, "Three searches with the same Netflix filter. The first computes the filter and caches it, and the next two reuse it.")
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
    f.head(20, 272, "Same filter, same entry", INK)
    f.note(20, 296, "NOW changes every millisecond, so a filter that uses it is never reused. Round it to NOW/DAY.", color=INK)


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


@fig("edismax-scoring", 330, "eDisMax scores each word in each field, keeps the best field for each word, adds the words together, adds a phrase bonus and multiplies by a recency boost.")
def _(f):
    f.chip(20, 30, "stranger things", INK)
    for j, c in enumerate(["title^3", "cast^2", "description"]):
        f.text(220 + j * 150, 72, c, 15, "mono", True, anchor="middle")
    f.text(690, 72, "keep the best", 15, bold=True, anchor="middle")
    for i, (w, vs) in enumerate([("stranger", [96, 0, 30]), ("things", [62, 0, 20])]):
        y = 106 + i * 50
        f.text(24, y, w, 16, "mono", True, DICT)
        for j, v in enumerate(vs):
            if v:
                f.rect(165 + j * 150, y - 12, v, 24, INK if j == 0 else WHITE, INK if j == 0 else MUTED, 3)
            else:
                f.note(220 + j * 150, y, "no match", 15, "middle")
        f.arrow(590, y, 632, y)
        f.rect(642, y - 12, vs[0], 24, INK, INK, 3)
    f.line(20, 186, 780, 186)
    x = 20
    for t, w, c in (("best fields, added", 158, INK), ("+ words together (pf)", 60, POST), ("+ still running (bq)", 20, DOCV)):
        f.rect(x, 208, w, 26, c, c, 3)
        f.note(x, 252, t, 15, color=INK)
        x += 200
    f.head(622, 221, "x newer shows", size=15)
    f.note(622, 252, "(boost)", color=INK)
    f.note(20, 288, "Keeping only the best field stops a show from winning by repeating a word everywhere. The boost multiplies", color=INK)
    f.note(20, 310, "everything, so it must never be zero.", color=INK)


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


@fig("multi-select", 330, "With an ordinary filter the platform facet shows only Netflix, 12. With a tagged filter that the platform facet ignores, it still shows Netflix 12, Max 4, Disney+ 3 and Hulu 3.")
def _(f):
    for x, title, why, rows in ((20, "Ordinary filter", "the counts follow the filter", [("Netflix", 12)]), (420, "Tagged filter", "this facet ignores the filter", [("Netflix", 12), ("Max", 4), ("Disney+", 3), ("Hulu", 3)])):
        f.rect(x, 20, 360, 240, WHITE, LINE, 10, 2)
        f.head(x + 18, 46, title, size=18)
        f.note(x + 18, 70, why)
        for i, (p, n) in enumerate(rows):
            y = 110 + i * 38
            f.rect(x + 18, y - 10, 20, 20, INK if i == 0 else WHITE, INK, 4, 2)
            if i == 0:
                f.path(f"M{x + 22} {y}L{x + 27} {y + 5}L{x + 35} {y - 5}", WHITE, 2.5)
            f.text(x + 50, y, p, 16, bold=i == 0)
            f.rect(x + 130, y - 11, n * 13, 22, DOCV, DOCV, 3)
            f.text(x + 138 + n * 13, y, str(n), 15, "mono", True)
        if len(rows) == 1:
            f.note(x + 18, 160, "Everything else is gone, so there")
            f.note(x + 18, 182, "is nothing left to tick.")
    f.note(20, 290, "Both searches return the same 12 Netflix shows.", color=INK)
    f.note(20, 312, "Only the list of platforms is different.", color=INK)


@fig("join-watchlist", 300, "The inner query finds Ana's two rows in the watchlist collection. Their show ids, ST-001 and OZ-001, become a filter on the shows collection.")
def _(f):
    f.head(20, 28, "1. Search the watch lists")
    f.note(20, 50, "user_s is ana")
    for i, (u, d) in enumerate([("ana", "ST-001"), ("ana", "OZ-001"), ("ben", "BB-001")]):
        y = 66 + i * 50
        hot = u == "ana"
        f.rect(20, y, 220, 40, TINT[STORE] if hot else WHITE, STORE if hot else LINE, 6, 2)
        f.text(34, y + 20, u, 15, "mono", hot, color=INK if hot else MUTED)
        f.text(120, y + 20, d, 15, "mono", hot, color=INK if hot else MUTED)
    f.head(310, 28, "2. Keep the ids")
    f.arrow(246, 110, 304, 110, INK, 3)
    for i, d in enumerate(["ST-001", "OZ-001"]):
        f.box(310, 76 + i * 44, 130, 36, d, INK, 16)
    f.arrow(446, 110, 514, 110, INK, 3)
    f.head(520, 28, "3. Filter the shows")
    f.note(520, 50, "id is one of these")
    for i, (d, t, hot) in enumerate([("ST-001", "Stranger Things", 1), ("BB-001", "Breaking Bad", 0), ("OZ-001", "Ozark", 1), ("TC-001", "The Crown", 0)]):
        y = 66 + i * 46
        f.rect(520, y, 260, 38, TINT[STORE] if hot else WHITE, STORE if hot else LINE, 6, 2)
        f.text(534, y + 19, d, 15, "mono", bool(hot), color=INK if hot else MUTED)
        f.text(624, y + 19, t, 15, bold=bool(hot), color=INK if hot else MUTED)
    f.note(20, 276, "Only ids cross over. Nothing else from the watch list can be shown or sorted by.", color=INK)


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


@fig("hnsw-graph-walk", 430, "The HNSW walk starts at an entry point on a sparse top layer, hops toward the query, drops a layer, and repeats until the dense bottom layer, where it searches the neighborhood.")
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
    f.note(20, 372, "On each layer, hop to whichever neighbor is closer to the query, and drop down when none is. Only the", color=INK)
    f.note(20, 394, "bottom layer is searched widely, so a handful of comparisons replaces one per show. The answer is", color=INK)
    f.note(20, 416, "approximate: a close neighbor the walk never reaches is missed.", color=INK)


@fig("knn-filter-placement", 370, "Asking for four Netflix neighbors. Filtering first walks only Netflix shows and returns four. Filtering afterwards takes the four nearest shows and discards three.")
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
    for n, c, w in (("Severance", .90, 5), ("Black Mirror", .75, 4), ("Mindhunter", .50, 3), ("Bridgerton", .10, 2)):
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


@fig("knn-vs-threshold", 290, "knn always returns the nearest three shows, however far away. vectorSimilarity returns every show above the threshold, which may be none.")
def _(f):
    S = [("Severance", .95), ("Black Mirror", .92), ("Mindhunter", .75), ("Bridgerton", .55)]
    for x, t, q, keep in ((20, "The nearest 3", "{!knn topK=3}", lambda i, v: i < 3), (410, "Everything above 0.9", "{!vectorSimilarity minReturn=0.9}", lambda i, v: v >= .9)):
        f.head(x, 28, t, size=17)
        f.note(x, 52, q)
        for i, (n, v) in enumerate(S):
            y = 88 + i * 38
            on = keep(i, v)
            f.text(x, y, n, 15, color=INK if on else MUTED)
            f.rect(x + 104, y - 12, v * 200, 24, VEC if on else WHITE, VEC if on else LINE, 3, dash=None if on else "4 4")
            f.text(x + 112 + v * 200, y, f"{v:.2f}", 15, "mono", on, INK if on else MUTED)
    f.line(694, 70, 694, 144, BAD, 2, "5 4")
    f.line(395, 20, 395, 216)
    f.note(20, 246, "The left list always fills its places, even with a weak match. The right list would rather be short than wrong.", color=INK)
    f.note(20, 270, "Values are Solr scores for the cosines in the previous picture, (1 + cosine) / 2.")


@fig("rrf-fusion", 420, "Two ranked lists and their merged order. Mindhunter is first by words and second by meaning, and wins. Severance is first by meaning but missing from the word list, and comes fifth.")
def _(f):
    bm, kn = ["MH", "BB", "BM", "WW", "BRG"], ["SVR", "MH", "BM", "BB", "WW"]
    names = {"MH": "Mindhunter", "BB": "Breaking Bad", "BM": "Black Mirror", "WW": "Westworld", "BRG": "Bridgerton", "SVR": "Severance"}
    f.head(20, 30, "Keyword list", POST)
    f.head(210, 30, "Vector list", VEC)
    f.head(420, 30, "Points added up")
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
        f.text(546 + (a + b) * 5000, y, ["both lists", "both lists", "both lists", "both lists", "one list", "one list"][i], 15)
    f.arrow(376, 170, 408, 170, INK, 3)
    f.note(20, 350, "Each list gives points for the place alone, so the scores never have to be compared.", color=INK)
    f.note(20, 374, "A place in both lists beats first place in one: Severance tops the vector list and still comes fifth.", color=INK)
    f.note(20, 398, "Severance is still found, though the keyword search missed it completely.", color=INK)


@fig("collapse-expand", 320, "Three matching shows collapse to one per franchise, keeping the highest rated. Expand brings the hidden sibling back alongside.")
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
            ("title_prefix", "Every prefix of each word", ["t", "th", "the", "s", "st", "...", "strangers"], "matches while they are still typing")]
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


@fig("partial-exact-ranking", 330, "For the input stranger, Stranger ranks first as an exact title, then Stranger Things, The Strangers and Strangerland, each matched by a looser field. Scores are from Solr 10.1.0.")
def _(f):
    f.head(20, 32, "The user types")
    f.chip(146, 32, "stranger", INK)
    f.head(250, 76, "Strictest field that matched")
    f.text(780, 76, "score", 15, color=MUTED, anchor="end")
    for i, (t, fld, why, s) in enumerate([("Stranger", "title_exact", "the whole title", "1010.5"), ("Stranger Things", "title_words", "a whole word", "8.3"), ("The Strangers", "title", "the same stem", "2.3"), ("Strangerland", "title_prefix", "the start of a word", "0.9")]):
        y = 112 + i * 48
        f.text(20, y, str(i + 1), 17, "mono", True, MUTED)
        f.text(44, y, t, 17, bold=True)
        f.box(250, y - 17, 140, 34, fld, DICT, 15, solid=i == 0)
        f.note(406, y, why, color=INK)
        f.text(780, y, s, 16, "mono", True, anchor="end")
    f.note(20, 308, "One query, nothing missed, and the closest match comes first. (Scores measured on Solr 10.1.0.)", color=INK)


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


@fig("copies-cost", 440, "Bytes per title: stored original 15.9, stemmed text 10.6, words as typed 12.5, string for exact matching 15.5 plus 11.2 for doc values, words plus reversed words 23.5, reversed words only 12.1, prefixes 41.6, n-grams 73.4.")
def _(f):
    f.head(20, 28, "Bytes on disk for each title")
    rows = [("Original, stored", "to display it", [(15.9, STORE)], 15.9), ("Stemmed text", "ordinary search", [(10.6, DICT)], 10.6), ("Words as typed", "exact words", [(12.5, DICT)], 12.5),
            ("String", "exact title, sort, facet", [(15.5, DICT), (11.1, DOCV)], 26.6), ("Words and reversed", "leading wildcards too", [(23.5, DICT)], 23.5), ("Reversed only", "only leading wildcards", [(12.1, DICT)], 12.1),
            ("Prefixes", "search as you type", [(41.6, DICT)], 41.6), ("N-grams, 3 to 6", "any part of a word", [(73.4, DICT)], 73.4)]
    for i, (n, why, parts, tot) in enumerate(rows):
        y = 66 + i * 42
        f.text(20, y - 8, n, 15, bold=True)
        f.note(20, y + 11, why, 14)
        x = 210
        for v, c in parts:
            f.rect(x, y - 13, v * 7, 26, c, c, 2)
            x += v * 7
        f.text(x + 8, y, f"{tot:.1f}", 15, "mono", True)
    x = 20
    for t, c in (("terms and postings", DICT), ("doc values", DOCV), ("stored field", STORE)):
        f.rect(x, 406, 16, 16, c, c, 2)
        f.text(x + 24, 414, t, 15)
        x += 24 + text_width(t, 15) + 30


@fig("query-cost-measured", 400, "Measured times: exact term 4.9 milliseconds, prefix 6.0, reversed field 5.1, single-letter prefix 56.7, leading wildcard 72.8, and a leading wildcard that matches nothing 57.8.")
def _(f):
    f.head(20, 30, "Same index, one query at a time")
    f.text(780, 30, "matches", 15, color=MUTED, anchor="end")
    rows = [("title:stranger", 4.9, "207,965", "one term"), ("title:strang*", 6.0, "347,014", "a few neighboring terms"), ("title_rev:*ranger", 5.1, "207,965", "reversed, so a prefix again"),
            ("title:s*", 56.7, "713,369", "a huge run of terms"), ("title:*ranger", 72.8, "207,965", "every term in the dictionary"), ("title:*qqq", 57.8, "0", "every term, for nothing")]
    for i, (q, ms, n, why) in enumerate(rows):
        y = 72 + i * 48
        bad = ms > 20
        f.text(20, y - 8, q, 15, "mono", True)
        f.note(20, y + 13, why, 14)
        f.rect(240, y - 14, ms * 5, 28, BAD if bad else DICT, BAD if bad else DICT, 3)
        f.text(248 + ms * 5, y, f"{ms:.1f} ms", 15, "mono", True)
        f.text(780, y, n, 15, "mono", color=MUTED, anchor="end")
    f.note(20, 362, "Compare rows 1 and 5. They return the same 207,965 shows, so the extra 68 ms is spent finding the terms.", color=INK)
    f.note(20, 384, "Row 6 matches nothing and still pays. Row 3 shows the fix.", color=INK)
