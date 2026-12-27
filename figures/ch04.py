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


@fig("shard-replica-layout", 330, "Two shards each own half of the hash range. Copies of each shard sit on different nodes, so losing one node loses no data.")
def _(f):
    f.head(20, 30, "Hash of the id picks the shard")
    f.rect(20, 50, 376, 40, TINT[STORE], STORE, 6)
    f.rect(404, 50, 376, 40, WHITE, STORE, 6, 2)
    f.text(208, 70, "shard1  80000000 to ffffffff", 15, "mono", anchor="middle")
    f.text(592, 70, "shard2  00000000 to 7fffffff", 15, "mono", anchor="middle")
    lay = [("shard1", "leader"), ("shard1", "NRT"), ("shard1", "PULL")], [("shard2", "PULL"), ("shard2", "leader"), ("shard2", "NRT")]
    for i in range(3):
        x = 20 + i * 260
        f.rect(x, 124, 240, 132, WHITE, INK, 10, 2)
        f.head(x + 14, 146, f"solr-{i}")
        for j in range(2):
            s, r = lay[j][i]
            f.box(x + 14, 164 + j * 42, 212, 34, f"{s} {r}", STORE, 15, bold=r == "leader", solid=r == "leader")
    f.note(20, 288, "Every node holds one copy of each shard. If solr-0 dies, shard1 still has an NRT copy that can take over", color=INK)
    f.note(20, 310, "as leader and a PULL copy that keeps answering queries.", color=INK)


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
    for x, ids, dest in ((20, ["TM-001", "AND-001"], [0, 1]), (420, ["STAR-WARS!TM-001", "STAR-WARS!AND-001"], [0, 0])):
        w = 100 if x == 20 else 176
        for i, d in enumerate(ids):
            y = 76 + i * 60
            f.box(x, y - 18, w, 36, d, STORE, 15)
            f.arrow(x + w + 4, y, x + 256, 76 + dest[i] * 60 + (10 if dest == [0, 0] and i else 0), INK, 2.5)
        for s in range(2):
            on = s in dest
            f.box(x + 262, 54 + s * 60, 90, 44, f"shard{s + 1}", INK if on else None, 15, bold=True, solid=on, ink=None if on else MUTED)
    f.line(396, 20, 396, 170)
    f.head(20, 206, "How the 32-bit hash is built")
    f.rect(20, 224, 370, 40, TINT[INK], INK, 6)
    f.rect(394, 224, 386, 40, WHITE, LINE, 6)
    f.text(205, 244, "upper 16 bits: hash of STAR-WARS", 15, anchor="middle")
    f.text(587, 244, "lower 16 bits: hash of TM-001", 15, anchor="middle")
    f.note(20, 294, "Shards own ranges of this number, so the upper bits decide the shard. Collapse (section 3.9) needs a group", color=INK)
    f.note(20, 316, "to live on one shard, which is what the prefix buys.", color=INK)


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
                f.arrow(x - 4, y + 30, x - 74, y + 30, BAD if hot else MUTED, 2.5 if hot else 2)
                f.text(x - 39, y + 14, "alert!" if hot else "watch", 14, color=BAD if hot else MUTED, anchor="middle")
    f.note(20, 128, "Each watches only the ticket ahead of its own, so a crash wakes one node, not all of them.", color=INK)
    f.note(20, 266, "B compares its log with C (peer sync) to be sure nothing is missing, then registers as leader.", color=INK)
    f.note(60, 344, "A rejoins at the", color=MUTED)
    f.note(60, 366, "back of the queue.", color=MUTED)


@fig("replica-recovery", 330, "A replica goes from down to recovering to active. A small gap is closed from a peer's log, and a large gap needs a full copy of the index.")
def _(f):
    f.box(20, 60, 130, 56, "DOWN", BAD, 16, bold=True)
    f.box(270, 60, 170, 56, "RECOVERING", None, 16, bold=True)
    f.box(620, 60, 150, 56, "ACTIVE", INK, 16, bold=True, solid=True)
    f.box(270, 200, 170, 56, "RECOVERY_FAILED", BAD, 15, bold=True)
    f.arrow(154, 88, 264, 88, INK, 2.5)
    f.text(209, 72, "node is back", 15, anchor="middle")
    f.arrow(444, 88, 614, 88, INK, 2.5)
    f.text(529, 72, "caught up", 15, anchor="middle")
    f.arrow(320, 120, 320, 194, BAD, 2.5)
    f.text(308, 158, "copy failed", 15, color=BAD, anchor="end")
    f.arrow(392, 196, 392, 120, INK, 2.5)
    f.text(404, 158, "wait, then retry", 15)
    f.path("M695 56C695 10 85 10 85 52", BAD, 2, dash="6 5")
    f.arrow(85, 48, 85, 56, BAD, 2)
    f.text(390, 40, "node lost", 15, color=BAD, anchor="middle")
    f.head(560, 156, "Two ways to catch up")
    f.note(560, 182, "Missed a few updates:", color=INK)
    f.note(560, 204, "replay them from a peer's log.")
    f.note(560, 232, "Missed too many:", color=INK)
    f.note(560, 254, "copy the leader's whole index.")
    f.note(20, 300, "Only ACTIVE replicas serve queries, so users never see the stale copy while it recovers.", color=INK)


@fig("distributed-query", 420, "A two-phase distributed query. First every shard returns only ids and scores. The aggregator merges them, then fetches full documents just for the winners.")
def _(f):
    f.seq([(90, "Client"), (290, "Any node"), (500, "Shard 1"), (690, "Shard 2")],
          [(0, 1, "q=stranger, rows=3"), (1, 2, "top 3 ids and scores?", POST), (1, 3, "the same question, in parallel", POST), (2, 1, "ST 9.1, WW 4.0, OZ 2.2", POST, "6 5"), (3, 1, "SVR 6.3, BM 5.8, LK 1.9", POST, "6 5"),
           (1, None, "merge: ST, SVR, BM"), (1, 2, "full ST-001, please", STORE), (1, 3, "full SVR-001 and BM-001", STORE)], step=39, hw=66)
    f.note(400, 398, "Six small rows travel first and three full documents second, instead of six full documents.", anchor="middle", color=INK)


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
    f.note(20, 324, "Extra shards are not free: every query now waits for the slowest one and pays to merge. Below roughly", color=INK)
    f.note(20, 346, "50 to 100 million documents per shard, more shards usually make things slower.", color=INK)


@fig("k8s-operator-topology", 390, "You apply a SolrCloud resource. The operator watches it and creates a StatefulSet of Solr pods with their own disks, a headless service, and links to ZooKeeper.")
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
    f.note(20, 370, "Check section 4.12 for which operator version supports Solr 10.")


@fig("security-layers", 330, "A request passes four gates: network, TLS, authentication and authorization. Each stops a different attacker, and authorization lets unmatched requests through by default.")
def _(f):
    g = [("Network", "Can you reach", "port 8983?", "firewall"), ("TLS", "Can anyone", "read this?", "encryption"), ("Authentication", "Who are you?", "", "401 if unknown"), ("Authorization", "May you do", "this?", "403 if forbidden")]
    f.arrow(12, 90, 40, 90, INK, 3)
    for i, (t, a, b, r) in enumerate(g):
        x = 46 + i * 168
        f.card(x, 30, 140, 120, t, [a, b] if b else [a], INK, align="middle")
        f.note(x + 70, 172, r, 15, "middle", BAD if i > 1 else MUTED)
        f.arrow(x + 143, 90, x + 165, 90, INK, 3)
    f.box(720, 66, 64, 48, "Solr", STORE, 17, "sans", True, solid=True)
    f.head(20, 216, "Two gates that fail open", BAD)
    f.note(20, 242, "Leave out blockUnknown and some versions let anonymous requests in. Write blockUnknown: true.", color=INK)
    f.note(20, 266, "A request that no permission matches is allowed for any signed-in user. End the list with an \"all\" rule.", color=INK)
    f.note(20, 300, "Solr ships with all four gates open.")
