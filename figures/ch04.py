"""Chapter 4 figures."""
from kit import BAD, INK, LINE, MUTED, PAPER, POST, STORE, TINT, WHITE, figure

fig = lambda name, h, alt, w=800: figure("04-solrcloud", name, w, h, alt)  # noqa: E731


@fig("solrcloud-topology", 420, "SolrJ sends requests straight to three Solr nodes. The nodes keep shared cluster state in a ZooKeeper ensemble, which never handles documents.")
def _(f):
    f.box(300, 16, 200, 40, "CloudSolrClient", INK, 16, "sans", True, solid=True)
    f.note(516, 36, "learns the layout, then goes direct")
    for i, reps in enumerate([[("shard1", 1), ("shard2", 0)], [("shard1", 0), ("shard2", 1)], [("shard1", 0), ("shard2", 0)]]):
        x = 20 + i * 260
        f.arrow(400 + (i - 1) * 60, 60, x + 120, 104, INK, 2.5)
        f.rect(x, 108, 240, 130, WHITE, INK, 10, 2)
        f.head(x + 14, 130, f"solr-{i}")
        for j, (s, lead) in enumerate(reps):
            f.box(x + 14, 148 + j * 42, 212, 34, f"{s}  {'leader' if lead else 'replica'}", STORE, 15, bold=bool(lead), solid=bool(lead))
        f.line(x + 120, 242, x + 120, 282, MUTED, 2, "5 5")
    f.rect(20, 286, 760, 74, PAPER, MUTED, 10, 2, "6 5")
    f.head(36, 308, "ZooKeeper")
    f.note(36, 336, "who is alive, who leads which shard, and the configsets")
    for i in range(3):
        f.box(520 + i * 84, 304, 74, 38, f"zk-{i}", None, 15)
    f.note(20, 392, "Documents and queries take the solid arrows. ZooKeeper only holds the map, so it stays small and must stay fast.", 14.5, color=INK)


@fig("replica-types", 350, "NRT replicas analyze and index every document themselves. TLOG replicas keep a log and copy finished segments. PULL replicas only copy segments.")
def _(f):
    f.head(20, 30, "What each follower does when the leader gets a write")
    rows = [("NRT", ["receives the document", "logs it", "analyzes and indexes it"], "can lead", "fresh in seconds, most CPU"), ("TLOG", ["receives the document", "logs it", "copies finished segments"], "can lead", "saves CPU, slightly behind"), ("PULL", [None, None, "copies finished segments"], "never leads", "cheapest, search only")]
    for i, (n, st, lead, why) in enumerate(rows):
        y = 84 + i * 84
        f.box(20, y - 26, 70, 52, n, INK, 17, bold=True, solid=True)
        for j, s in enumerate(st):
            x = 104 + j * 178
            w = 168 if j != 1 else 90
            x = [104, 282, 382][j]
            w = [168, 90, 190][j]
            if s:
                hot = s.startswith("analyzes")
                f.box(x, y - 20, w, 40, s, STORE if not hot else None, 15, "sans", hot, solid=False)
            else:
                f.rect(x, y - 20, w, 40, "none", LINE, 6, dash="5 5")
        f.head(588, y - 10, lead, BAD if lead.startswith("never") else INK)
        f.note(588, y + 13, why, 14)
    f.note(20, 312, "Analysis is the costly step. NRT pays for it on every copy, while TLOG and PULL let the leader do it once.", color=INK)
    f.note(20, 334, "Without a log there is nothing to replay, which is why a PULL replica can't become leader.", color=INK)


@fig("document-routing", 340, "A plain id is hashed whole, so related shows scatter. With a prefix, the first half of the hash comes from the prefix, so shows sharing it land together.")
def _(f):
    f.head(20, 30, "Plain ids scatter")
    f.head(420, 30, "A shared prefix keeps them together")
    for x, ids, dest in ((20, ["TM-001", "AND-001"], [1, 0]), (420, ["STAR-WARS!TM-001", "STAR-WARS!AND-001"], [1, 1])):
        w = 100 if x == 20 else 176
        for i, d in enumerate(ids):
            y = 76 + i * 60
            f.box(x, y - 18, w, 36, d, STORE, 15)
            f.arrow(x + w + 4, y, x + 256, 76 + dest[i] * 60 - (10 if dest == [1, 1] and not i else 0), INK, 2.5)
        for s in range(2):
            on = s in dest
            f.box(x + 262, 54 + s * 60, 90, 44, f"shard{s + 1}", INK if on else None, 15, bold=True, solid=on, ink=None if on else MUTED)
    f.line(396, 20, 396, 170)
    f.head(20, 206, "How the 32-bit hash is built")
    f.rect(20, 224, 370, 40, TINT[INK], INK, 6)
    f.rect(394, 224, 386, 40, WHITE, LINE, 6)
    f.text(205, 244, "upper 16 bits: hash of STAR-WARS", 15, anchor="middle")
    f.text(587, 244, "lower 16 bits: hash of TM-001", 15, anchor="middle")
    f.note(20, 294, "Shards own ranges of this number, so the upper bits decide the shard. Collapsing needs a group", color=INK)
    f.note(20, 316, "to live on one shard, and a shared prefix puts it there.", color=INK)


@fig("leader-election", 400, "Replicas queue for leadership before anything fails, each watching the one ahead. When the leader's session ends, the next in line is notified, syncs and takes over.")
def _(f):
    f.head(20, 28, "Before: every replica already has a ticket")
    f.head(20, 166, "Leader crashes: its ticket disappears")
    f.head(20, 304, "After: next in line takes over")
    for k, y in enumerate((48, 186, 324)):
        for i, n in enumerate("ABC"):
            x = 60 + i * 250
            if k == 2 and i == 0:
                continue
            dead = k == 1 and i == 0
            lead = (k == 0 and i == 0) or (k == 2 and i == 1)
            role = "gone" if dead else "leader" if lead else "waiting"
            f.rect(x, y, 170, 60, INK if lead else WHITE, BAD if dead else INK, 8, 2, "5 4" if dead else None)
            ink = WHITE if lead else BAD if dead else INK
            f.text(x + 14, y + 20, f"Node {n}", 16, bold=True, color=ink)
            f.text(x + 14, y + 42, f"n_000{i + 1}", 15, "mono", color=ink)
            f.text(x + 156, y + 20, role, 15, color=ink, anchor="end")
            if i and not (k == 2 and i == 1):
                hot = k == 1 and i == 1
                a, b = (x - 74, x - 4) if hot else (x - 4, x - 74)
                f.arrow(a, y + 30, b, y + 30, BAD if hot else MUTED, 2.5 if hot else 2)
                f.text(x - 39, y + 14, "alert!" if hot else "watch", 14, color=BAD if hot else MUTED, anchor="middle")
    f.note(20, 128, "Each watches only the ticket ahead of its own, so a crash wakes one node, not all of them.", color=INK)
    f.note(20, 266, "B compares its log with C (peer sync) to be sure nothing is missing, then registers as leader.", color=INK)
    f.note(60, 344, "A rejoins at the", color=MUTED)
    f.note(60, 366, "back of the queue.", color=MUTED)


@fig("replica-recovery", 330, "A replica goes from down to recovering to active. A small gap is closed from a peer's log, and a large gap needs a full copy of the index. After repeated failures it stops in the state recovery failed.")
def _(f):
    f.box(20, 60, 130, 56, "DOWN", BAD, 16, bold=True)
    f.box(270, 60, 170, 56, "RECOVERING", None, 16, bold=True)
    f.box(620, 60, 150, 56, "ACTIVE", INK, 16, bold=True, solid=True)
    f.box(270, 200, 170, 56, "RECOVERY_FAILED", BAD, 15, bold=True)
    f.arrow(154, 88, 264, 88, INK, 2.5)
    f.text(209, 72, "node is back", 15, anchor="middle")
    f.arrow(444, 88, 614, 88, INK, 2.5)
    f.text(529, 72, "caught up", 15, anchor="middle")
    f.arrow(355, 120, 355, 194, BAD, 2.5)
    f.text(343, 158, "gave up after many retries", 15, color=BAD, anchor="end")
    f.note(270, 274, "needs a person", color=BAD)
    f.path("M695 56C695 10 85 10 85 52", BAD, 2, dash="6 5")
    f.arrow(85, 48, 85, 56, BAD, 2)
    f.text(390, 40, "node lost", 15, color=BAD, anchor="middle")
    f.head(560, 156, "Two ways to catch up")
    f.note(560, 182, "Missed a few updates:", color=INK)
    f.note(560, 204, "replay them from a peer's log.")
    f.note(560, 232, "Missed too many:", color=INK)
    f.note(560, 254, "copy the leader's whole index.")
    f.note(20, 300, "Only ACTIVE replicas serve queries, so users never see the stale copy while it recovers.", color=INK)


@fig("distributed-query", 540, "A two-phase distributed query. First every shard returns only ids and scores. The aggregator merges them, then fetches full documents just for the winners.")
def _(f):
    f.seq([(90, "Client"), (290, "Any node"), (500, "Shard 1"), (690, "Shard 2")],
          [(0, 1, "q=stranger, rows=3"), (1, 2, "top 3 ids and scores?", POST), (1, 3, "the same question, in parallel", POST), (2, 1, "ST 9.1, BM 5.8, WW 4.0", POST, "6 5"), (3, 1, "SVR 6.3, OZ 2.2, TC 1.2", POST, "6 5"),
           (1, None, "merge: ST, SVR, BM"), (1, 2, "ST and BM in full, please", STORE), (1, 3, "SVR in full, please", STORE), (2, 1, "2 shows", STORE, "6 5"), (3, 1, "1 show", STORE, "6 5"), (1, 0, "3 shows", INK, "6 5")], step=39, hw=66)
    f.note(400, 518, "Six small rows travel first and three full documents second, instead of six full documents.", anchor="middle", color=INK)


@fig("scaling-shards-replicas", 360, "Adding shards splits the documents so each piece is smaller. Adding replicas copies them so more queries can run at once.")
def _(f):
    f.head(20, 30, "Too much data: add shards", size=17)
    f.head(420, 30, "Too many queries: add replicas", size=17)
    f.box(30, 60, 330, 44, "50M shows", STORE, 16, "sans")
    f.arrow(195, 110, 195, 142, INK, 3)
    for i in range(3):
        f.box(30 + i * 113, 148, 104, 44, "17M", STORE, 16, "sans")
    f.box(490, 60, 220, 44, "50M shows", STORE, 16, "sans")
    f.arrow(600, 110, 600, 142, INK, 3)
    for i in range(3):
        f.box(430 + i * 116, 148, 108, 44, "50M", STORE, 16, "sans")
    f.line(396, 20, 396, 296)
    f.note(30, 224, "Each query visits all three pieces.", color=INK)
    f.note(30, 246, "Each piece has a third of the work.", color=INK)
    f.note(30, 274, "Helps: size, indexing, slow queries.")
    f.note(430, 224, "Each query visits one copy.", color=INK)
    f.note(430, 246, "Three times as many can run.", color=INK)
    f.note(430, 274, "Helps: throughput, availability.")
    f.note(20, 324, "Extra shards are not free: every query now waits for the slowest one and pays to merge.", color=INK)
    f.note(20, 346, "Start with one shard, and split when your own tests say so.", color=INK)


@fig("k8s-operator-topology", 366, "You apply a SolrCloud resource. The operator watches it and creates a StatefulSet of Solr pods with their own disks, and connects them to ZooKeeper.")
def _(f):
    f.card(20, 24, 170, 70, "SolrCloud", ["what you want: 3 nodes"], INK, align="middle")
    f.card(290, 24, 190, 70, "Solr Operator", ["compares and corrects"], INK, align="middle", solid=True)
    f.arrow(284, 48, 196, 48, INK, 2.5)
    f.text(240, 32, "watches", 15, anchor="middle")
    f.arrow(385, 98, 385, 132, INK, 2.5)
    f.text(397, 114, "creates", 15)
    f.rect(20, 136, 560, 150, WHITE, INK, 10, 2)
    f.head(36, 158, "StatefulSet")
    f.note(140, 158, "stable names, one disk each")
    for i in range(3):
        x = 36 + i * 180
        f.box(x, 176, 168, 40, f"solr-{i}", STORE, 16, bold=True, solid=True)
        f.line(x + 84, 218, x + 84, 232, STORE, 2)
        f.box(x + 24, 234, 120, 34, "disk (PVC)", STORE, 15, "sans")
    f.card(620, 136, 160, 60, "Your app", ["via the service"], None, align="middle")
    f.arrow(616, 172, 586, 190, INK, 2.5)
    f.card(620, 226, 160, 60, "ZooKeeper", ["runs separately"], None, align="middle", dash="6 5")
    f.arrow(584, 250, 616, 254, MUTED, 2, dash="5 5")
    f.note(20, 320, "Edit the resource and the operator does the rest: rolling restarts one pod at a time, new nodes, TLS mounts.", color=INK)
    f.note(20, 342, "A restarted pod keeps its name and its disk, so it catches up from a peer rather than copying everything.", color=INK)



@fig("security-layers", 296, "A request passes four gates: network, TLS, authentication and authorization. Each stops a different attacker, and authorization lets unmatched requests through by default.")
def _(f):
    g = [("Network", "Can you reach", "port 8983?", "firewall"), ("TLS", "Can anyone", "read this?", "encryption"), ("Authentication", "Who are you?", "", "401 if unknown"), ("Authorization", "May you do", "this?", "403 if forbidden")]
    f.arrow(12, 90, 40, 90, INK, 3)
    for i, (t, a, b, r) in enumerate(g):
        x = 46 + i * 168
        f.card(x, 30, 140, 120, t, [a, b] if b else [a], INK, align="middle")
        f.note(x + 70, 172, r, 15, "middle", BAD if i > 1 else MUTED)
        f.arrow(x + 143, 90, x + 165, 90, INK, 3)
    f.box(720, 66, 64, 48, "Solr", STORE, 17, "sans", True, solid=True)
    f.head(20, 212, "The last gate lets unknown requests through", BAD)
    f.note(20, 238, "A request that no rule matches is allowed for anyone who is signed in.", color=INK)
    f.note(20, 270, "A new Solr listens only on its own machine. The other three gates are open until you close them.")


@fig("memory-split", 320, "A 64 GB server split into a 12 GB Java heap for caches, sorting, facet counts and indexing, and about 50 GB that the operating system uses to keep index files in memory.")
def _(f):
    f.head(20, 28, "One server, 64 GB of memory")
    f.rect(20, 50, 190, 84, INK, INK, 8)
    f.text(115, 80, "Java heap", 17, bold=True, color=WHITE, anchor="middle")
    f.text(115, 106, "12 GB", 16, "mono", color=WHITE, anchor="middle")
    f.rect(218, 50, 562, 84, TINT[STORE], STORE, 8, 2)
    f.text(499, 80, "File cache", 17, bold=True, anchor="middle")
    f.text(499, 106, "about 50 GB, whatever is left", 16, anchor="middle")
    f.note(20, 160, "You set the size.", color=INK)
    for i, t in enumerate(["Solr's caches", "sorting", "facet counts", "incoming documents"]):
        f.note(20, 188 + i * 22, t)
    f.note(218, 160, "The operating system manages it.", color=INK)
    f.note(218, 188, "the parts of the index that searches read")
    f.arrow(499, 214, 499, 140, STORE, 3)
    f.box(370, 218, 258, 40, "index files on disk, 200 GB", STORE, 16, "sans")
    f.note(20, 298, "A larger heap makes the right side smaller, and more searches have to wait for the disk.", color=INK)


@fig("backup-restore", 330, "The shows collection is backed up every night to shared storage, and only new files are copied. A restore creates a new collection called shows_restored, and the alias then moves to it.")
def _(f):
    f.box(20, 20, 200, 38, "alias: shows", INK, 16, bold=True, solid=True)
    f.card(20, 116, 200, 62, "shows_v1", ["damaged at 3 p.m."], BAD)
    f.arrow(120, 62, 120, 110, MUTED, 2, dash="6 5")
    f.arrow(226, 147, 292, 147, STORE, 3)
    f.note(259, 126, "nightly", 14, "middle")
    f.rect(298, 84, 204, 160, WHITE, STORE, 10, 2)
    f.head(314, 108, "Shared storage", STORE)
    for i, (d, n) in enumerate([("Monday", "all files"), ("Tuesday", "new files"), ("Wednesday", "new files")]):
        f.box(314, 126 + i * 37, 172, 31, f"{d}: {n}", STORE, 14, "sans", solid=i == 2)
    f.arrow(508, 215, 574, 160, STORE, 3)
    f.note(560, 212, "restore", 14)
    f.card(580, 116, 200, 62, "shows_restored", ["check it first"], STORE)
    f.path("M224 39L680 39L680 104", INK, 3)
    f.path("M673 96L680 108L687 96", INK, 3)
    f.note(450, 24, "then move the alias", 15, "middle", INK)
    f.note(20, 280, "Restoring into a new collection keeps the damaged one, so you can compare the two", color=INK)
    f.note(20, 302, "and go back if the restore turns out to be wrong.", color=INK)
