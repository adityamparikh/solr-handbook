"""Chapter 1 figures. Shows 1, 2 and 3 are the same three documents throughout."""
import math

from kit import (BAD, DICT, DOCV, INK, LINE, MUTED, OK, POST, STORE, TINT, VEC, WHITE,
                 figure, text_width)

CH = "01-why-solr"
fig = lambda name, h, alt, w=800: figure(CH, name, w, h, alt)  # noqa: E731


@fig("like-scan", 330, "A LIKE query with a leading wildcard has to read every row of a 50-million-row table to find one match.")
def _(f):
    f.head(30, 34, "The query")
    f.box(30, 56, 250, 40, "'%stranger things%'", INK)
    f.note(30, 122, "Starts with a wildcard, so the")
    f.note(30, 143, "B-tree has nowhere to begin.")
    f.arrow(284, 76, 352, 76)
    f.head(360, 34, "The shows table")
    rows = [("1", "Stranger Things", 1), ("2", "The Crown", 0), ("3", "Strange New Worlds", 0),
            ("4", "Mindhunter", 0), None, ("50,000,000", "Dark", 0)]
    y = 56
    for r in rows:
        if r is None:
            for i in range(3):
                f.circle(560, y + 6 + i * 11, 2.5, MUTED, MUTED)
            y += 40
            continue
        f.rect(360, y, 340, 34, TINT[OK] if r[2] else WHITE, OK if r[2] else LINE)
        f.text(372, y + 17, r[0], 14, "mono", color=MUTED)
        f.text(480, y + 17, r[1], 15)
        (f.check if r[2] else f.cross)(738, y + 17)
        y += 42
    f.arrow(766, 60, 766, y - 12, BAD, 3)
    f.head(30, 250, "50,000,000 rows read", BAD, 19)
    f.note(30, 278, "to return a handful of matches")


@fig("like-vs-intent", 330, "For the search stranger things, LIKE returns only literal substring matches, while the user wanted related titles too, and in ranked order.")
def _(f):
    f.head(30, 34, "The user typed")
    f.chip(158, 34, "stranger things", INK)
    f.head(500, 72, "LIKE returns", anchor="middle")
    f.head(680, 72, "The user wanted", anchor="middle")
    data = [("Stranger Things", 1, "1st", OK), ("Beyond Stranger Things", 1, "2nd", OK),
            ("Stranger-Things: The Recap", 0, "3rd", OK), ("A stranger arrives; strange things follow", 0, "lower down", OK),
            ("The Crown", 0, "not at all", MUTED)]
    for i, (t, like, want, c) in enumerate(data):
        y = 94 + i * 44
        f.rect(30, y, 740, 36, WHITE)
        f.text(44, y + 18, t, 16)
        (f.check if like else f.cross)(500, y + 18, OK if like else (BAD if c == OK else MUTED))
        f.box(620, y + 5, 120, 26, want, c, 14, "sans")


@fig("two-directions", 380, "The same three shows stored two ways: a table maps each row to its words, an inverted index maps each word to its rows.")
def _(f):
    f.head(30, 32, "Table: row to words", STORE)
    docs = [("1", ["stranger", "thing", "season", "4"]), ("2", ["crown", "season", "6"]), ("3", ["strang", "new", "world"])]
    for i, (d, ts) in enumerate(docs):
        y = 80 + i * 62
        f.circle(48, y, 16, STORE, STORE)
        f.text(48, y, d, 16, bold=True, color=WHITE, anchor="middle")
        x = 74
        for t in ts:
            x = f.chip(x, y, t, DICT if t == "season" else None, 14) + 5
    f.note(30, 280, "Which shows say “season”?".replace("“", '"').replace("”", '"'), color=INK)
    f.note(30, 304, "Read every row to find out.", color=BAD)
    f.arrow(352, 142, 432, 142, INK, 3)
    f.head(392, 118, "invert", anchor="middle")
    f.head(450, 32, "Inverted index: word to rows", DICT)
    inv = [("4", "1"), ("6", "2"), ("crown", "2"), ("new", "3"), ("season", "12"), ("strang", "3"), ("stranger", "1"), ("thing", "1"), ("world", "3")]
    for i, (t, ds) in enumerate(inv):
        y, hit = 64 + i * 26, t == "season"
        f.box(450, y - 11, 110, 22, t, DICT, 14, solid=hit)
        f.line(562, y, 584, y, POST if hit else LINE, 2)
        for j, d in enumerate(ds):
            f.box(588 + j * 34, y - 11, 28, 22, d, POST, 14, solid=hit)
    f.note(450, 312, "Which shows say \"season\"?", color=INK)
    f.note(450, 336, "Go to one entry, read off 1 and 2.", color=OK)


@fig("text-to-terms", 380, "Two titles pass through tokenizing and lower-casing, stop-word removal and stemming, leaving the terms that get indexed with their positions.")
def _(f):
    stages = [("Title", 50), ("Split and", 122), ("Drop stop words", 208), ("Stem", 284)]
    for s, y in stages:
        f.head(24, y - (9 if s == "Split and" else 0), s, size=15)
    f.head(24, 132, "lower-case", size=15)
    cols = [(170, "1", "Stranger Things Season 4", [("stranger",) * 3, ("things", "things", "thing"), ("season",) * 3, ("4",) * 3]),
            (500, "2", "The Crown Season 6", [("the", None, None), ("crown",) * 3, ("season",) * 3, ("6",) * 3])]
    for x, d, title, toks in cols:
        f.circle(x + 14, 50, 15, STORE, STORE)
        f.text(x + 14, 50, d, 15, bold=True, color=WHITE, anchor="middle")
        f.text(x + 38, 50, title, 17)
        cx = x
        for n, (a, b, c) in enumerate(toks):
            w = text_width(a, 14, "mono") + 18
            for s, y, prev in ((a, 122, None), (b, 208, a), (c, 284, b)):
                if s is None:
                    if y == 208:
                        f.rect(cx, y - 14, w, 28, WHITE, BAD, dash="4 4")
                        f.cross(cx + w / 2, y, s=.8)
                    continue
                changed = prev and s != prev
                f.box(cx, y - 14, w, 28, s, DICT if y == 284 else None, 14, bold=bool(changed))
            f.text(cx + w / 2, 318, str(n + 1), 14, "mono", color=BAD if c is None else POST, anchor="middle", bold=True)
            cx += w + 6
        for y0, y1 in ((66, 102), (140, 190), (226, 266)):
            f.arrow(x + 130, y0, x + 130, y1, MUTED)
    f.head(24, 318, "Position", POST, 15)
    f.note(24, 354, "\"the\" is gone, but its slot is not: crown keeps position 2, so phrase queries still measure real distance.")


@fig("inverted-index", 420, "The term dictionary points each term at a posting list. One posting is enlarged to show document id, term frequency and positions.")
def _(f):
    f.head(30, 32, "Term dictionary", DICT)
    f.head(250, 32, "Postings", POST)
    rows = [("4", "1"), ("6", "2"), ("crown", "2"), ("new", "3"), ("season", "12"), ("strang", "3"), ("stranger", "1"), ("thing", "1"), ("world", "3")]
    for i, (t, ds) in enumerate(rows):
        y = 70 + i * 36
        f.box(30, y - 14, 120, 28, t, DICT, 15)
        f.text(170, y, f"df {len(ds)}", 14, color=MUTED)
        f.arrow(212, y, 244, y, POST)
        for j, d in enumerate(ds):
            f.box(250 + j * 52, y - 14, 44, 28, "doc" + d, POST, 14, solid=(t, d) == ("season", "2"))
    f.path("M346 200L430 96M346 228L430 330", POST, 1.5, dash="4 4")
    f.rect(430, 80, 352, 262, WHITE, POST, 10, 2)
    f.head(450, 108, "One posting, opened up", POST)
    for i, (k, v, why) in enumerate([("doc", "2", "which show matched"), ("tf", "1", "how often: feeds scoring"), ("positions", "3", "where: feeds phrase queries")]):
        y = 150 + i * 48
        f.text(450, y, k, 15, "mono", color=MUTED)
        f.box(545, y - 16, 36, 32, v, POST, 17, bold=True)
        f.note(594, y, why, 14)
    x = 450
    for n, t in enumerate(["the", "crown", "season", "6"]):
        w = text_width(t, 14, "mono") + 16
        f.box(x, 290, w, 28, t, POST if t == "season" else None, 14, solid=t == "season")
        x += w + 6
    f.note(30, 396, "Sorted top to bottom, so finding a term is a quick seek rather than a scan.")


@fig("leapfrog", 330, "Leap-frog intersection: the short posting list drives, and the long list jumps straight to each candidate, skipping most entries.")
def _(f):
    A, B = [3, 41, 88], [1, 2, 3, 7, 12, 19, 26, 41, 55, 60, 73, 90]
    X = {b: 170 + i * 50 for i, b in enumerate(B)}
    ax = {3: X[3], 41: X[41], 88: (X[73] + X[90]) / 2}
    f.head(30, 80, "stranger", DICT)
    f.note(30, 100, "rare, drives")
    f.head(30, 210, "thing", DICT)
    f.note(30, 230, "common, jumps")
    seen = {3, 41, 90}
    for a in A:
        f.box(ax[a] - 20, 64, 40, 32, str(a), POST, solid=True)
    for b in B:
        hit = b in seen
        f.box(X[b] - 20, 194, 40, 32, str(b), POST if hit else None, solid=hit, ink=None if hit else MUTED, dash=None if hit else "3 3")
    for m in (3, 41):
        f.line(X[m], 98, X[m], 192, OK, 3)
        f.check(X[m] + 18, 145)
    f.arrow(ax[88], 98, X[90], 190, BAD, 2)
    f.cross(ax[88] - 14, 145)
    for a, b in ((3, 41), (41, 90)):
        f.arrow(X[a], 230, X[b], 232, POST, 2.5, bend=24 if a == 3 else 20)
    f.head(170, 32, "Both terms: docs 3 and 41", OK)
    f.head(30, 306, "3 of 12 entries examined.", INK)
    f.note(232, 306, "Dashed ones were jumped over using skip data.")


@fig("segments", 380, "New documents land in new small segments. A background merge combines them into one larger segment and drops deleted documents.")
def _(f):
    def seg(x, y, name, docs, cols=3, dead=()):
        rows = math.ceil(len(docs) / cols)
        w, h = cols * 34 + 14, rows * 34 + 40
        f.rect(x, y, w, h, WHITE, INK, 8, 2)
        f.text(x + 10, y + 17, name, 14, "mono", True)
        for i, d in enumerate(docs):
            cx, cy = x + 9 + (i % cols) * 34, y + 32 + (i // cols) * 34
            gone = d in dead
            f.box(cx, cy, 28, 28, str(d), BAD if gone else STORE, 14, dash="3 3" if gone else None, ink=BAD if gone else INK)
        return x + w
    f.head(30, 30, "1  Each commit writes a new segment, never edits an old one")
    dead = {2, 5}
    a = seg(30, 52, "_0", [1, 2, 3], dead=dead)
    b = seg(a + 16, 52, "_1", [4, 5, 6], dead=dead)
    c = seg(b + 16, 52, "_2", [7, 8, 9], dead=dead)
    f.arrow(c + 76, 90, c + 8, 90, STORE, 2.5)
    f.note(c + 86, 80, "new shows arrive in")
    f.note(c + 86, 101, "a segment of their own")
    f.note(30, 144, "Red shows were deleted later.", 14, color=BAD)
    f.head(30, 178, "2  A query visits every segment, then combines the results")
    f.chip(30, 216, "q=title:stranger", DICT)
    for i, n in enumerate(["_0", "_1", "_2"]):
        f.arrow(196, 216, 262 + i * 100, 216, POST) if i == 0 else None
        f.box(268 + i * 92, 201, 60, 30, n, None, 14, bold=True)
        if i:
            f.line(268 + i * 92 - 30, 216, 268 + i * 92 - 2, 216, POST, 2)
    f.arrow(516, 216, 560, 216, POST)
    f.box(566, 201, 130, 30, "one ranked list", OK, 14, "sans")
    f.head(30, 268, "3  A merge rewrites them as one, leaving the deleted shows behind")
    seg(30, 290, "_3", [1, 3, 4, 6, 7, 8, 9], cols=7)
    f.box(330, 312, 28, 28, "2", BAD, 14, dash="3 3", ink=BAD)
    f.box(364, 312, 28, 28, "5", BAD, 14, dash="3 3", ink=BAD)
    f.note(406, 326, "gone from disk only now")


@fig("soft-deletes", 250, "Deleting a document flips one bit in the live-docs bitset. maxDoc still counts it until a merge rewrites the segment.")
def _(f):
    live = [1, 1, 0, 1, 1, 1, 0, 1]
    f.head(30, 60, "Documents")
    f.head(30, 122, "Live-docs bits")
    for i, b in enumerate(live):
        x = 170 + i * 48
        f.box(x, 42, 40, 36, str(i), STORE if b else BAD, 15, dash=None if b else "3 3", ink=INK if b else BAD)
        f.box(x, 104, 40, 36, str(b), OK if b else BAD, 16, bold=True, solid=not b)
    f.head(590, 60, "maxDoc = 8", STORE, 18)
    f.head(590, 122, "numDocs = 6", OK, 18)
    f.line(30, 168, 770, 168)
    f.note(30, 194, "Delete show 2 and show 6: two bits change. Nothing else on disk moves.", color=INK)
    f.note(30, 218, "After a merge both counts read 6, because the merged segment never copied them.")


@fig("lucene-segment", 520, "The five data structures inside one Lucene segment, each drawn in the shape of its data with the question it answers.")
def _(f):
    W, H = 240, 226
    def panel(col, row, color, name, q1, q2):
        x, y = 20 + col * (W + 20), 20 + row * (H + 20)
        f.rect(x, y, W, H, WHITE, color, 10, 2)
        f.head(x + 14, y + 24, name, color, 17)
        f.note(x + 14, y + H - 38, q1, 14, color=INK)
        f.note(x + 14, y + H - 19, q2, 14, color=INK)
        return x, y
    x, y = panel(0, 0, DICT, "Term dictionary", "Where is the posting list", "for \"stranger\"?")
    for i, t in enumerate(["season", "strang", "stranger", "thing"]):
        f.box(x + 14, y + 44 + i * 29, 110, 25, t, DICT, 14, solid=t == "stranger")
    f.arrow(x + 140, y + 48, x + 140, y + 156, MUTED)
    f.note(x + 152, y + 100, "sorted", 14)
    x, y = panel(1, 0, POST, "Postings", "Which shows contain", "\"season\"?")
    for i, (t, ds) in enumerate([("season", "12"), ("stranger", "1"), ("world", "3")]):
        yy = y + 62 + i * 38
        f.text(x + 14, yy, t, 14, "mono", color=MUTED)
        for j, d in enumerate(ds):
            f.box(x + 98 + j * 40, yy - 14, 34, 28, d, POST, 15, solid=i == 0)
    x, y = panel(2, 0, DOCV, "Doc values", "What is the release year", "of every matching show?")
    f.text(x + 34, y + 50, "doc", 14, color=MUTED, anchor="middle")
    f.text(x + 120, y + 50, "release_year", 14, "mono", color=MUTED, anchor="middle")
    for i, v in enumerate(["2022", "2023", "2022"]):
        f.text(x + 34, y + 78 + i * 31, str(i + 1), 15, "mono", anchor="middle")
        f.box(x + 72, y + 64 + i * 31, 96, 28, v, DOCV, 15)
    f.arrow(x + 190, y + 66, x + 190, y + 154, DOCV)
    x, y = panel(0, 1, STORE, "Stored fields", "What was the original", "title of show 1?")
    f.rect(x + 14, y + 46, 212, 106, TINT[STORE], STORE)
    f.head(x + 26, y + 68, "show 1")
    f.text(x + 26, y + 94, "Stranger Things", 15)
    f.text(x + 26, y + 114, "Season 4", 15)
    f.note(x + 26, y + 138, "compressed, verbatim", 14)
    x, y = panel(1, 1, VEC, "Vector index", "Which shows are closest", "in meaning to this one?")
    P = [(40, 78), (84, 54), (78, 118), (126, 90), (168, 58), (176, 128), (212, 92)]
    for a, b in [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 6), (1, 4)]:
        hot = (a, b) in ((0, 1), (1, 4), (4, 6))
        f.line(x + P[a][0], y + P[a][1], x + P[b][0], y + P[b][1], VEC if hot else LINE, 3 if hot else 1.5)
    for i, (px, py) in enumerate(P):
        f.circle(x + px, y + py, 9, VEC if i == 6 else TINT[VEC], VEC, 2)
    x, y = 20 + 2 * (W + 20), 20 + H + 20
    f.rect(x, y, W, H, "none", LINE, 10, 2, "6 5")
    f.head(x + 14, y + 24, "Remember the colours", size=17)
    for i, s in enumerate(["Each structure keeps its", "colour in every figure of", "this book. When you see", "amber, a query is in the", "term dictionary. When you", "see green, it is reading", "doc values."]):
        f.text(x + 14, y + 56 + i * 22, s, 15, color=MUTED)


@fig("term-query", 300, "On a string field only the exact bytes Netflix match. On a lower-casing text field, all three spellings meet at the same term.")
def _(f):
    qs = ["Netflix", "netflix", "NETFLIX"]
    f.head(30, 32, "string field")
    f.note(130, 32, "matched byte for byte")
    f.head(430, 32, "text field")
    f.note(514, 32, "lower-cased on both sides")
    for i, q in enumerate(qs):
        y = 90 + i * 62
        f.box(30, y - 17, 104, 34, q, INK)
        f.box(430, y - 17, 104, 34, q, INK)
        ok = i == 0
        f.line(136, y, 210, y, OK if ok else BAD, 2, None if ok else "5 5")
        (f.check if ok else f.cross)(228, y)
        f.arrow(538, y, 638, 152 + (i - 1) * 8, OK)
    f.arrow(244, 90, 276, 90, OK)
    f.box(280, 73, 104, 34, "Netflix", DICT, solid=True)
    f.box(642, 135, 104, 34, "netflix", DICT, solid=True)
    f.line(407, 20, 407, 246)
    f.note(280, 124, "the only term", 14)
    f.note(694, 186, "one shared term", 14, "middle")
    f.note(30, 274, "Left: a casing mismatch silently returns nothing. This is the usual \"why is my filter empty?\" bug.")


@fig("boolean", 270, "Ten shows, two terms: AND keeps documents in both lists, OR keeps documents in either, NOT removes the second list from the first.")
def _(f):
    A, B = {2, 5, 8}, {1, 2, 4, 5, 7, 9}
    rows = [("stranger", A, POST), ("thing", B, POST), ("AND", A & B, OK), ("OR", A | B, OK), ("NOT", A - B, OK)]
    why = [None, None, "in both", "in either", "stranger, minus thing"]
    for d in range(1, 11):
        f.text(150 + d * 40, 28, str(d), 14, "mono", color=MUTED, anchor="middle")
    f.note(30, 28, "Show")
    for i, (n, s, c) in enumerate(rows):
        y = 58 + i * 40 + (14 if i > 1 else 0)
        f.text(30, y, n, 16, "mono", i > 1, DICT if i < 2 else INK)
        for d in range(1, 11):
            on = d in s
            f.rect(133 + d * 40, y - 15, 34, 30, c if on else WHITE, c if on else LINE, 5)
        if why[i]:
            f.note(590, y, f"{why[i]}")
    f.line(30, 125, 770, 125)


@fig("phrase", 350, "Both shows contain both words, so AND accepts both. Only the show where things sits one position after stranger passes the phrase check.")
def _(f):
    f.head(30, 34, "Phrase query")
    f.chip(140, 34, '"stranger things"', INK)
    f.head(560, 34, "AND", anchor="middle")
    f.head(700, 34, "Phrase", anchor="middle")
    for k, (ts, ok, msg) in enumerate([(["stranger", "things", "season", "4"], True, "2 = 1 + 1, so the words are adjacent"),
                                      (["things", "got", "stranger"], False, "stranger is at 3 and things is at 1: wrong order, not adjacent")]):
        y = 104 + k * 122
        x, mid = 30, {}
        for n, t in enumerate(ts):
            hot = t in ("stranger", "things")
            w = text_width(t, 15, "mono") + 20
            f.box(x, y - 17, w, 34, t, POST if hot else None, solid=hot)
            f.text(x + w / 2, y + 32, str(n + 1), 15, "mono", True, POST if hot else MUTED, "middle")
            mid[t] = x + w / 2
            x += w + 8
        f.arrow(mid["stranger"], y - 20, mid["things"], y - 20, OK if ok else BAD, 2, bend=-10 if ok else 12)
        f.check(560, y)
        (f.check if ok else f.cross)(700, y)
        f.note(30, y + 58, msg)
    f.note(30, 326, "Every AND survivor needs its positions decoded. That extra step is what a phrase query costs.", color=INK)


@fig("prefix-walk", 390, "A prefix query seeks to the first term starting with strang, walks forward while the prefix matches, stops at strap, and merges the posting lists it collected.")
def _(f):
    f.chip(30, 40, "title:strang*", INK)
    f.head(290, 32, "Sorted term dictionary", DICT)
    ts = ["story", "strange", "strangelove", "strangely", "stranger", "strangers", "strap", "street"]
    P = {"strange": [3], "strangelove": [12], "strangely": [27], "stranger": [1, 3], "strangers": [8]}
    assert ts == sorted(ts)
    for i, t in enumerate(ts):
        y = 72 + i * 36
        hit = t in P
        f.box(290, y - 14, 140, 28, t, DICT if hit else None, 15, ink=INK if hit else MUTED)
        if hit:
            f.arrow(434, y, 464, y, POST)
            for j, d in enumerate(P[t]):
                f.box(470 + j * 40, y - 14, 34, 28, str(d), POST, 14)
    f.arrow(150, 60, 282, 106, DICT, 2.5, bend=8)
    f.head(60, 112, "1  Seek", DICT)
    f.note(60, 134, "straight to the prefix")
    f.arrow(268, 116, 268, 276, DICT, 2.5)
    f.head(60, 196, "2  Walk forward", DICT)
    f.note(60, 218, "while it still matches")
    f.cross(268, 288)
    f.head(60, 280, "3  Stop", BAD)
    f.note(60, 302, "\"strap\" does not match")
    f.path("M570 98C610 98 600 180 632 180C600 180 610 262 570 262", POST, 2)
    f.head(645, 142, "4  Merge", POST)
    docs = sorted({d for v in P.values() for d in v})
    for i, d in enumerate(docs):
        f.box(645 + (i % 3) * 40, 164 + (i // 3) * 36, 34, 28, str(d), POST, 14, solid=True)
    f.note(30, 368, "Terms are shown unstemmed. A stemmed field stores stems, so the walk would find fewer, shorter entries.")


@fig("wildcard-cost", 330, "How much of the dictionary each wildcard reads: a trailing wildcard about 50 terms, an embedded one about 5,000, a leading one all 10 million.")
def _(f):
    rows = [("strang*", "Seek to \"strang\"", .665, .012, "~50 terms", DICT), ("t?ings", "Seek to \"t\", test each", .70, .07, "~5,000 terms", DICT), ("*hings", "Nowhere to seek", 0, 1, "~10,000,000 terms", BAD)]
    X, W = 230, 370
    f.head(X, 32, "Term dictionary, a to z", DICT)
    f.head(620, 32, "Terms read")
    for i, (q, why, a, w, n, c) in enumerate(rows):
        y = 84 + i * 84
        f.chip(30, y - 8, q, INK, 17, 34)
        f.note(30, y + 24, why, 14)
        f.rect(X, y - 22, W, 40, WHITE, LINE, 6)
        f.rect(X + a * W, y - 22, max(w * W, 6), 40, c, c, 3 if w < 1 else 6)
        f.head(620, y - 2, n, c, 17)
    f.note(30, 310, "Shaded widths show where each scan starts and ends. They are not to scale: 50 of 10 million would be invisible.")


@fig("reversed-wildcard", 390, "Terms ending in hings are scattered through the normal dictionary. Reversed, they share the prefix sgnih and sit side by side.")
def _(f):
    base = ["crown", "nothings", "season", "stranger", "things", "washings", "world"]
    f.head(30, 32, "Normal terms", DICT)
    f.head(440, 32, "The same terms, reversed", DICT)
    f.chip(30, 66, "*hings", INK)
    f.chip(440, 66, "sgnih*", INK)
    rev = sorted(t[::-1] for t in base)
    hits = [i for i, t in enumerate(rev) if t.startswith("sgnih")]
    assert hits == list(range(hits[0], hits[0] + 3))
    for i, (a, b) in enumerate(zip(base, rev)):
        y = 108 + i * 34
        for x, t, hit in ((30, a, a.endswith("hings")), (440, b, b.startswith("sgnih"))):
            f.box(x, y - 13, 130, 26, t, DICT if hit else None, 15, solid=hit, ink=None if hit else MUTED)
    f.arrow(180, 96, 180, 324, BAD, 3)
    f.head(196, 198, "Read everything", BAD)
    f.note(196, 220, "matches are scattered")
    y0, y1 = 108 + hits[0] * 34, 108 + hits[-1] * 34
    f.arrow(590, y0 - 12, 590, y1 + 14, OK, 3)
    f.head(606, (y0 + y1) / 2 - 10, "Seek, walk, stop", OK)
    f.note(606, (y0 + y1) / 2 + 12, "matches are neighbours")
    f.line(408, 24, 408, 330)
    f.note(30, 364, "Reversing turns \"ends with\" into \"starts with\". The price is storing every term twice.", color=INK)


@fig("ngrams", 350, "The word crown is indexed as six n-grams, so a plain term query for row matches. Edge n-grams keep only the prefixes.")
def _(f):
    word, cw = "crown", 58
    def tiles(x0, y):
        for i, ch in enumerate(word):
            f.box(x0 + i * cw, y, cw - 6, 36, ch, STORE, 20, bold=True)
    f.head(30, 30, "N-grams, 3 to 6 letters")
    tiles(30, 48)
    grams = [(i, n) for i in range(5) for n in range(3, 7) if i + n <= 5]
    for k, (i, n) in enumerate(grams):
        g = word[i:i + n]
        f.box(30 + i * cw, 100 + k * 32, n * cw - 6, 26, g, DICT, 15, solid=g == "row")
    f.arrow(352, 100 + [word[i:i + n] for i, n in grams].index("row") * 32 + 13, 262, 100 + 3 * 32 + 13, OK, 2.5)
    f.chip(322, 178, "row", INK)
    f.head(446, 30, "Edge n-grams, from 1 letter")
    tiles(446, 48)
    for n in range(1, 6):
        f.box(446, 100 + (n - 1) * 32, n * cw - 6, 26, word[:n], DICT, 15)
    f.note(446, 282, "Prefixes only: right for")
    f.note(446, 303, "type-ahead, and smaller.")
    f.note(30, 326, "No wildcard at query time: \"row\" is already a term.", color=INK)


def lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1):
            q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]


@fig("fuzzy", 370, "Terms within one edit and two edits of the typo thinngs. Terms three or more edits away are never visited.")
def _(f):
    cx, cy = 270, 186
    f.circle(cx, cy, 165, TINT[DICT], DICT, 2)
    f.circle(cx, cy, 82, "#F7D3B0", DICT, 2)
    f.box(cx - 50, cy - 17, 100, 34, "thinngs", INK, 16, solid=True)
    pts = [("things", 1, 0, -50), ("thing", 2, -123, 0), ("tings", 2, 123, 0), ("thongs", 2, 0, 122), ("wings", 3, 212, 76), ("stranger", 7, -205, 118)]
    for t, d, dx, dy in pts:
        real = lev("thinngs", t)
        assert real == d or (d > 2 and real > 2), (t, real)
        out = real > 2
        w = text_width(t, 15, "mono") + 16
        f.box(cx + dx - w / 2, cy + dy - 14, w, 28, t, None if out else DICT, 15, ink=MUTED if out else INK, dash="3 3" if out else None)
    f.head(520, 60, "1 edit", DICT, 17)
    f.note(520, 84, "drop the extra n")
    f.head(520, 130, "2 edits", DICT, 17)
    f.note(520, 154, "the limit that ~2 sets")
    f.head(520, 212, "3 or more", MUTED, 17)
    f.note(520, 236, "outside, never visited")
    f.note(520, 296, "Short words have crowded", color=INK)
    f.note(520, 317, "circles, so ~2 on a 4-letter", color=INK)
    f.note(520, 338, "word matches far too much.", color=INK)


@fig("range-points", 390, "A numeric range query descends a tree of value blocks, taking blocks wholly inside the range and discarding blocks wholly outside.")
def _(f):
    f.chip(30, 36, "release_year:[2015 TO 2020]", INK)
    N = {"r": (400, 100, "1950-2026"), "a": (220, 180, "1950-2009"), "b": (580, 180, "2010-2026"),
         "c": (125, 268, "1950-1989"), "d": (300, 268, "1990-2009"), "e": (460, 268, "2010-2014"), "g": (590, 268, "2015-2020"), "h": (720, 268, "2021-2026")}
    E = [("r", "a", 0), ("r", "b", 1), ("a", "c", 0), ("a", "d", 0), ("b", "e", 0), ("b", "g", 1), ("b", "h", 0)]
    for p, c, on in E:
        f.line(N[p][0], N[p][1] + 17, N[c][0], N[c][1] - 17, OK if on else LINE, 3 if on else 1.5, None if on else "5 5")
    st = {"r": "open", "b": "open", "g": "take"}
    for k, (x, y, s) in N.items():
        v = st.get(k)
        f.box(x - 55, y - 17, 110, 34, s, OK if v else None, 15, solid=v == "take", ink=None if v == "take" else INK if v else MUTED, dash=None if v else "4 4")
    f.head(590, 306, "take the whole block", OK, 15, "middle")
    f.cross(44, 180)
    f.note(60, 180, "skip it all")
    f.note(30, 344, "The tree stores numbers in blocks by value, separate from the inverted index. Whole blocks are accepted", color=INK)
    f.note(30, 366, "or thrown away without looking at a single term. (Simplified: real leaves hold up to 512 values.)", color=INK)


@fig("query-map", 460, "Which structures each query type reads, as a grid of coloured dots.")
def _(f):
    cols = [("Term", "dictionary", DICT), ("Postings", "", POST), ("Positions", "", POST), ("Numeric", "points", INK), ("Doc", "values", DOCV), ("Vector", "index", VEC)]
    rows = ["Term", "AND / OR / NOT", "Phrase", "Prefix", "Wildcard", "Fuzzy", "Numeric range", "Sort, facet, function", "KNN"]
    use = [(0, 1), (0, 1), (0, 1, 2), (0, 1), (0, 1), (0, 1), (3,), (4,), (5,)]
    scans = {3, 4, 5}
    for j, (a, b, c) in enumerate(cols):
        x = 290 + j * 90
        if b:
            f.head(x, 26, a, c, 15, "middle")
            f.head(x, 45, b, c, 15, "middle")
        else:
            f.head(x, 36, a, c, 15, "middle")
    for i, n in enumerate(rows):
        y = 84 + i * 37
        if i % 2 == 0:
            f.rect(20, y - 18, 760, 37, WHITE, "none", 6)
        f.text(34, y, n, 16)
        for j, (_, _, c) in enumerate(cols):
            if j in use[i]:
                big = i in scans and j == 0
                f.circle(290 + j * 90, y, 14 if big else 9, c, c)
            else:
                f.circle(290 + j * 90, y, 2.5, LINE, LINE)
    f.circle(44, 432, 14, DICT, DICT)
    f.note(66, 432, "Large dot: reads a run of terms, not just one. That run is where the cost hides.", color=INK)


@fig("bm25-levers", 330, "Three BM25 curves: term frequency saturates, rare terms weigh more, and long documents are discounted.")
def _(f):
    PW, PH = 200, 150
    def plot(x0, title, xl, curves, xmax, ymax):
        y0 = 226
        f.head(x0, 32, title)
        f.line(x0, y0, x0 + PW, y0, INK)
        f.line(x0, y0, x0, y0 - PH, INK)
        for fn, c, dash in curves:
            pts = [(x0 + PW * i / 60, y0 - PH * fn(xmax * i / 60) / ymax) for i in range(61)]
            f.path("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts), c, 3, dash=dash)
        f.note(x0 + PW / 2, y0 + 18, xl, 14, "middle")
        return y0
    def legend(x, y, names):
        for i, (n, (c, dash)) in enumerate(zip(names, [(MUTED, None), (INK, None), (MUTED, "6 5")])):
            f.line(x - 30, y + i * 20, x - 8, y + i * 20, c, 3, dash)
            f.text(x, y + i * 20, n, 14)
    tf = lambda k: lambda t: t / (t + k)  # noqa: E731
    N = 1000
    idf = lambda s: math.log(1 + (N - s * N + .5) / (s * N + .5))  # noqa: E731
    ln = lambda b: lambda r: 2.2 / (1 + 1.2 * (1 - b + b * r))  # noqa: E731
    plot(40, "Repeats fade", "times the word appears", [(tf(.5), MUTED, None), (tf(1.2), INK, None), (tf(3), MUTED, "6 5")], 20, 1.05)
    legend(168, 158, ["k1 = 0.5", "1.2", "3"])
    plot(300, "Rare words win", "share of shows with the word", [(lambda s: idf(.01 + s * .98), DICT, None)], 1, idf(.01) * 1.05)
    f.text(322, 82, "mindhunter", 14, "mono", color=DICT)
    f.text(496, 204, "season", 14, "mono", color=DICT, anchor="end")
    plot(560, "Long text is discounted", "length, relative to average", [(ln(0), MUTED, "6 5"), (ln(.75), INK, None), (ln(1), MUTED, None)], 4, 2.3 * 1.15)
    legend(684, 72, ["b = 1", "0.75", "0"])
    for x, a, b in ((40, "Smaller k1 flattens sooner:", "word 10 barely beats word 5."), (300, "One rare match says more", "than ten common ones."), (560, "At b = 0 length is ignored.", "At b = 1 it counts fully.")):
        f.note(x, 278, a, 15, color=INK)
        f.note(x, 299, b, 15, color=INK)


@fig("engine-decision", 480, "A ladder of questions that ends at Solr only when transactions, vectors alone, small Postgres search and log analytics have been ruled out.")
def _(f):
    qs = [("Is it mainly transactions and exact lookups?", "Relational database", INK),
          ("Only similarity of meaning, never keywords?", "Dedicated vector database", INK),
          ("One Postgres table, a few million rows, no facets?", "Postgres full-text search", INK),
          ("Logs, metrics, observability?", "OpenSearch or Elasticsearch", INK)]
    for i, (q, a, c) in enumerate(qs):
        y = 44 + i * 90
        f.box(30, y - 24, 400, 48, q, None, 16, "sans")
        f.arrow(434, y, 516, y, OK, 2.5)
        f.text(472, y - 14, "yes", 15, bold=True, color=OK, anchor="middle")
        f.box(522, y - 24, 248, 48, a, c, 16, "sans", True)
        f.arrow(230, y + 26, 230, y + 64, MUTED, 2.5)
        f.text(246, y + 45, "no", 15, bold=True, color=MUTED)
    y = 412
    f.rect(30, y - 8, 740, 58, INK, INK, 10)
    f.text(400, y + 11, "Solr territory", 18, bold=True, color=WHITE, anchor="middle")
    f.text(400, y + 34, "facets, tuned relevance, hybrid lexical and vector search, tens of millions of documents", 15, color=WHITE, anchor="middle")
