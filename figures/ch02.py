"""Chapter 2 figures."""
from kit import BAD, DICT, DOCV, INK, LINE, MUTED, PAPER, STORE, TINT, WHITE, figure

fig = lambda name, h, alt, w=800: figure("02-indexing", name, w, h, alt)  # noqa: E731


@fig("collection-anatomy", 370, "The app talks to one collection called shows. Inside, documents are split across two shards, and each shard is copied to two replicas.")
def _(f):
    f.box(20, 165, 90, 44, "Your app", INK, 16, "sans", True, solid=True)
    f.arrow(114, 187, 164, 187, INK, 2.5)
    f.rect(170, 20, 610, 330, WHITE, INK, 12, 2)
    f.head(188, 44, "Collection: shows")
    f.note(336, 44, "the only name your code uses")
    for k, ids in enumerate((["ST-001", "BB-001", "TC-001"], ["SG-001", "OZ-001", "MH-001"])):
        y = 66 + k * 142
        f.rect(186, y, 578, 130, PAPER, LINE, 10, 2)
        f.head(200, y + 22, f"Shard {k + 1}")
        f.note(264, y + 22, "half of the documents")
        for r in range(2):
            x = 200 + r * 282
            f.rect(x, y + 42, 268, 76, TINT[STORE], STORE, 8)
            f.text(x + 12, y + 60, f"Replica {r + 1}: a full Lucene index", 15)
            for j, d in enumerate(ids):
                f.box(x + 12 + j * 82, y + 78, 76, 28, d, None, 15)


@fig("doc-granularity", 330, "Three ways to model a show: one document per show, one per episode, or a show document with episode documents nested inside.")
def _(f):
    cols = [("One per show", ["Result is a show card.", "Smallest index."]),
            ("One per episode", ["Result is an episode.", "10 to 100 times the docs."]),
            ("Show with episodes", ["Both, in one query.", "Any edit rewrites the block."])]
    for i, (t, ls) in enumerate(cols):
        x = 20 + i * 260
        f.rect(x, 20, 240, 290, WHITE, LINE, 10, 2)
        f.head(x + 16, 46, t, size=17)
        for j, s in enumerate(ls):
            f.note(x + 16, 264 + j * 22, s, color=INK)
    f.box(50, 130, 180, 44, "Stranger Things", STORE, 16, "sans")
    for j in range(4):
        f.box(310, 72 + j * 42, 180, 34, f"S04E0{j + 1}", STORE, 15)
    f.rect(558, 70, 204, 170, TINT[STORE], STORE, 8, 2)
    for j in range(3):
        f.box(578, 82 + j * 36, 164, 30, f"S04E0{j + 1}", None, 15)
    f.box(570, 194, 180, 34, "Stranger Things", None, 15, "sans", True)


@fig("indexing-pipeline", 400, "A document travels from the source system through SolrJ, the update chain and analysis into a memory buffer. A soft commit makes it visible and a hard commit makes the segment durable.")
def _(f):
    st = [("Source data", ["database row"]), ("SolrJ", ["SolrInput-", "Document"]), ("Update chain", ["defaults, dedupe"]), ("Analysis", ["text to terms"])]
    for i, (t, ls) in enumerate(st):
        x = 20 + i * 196
        f.card(x, 24, 172, 84, t, ls, DICT if t == "Analysis" else None, align="middle")
        if i:
            f.arrow(x - 22, 66, x - 4, 66)
    f.arrow(694, 110, 694, 150)
    f.card(592, 154, 190, 76, "Memory buffer", ["not searchable yet"], STORE, align="middle")
    f.card(330, 154, 190, 76, "Transaction log", ["survives a crash"], None, align="middle")
    f.arrow(610, 110, 500, 150, MUTED, dash="5 5")
    f.arrow(640, 234, 560, 286, INK, 2.5)
    f.arrow(734, 234, 734, 286, INK, 2.5)
    f.card(330, 290, 270, 88, "Soft commit: visible", ["a new searcher opens", "queries now see the show"], INK, align="middle")
    f.card(620, 290, 162, 88, "Hard commit", ["durable: segment", "synced to disk"], INK, align="middle")
    f.head(24, 176, "Two different promises")
    for i, s in enumerate(["Visible means a query can find it.", "Durable means a crash can't lose", "it, even without the log.", "Each has its own commit, on its", "own schedule."]):
        f.note(24, 204 + i * 22, s)


@fig("field-properties", 340, "One title field can feed three structures: indexed makes it searchable, stored makes it returnable, and docValues makes it sortable and facetable.")
def _(f):
    f.card(20, 130, 150, 70, "title", ["Stranger Things"], INK, align="middle")
    rows = [("indexed=true", DICT, "Terms and postings", "So you can search it"), ("stored=true", STORE, "Stored fields", "So you can return it"), ("docValues=true", DOCV, "Doc values", "So you can sort and facet")]
    for i, (p, c, s, why) in enumerate(rows):
        y = 58 + i * 106
        f.arrow(174, 165, 226, y, c, 2.5)
        f.box(232, y - 20, 160, 40, p, c, 16, solid=True)
        f.arrow(396, y, 434, y, c, 2.5)
        f.rect(440, y - 40, 340, 80, WHITE, c, 8, 2)
        f.head(456, y - 20, s, c)
        f.note(456, y + 2, why, color=INK)
    for j, t in enumerate(["stranger", "thing"]):
        f.box(456 + j * 96, 74, 90, 20, t, DICT, 14)
    f.box(456, 180, 200, 20, '"Stranger Things"', STORE, 14)
    f.box(456, 286, 200, 20, "doc 1: Stranger Things", DOCV, 14)


@fig("analyzer-chain", 410, "The title The Crown's Strange Things passes through five analysis stages. Each stage changes something, and three terms come out.")
def _(f):
    stages = [("Input", None, None), ("Tokenizer", "split into words", ["The", "Crown's", "Strange", "Things"]),
              ("Possessive filter", "strip 's", ["The", "Crown", "Strange", "Things"]),
              ("Lower-case filter", "fold case", ["the", "crown", "strange", "things"]),
              ("Stop filter", "drop common words", [None, "crown", "strange", "things"]),
              ("Porter stemmer", "cut to the stem", [None, "crown", "strang", "thing"])]
    xs = [240, 340, 470, 600]
    prev = None
    for i, (n, why, ts) in enumerate(stages):
        y = 36 + i * 62
        f.head(20, y - (10 if why else 0), n)
        if why:
            f.note(20, y + 11, why)
        if ts is None:
            f.text(240, y, "The Crown's Strange Things", 18)
        else:
            for j, t in enumerate(ts):
                if t is None:
                    f.rect(xs[j], y - 15, 80, 30, WHITE, BAD, dash="4 4")
                    if prev and prev[j]:
                        f.cross(xs[j] + 40, y, s=.8)
                    continue
                new = prev is not None and prev[j] != t
                f.box(xs[j], y - 15, 110 if j else 80, 30, t, DICT if new or i == 5 else None, 15, bold=new)
        prev = ts
        if i < 5:
            f.arrow(752, y + 16, 752, y + 48, MUTED)
    f.note(240, 388, "Amber marks what a stage changed. The last row is what the index stores.", color=INK)


@fig("copy-field", 300, "One incoming title is copied into three fields: a stemmed field for search, a string field for sorting, and a catch-all field.")
def _(f):
    f.card(20, 115, 170, 70, "You send", ["Stranger Things"], INK, align="middle")
    rows = [("title", "text_en", ["stranger", "thing"], "search by word", DICT), ("title_str", "string", ["Stranger Things"], "sort, facet, exact filter", DOCV), ("text_all", "text_en", ["stranger", "thing", "duffer", "..."], "search everything at once", DICT)]
    for i, (n, ty, ts, why, c) in enumerate(rows):
        y = 56 + i * 94
        f.arrow(194, 150, 250, y, MUTED if i else INK, 2.5, dash=None if i == 0 else "6 5")
        f.rect(256, y - 38, 524, 76, WHITE, LINE, 8)
        f.text(272, y - 16, n, 16, "mono", True)
        f.note(272, y + 12, ty)
        x = 384
        for t in ts:
            x = f.chip(x, y - 14, t, c, 15) + 6
        f.note(384, y + 20, why, color=INK)
    f.note(20, 232, "Dashed: copyField", color=MUTED)


@fig("synonyms-query-time", 330, "Synonyms applied at index time force a full reindex on every edit. Applied at query time, an edit needs only a reload.")
def _(f):
    f.head(20, 30, "Someone adds a synonym:")
    f.chip(222, 30, "got = game of thrones", INK)
    f.rect(20, 60, 370, 250, WHITE, BAD, 10, 2)
    f.head(36, 86, "Expanded at index time", BAD, 17)
    for r in range(4):
        for c in range(9):
            f.rect(38 + c * 37, 108 + r * 26, 31, 20, TINT[BAD], BAD, 3)
    f.note(36, 238, "The synonym is baked into every", color=INK)
    f.note(36, 260, "document, so every document has to", color=INK)
    f.note(36, 282, "be indexed again.", color=INK)
    f.rect(410, 60, 370, 250, WHITE, INK, 10, 2)
    f.head(426, 86, "Expanded at query time", INK, 17)
    f.chip(426, 138, "got", INK)
    f.arrow(474, 138, 506, 138)
    f.chip(512, 122, "got", DICT)
    f.chip(512, 156, "game of thrones", DICT)
    f.note(426, 206, "Documents are untouched.", color=INK)
    f.note(426, 238, "Edit the file, reload the collection,", color=INK)
    f.note(426, 260, "and the next query uses it.", color=INK)


@fig("partial-update-dispatch", 420, "How Solr picks an update path: no modifiers means full replacement, eligible docValues-only fields mean in-place, and anything else falls back to an atomic reindex.")
def _(f):
    f.ladder([(["No modifiers such as set or inc?"], ["Full replacement", "reindexes the whole document"]),
              (["Is every touched field numeric, docValues only,", "single-valued, not indexed, not stored?"], ["In-place update", "rewrites one doc-values column"])],
             ("Atomic update", "fetch the old document, merge your change, reindex the whole thing"))
    f.head(30, 286, "The trap", BAD)
    for i, s in enumerate(["Falling through to atomic is silent. The response looks the same, but a counter bump now",
                           "re-analyzes every field. Send update.partial.requireInPlace=true and Solr rejects the",
                           "update instead of quietly taking the slow path."]):
        f.note(30, 312 + i * 24, s, color=INK)
    f.note(30, 396, "A version check (section 2.8.3) can be added to any of the three.")


@fig("update-cost", 350, "What you send and what Solr rewrites for the three update types. Atomic saves sending, but only in-place saves rewriting.")
def _(f):
    f.head(250, 30, "You send")
    f.head(520, 30, "Solr rewrites")
    rows = [("Full", 10, 10, "whole document"), ("Atomic", 1, 10, "whole document"), ("In-place", 1, 1, "one value")]
    for i, (n, s, r, t) in enumerate(rows):
        y = 78 + i * 82
        f.head(20, y, n, size=18)
        for x0, k in ((250, s), (520, r)):
            for c in range(10):
                on = c < k
                col = DOCV if (n == "In-place") else STORE
                f.rect(x0 + (c % 5) * 42, y - 24 + (c // 5) * 26, 36, 21, col if on else WHITE, col if on else LINE, 4)
        f.note(110, y, t)
    f.line(20, 296, 780, 296)
    f.note(20, 322, "Each square is one field. Atomic updates save you typing, not Solr work. In-place touches a single green doc value.", 14, color=INK)


@fig("atomic-update-sequence", 460, "An atomic update on the shard leader: look up the current document, merge the change, re-analyze every field, write the whole document, then forward it to replicas.")
def _(f):
    f.seq([(100, "SolrJ"), (330, "Shard leader"), (550, "Log and index"), (720, "Replicas")],
          [(0, 1, 'id, rating: {"set": 8.9}'), (1, 2, "fetch current doc", STORE), (2, 1, "all fields", STORE, "6 5"),
           (1, None, "merge your one change"), (1, None, "re-run every analyzer", DICT), (1, 2, "write whole new doc", STORE),
           (1, 3, "forward the merged document", INK), (1, 0, "200 OK", INK, "6 5")], step=43, hw=62)
    f.note(400, 438, "The old version is only marked deleted. A later merge removes it.", anchor="middle")


@fig("optimistic-concurrency", 415, "Two writers read version 41. The first write succeeds and moves the document to version 42. The second is rejected with 409, rereads and retries.")
def _(f):
    f.seq([(130, "Writer A"), (400, "Solr: ST-001"), (670, "Writer B")],
          [(1, 0, "rating 8.7, version 41", STORE), (1, 2, "rating 8.7, version 41", STORE), (0, 1, "set 8.9 if version is 41"), (1, None, "accepted: now version 42"),
           (2, 1, "set 9.0 if version is 41", BAD), (1, 2, "409 Conflict", BAD, "6 5"), (2, 1, "reread, then set 9.0 if version is 42")], step=43, hw=74)
    f.note(400, 394, "Without the version check, B would silently overwrite A.", anchor="middle", color=INK)


@fig("nested-block", 330, "Child episodes are stored directly before their parent show. The which filter marks parent positions, so a matching child leads straight to the next parent.")
def _(f):
    f.head(20, 32, "Order on disk: children first, then their parent")
    docs = [("E01", "8.6", 0), ("E02", "9.1", 0), ("E03", "8.4", 0), ("ST-001", "", 1), ("E01", "7.9", 0), ("E02", "8.2", 0), ("BRG-001", "", 1)]
    for i, (n, r, p) in enumerate(docs):
        x = 20 + i * 110
        hit = r == "9.1"
        f.rect(x, 66, 100, 62, STORE if p else (INK if hit else WHITE), STORE if p else (INK if hit else LINE), 8, 2)
        ink = WHITE if p or hit else INK
        f.text(x + 50, 86, n, 16, "mono", True, ink, "middle")
        f.text(x + 50, 110, "parent" if p else f"rated {r}", 15, color=ink, anchor="middle")
        f.box(x + 32, 150, 36, 32, str(p), STORE if p else None, 16, bold=True)
    f.arrow(180, 62, 398, 62, INK, 2.5, bend=-8)
    f.note(20, 206, "which=doc_type_s:show gives this row of bits. It must mark every parent, never your search terms.", color=INK)
    f.line(20, 230, 780, 230)
    f.head(20, 256, "{!parent}")
    f.note(110, 256, "finds an episode rated 9 or more, then walks right to the next 1: ST-001.", color=INK)
    f.head(20, 286, "{!child}")
    f.note(110, 286, "starts from a matching show and returns the episodes to its left.", color=INK)


@fig("blue-green-reindex", 400, "Blue-green reindex in three steps: the alias serves v1, v2 is built alongside, then the alias is moved to v2 in one step while v1 is kept for rollback.")
def _(f):
    ts = [("1  Stable", 1, 0, 0), ("2  Build beside it", 1, 1, 0), ("3  Swap the alias", 1, 1, 1)]
    for i, (t, a, b, sw) in enumerate(ts):
        x = 20 + i * 260
        f.rect(x, 20, 240, 300, WHITE, LINE, 10, 2)
        f.head(x + 14, 44, t, size=17)
        f.box(x + 70, 64, 100, 32, "Your app", None, 15, "sans")
        f.arrow(x + 120, 98, x + 120, 126)
        f.box(x + 55, 130, 130, 34, "alias: shows", INK, 15, solid=True)
        f.box(x + 14, 226, 100, 42, "shows_v1", STORE if not sw else None, 15, bold=True, dash="5 4" if sw else None)
        if b:
            f.box(x + 126, 226, 100, 42, "shows_v2", STORE, 15, bold=True)
        tx = x + (176 if sw else 64)
        f.arrow(x + 120, 166, tx, 222, INK, 3)
    f.note(34, 292, "All traffic on v1", color=INK)
    f.note(294, 292, "Fill v2, check it", color=INK)
    f.note(554, 292, "Keep v1 for rollback", color=INK)
    f.note(20, 350, "The app only ever says \"shows\". Step 3 is one CREATEALIAS call, so no request sees a half-built index,", color=INK)
    f.note(20, 374, "and pointing the alias back at shows_v1 undoes it.", color=INK)


@fig("reindex-decision-tree", 480, "Decision ladder for schema changes: query-time changes need a reload, unused new fields need nothing, and otherwise reindex from the system of record if you can.")
def _(f):
    f.ladder([("Does it only affect queries?", ["Reload, no reindex", "synonyms, handlers, parsers"]),
              ("Is it a new field nothing copies into?", ["No reindex needed", "old documents just lack it"]),
              ("Can you re-read the original source?", ["Reindex from the source", "then swap the alias"]),
              ("Is every field stored or in doc values?", ["REINDEXCOLLECTION", "or a cursorMark copy, then swap"])],
             ("Stop: Solr can't rebuild this", "recover the original data first, because copying from the index would lose fields"), step=100, y0=46)


@fig("commit-timeline", 340, "Over one minute, soft commits every five seconds make new documents visible, and one hard commit at sixty seconds makes them durable and rolls the log.")
def _(f):
    X = lambda s: 130 + s * 10.4  # noqa: E731
    f.line(X(0), 70, X(60), 70, INK, 2)
    for s in range(0, 61, 10):
        f.line(X(s), 65, X(s), 75, INK, 2)
        f.text(X(s), 48, f"{s} s", 15, color=MUTED, anchor="middle")
    f.head(20, 112, "Soft commit")
    f.note(20, 132, "every 5 s")
    for s in range(5, 61, 5):
        f.circle(X(s), 118, 9, INK, INK)
    f.head(20, 180, "Hard commit")
    f.note(20, 200, "every 60 s")
    f.rect(X(60) - 12, 172, 24, 24, INK, INK, 4)
    f.head(20, 250, "Log grows")
    f.path(f"M{X(0)} 270L{X(60)} 222L{X(60)} 270Z", STORE, 1.5, TINT[STORE])
    f.text(X(27), 260, "replayed after a crash", 15, color=STORE, anchor="start")
    f.note(20, 304, "A new show is searchable within 5 seconds. It is already in the log, and the hard commit moves it", color=INK)
    f.note(20, 326, "into a synced segment so the log can start afresh.", color=INK)
