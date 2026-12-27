"""Chapter 7 figures."""
from kit import BAD, INK, MUTED, STORE, WHITE, figure

fig = lambda name, h, alt, w=800: figure("07-alternatives", name, w, h, alt)  # noqa: E731


@fig("engine-family-tree", 370, "Timeline from Lucene in 1999 through Solr and Elasticsearch, the 2021 licence change and OpenSearch fork, to the 2024 AGPL option and Linux Foundation move.")
def _(f):
    X = lambda y: 70 + (y - 1999) * 25  # noqa: E731
    for y in (1999, 2004, 2010, 2021, 2024):
        f.text(X(y), 24, str(y), 15, "mono", color=MUTED, anchor="middle")
        f.line(X(y), 38, X(y), 280, sw=1, dash="3 5")
    f.path(f"M{X(1999)} 70L{X(2026.5)} 70", INK, 7)
    f.path(f"M{X(2004)} 70L{X(2005)} 130L{X(2026.5)} 130", STORE, 7)
    f.path(f"M{X(2010)} 70L{X(2011)} 200L{X(2021)} 200", INK, 7)
    f.path(f"M{X(2021)} 200L{X(2024)} 200", BAD, 7)
    f.path(f"M{X(2024)} 200L{X(2026.5)} 200", INK, 7)
    f.path(f"M{X(2021.2)} 200L{X(2022)} 262L{X(2026.5)} 262", INK, 7)
    f.head(X(1999.2), 50, "Lucene")
    f.head(X(2006), 110, "Solr", STORE)
    f.note(X(2012), 110, "Apache 2.0 the whole way")
    f.head(X(2011.6), 180, "Elasticsearch")
    f.text(X(2020.8), 222, "leaves open source", 15, color=BAD, anchor="end")
    f.text(X(2024.1), 220, "adds AGPL", 15)
    f.head(X(2016.6), 262, "OpenSearch")
    f.text(X(2024.1), 284, "Linux Found.", 15)
    f.note(20, 320, "Red marks the years when Elasticsearch had no licence that the Open Source Initiative recognises. The fork", color=INK)
    f.note(20, 342, "started from the last Apache 2.0 release, and all three engines still run on Lucene.", color=INK)


@fig("same-engine", 350, "Solr, OpenSearch and Elasticsearch share Lucene underneath. They differ above it, in coordination, query language and tooling.")
def _(f):
    cols = [("Solr", STORE, ["URL params and JSON", "schema you declare", "ZooKeeper, external", "Streaming Expressions"]), ("OpenSearch", None, ["JSON query DSL", "mapping, guessed first", "built-in coordination", "log lifecycle tools"]), ("Elasticsearch", None, ["JSON DSL and ES|QL", "mapping, guessed first", "built-in coordination", "log lifecycle, paid ML"])]
    lab = ["Query", "Fields", "Cluster", "Extras"]
    for j, s in enumerate(lab):
        f.text(20, 78 + j * 36, s, 15, bold=True, color=MUTED)
    for i, (n, c, ls) in enumerate(cols):
        x = 100 + i * 230
        f.rect(x, 20, 220, 184, WHITE, c or INK, 10, 2)
        f.head(x + 110, 42, n, c or INK, 17, "middle")
        for j, s in enumerate(ls):
            f.text(x + 110, 78 + j * 36, s, 15, anchor="middle")
        f.line(x + 110, 206, x + 110, 226, INK, 3)
    f.rect(100, 228, 680, 56, INK, INK, 10)
    f.text(440, 246, "Apache Lucene", 18, bold=True, color=WHITE, anchor="middle")
    f.text(440, 270, "segments, postings, BM25, doc values, HNSW", 15, color=WHITE, anchor="middle")
    f.note(20, 316, "Chapter 1 applies to all three. That is why plain keyword speed is close, and why you should choose on what", color=INK)
    f.note(20, 338, "sits above the line: operations, licence and the skills you already have.", color=INK)


@fig("engine-choice", 480, "A decision ladder: stay on a working engine, choose OpenSearch or Elasticsearch for logs, use a managed service if you don't want to run it, and otherwise choose Solr or OpenSearch.")
def _(f):
    f.ladder([("Do you already run one that works?", ["Stay on it", "moving costs more than features"]),
              ("Are logs or metrics the main job?", ["OpenSearch or Elastic", "built for data that ages out"]),
              ("Do you want someone else to run it?", ["A managed service", "Elastic Cloud or Amazon's"]),
              ("Do you need top vector speed today?", ["OpenSearch with Faiss", "test it on your own data"])],
             ("Solr", "deep relevance control, strong facets, your own hardware, Apache 2.0 without conditions"), step=100, y0=46)


@fig("mcp-servers-compared", 330, "All three engines have an MCP server. Solr's and OpenSearch's stand alone under Apache 2.0, while Elastic now steers users to one built into its own product.")
def _(f):
    cols = [("Solr", STORE, "Java, Spring AI", "OAuth2, any provider", "pre-release", "stands alone"), ("OpenSearch", None, "Python", "basic, JWT, AWS SigV4", "0.9.x", "stands alone"), ("Elasticsearch", None, "Rust", "API keys, Elastic Cloud", "deprecated", "moved into Elastic 9.2+")]
    for j, s in enumerate(["Built with", "Sign-in", "Status", "Future"]):
        f.text(20, 84 + j * 38, s, 15, bold=True, color=MUTED)
    for i, (n, c, *ls) in enumerate(cols):
        x = 116 + i * 224
        f.rect(x, 20, 214, 200, WHITE, c or INK, 10, 2)
        f.head(x + 107, 46, n, c or INK, 17, "middle")
        for j, s in enumerate(ls):
            f.text(x + 107, 84 + j * 38, s, 15, bold=s == "deprecated", color=BAD if s == "deprecated" else INK, anchor="middle")
    f.note(20, 254, "The server is a thin layer that is easy to replace. The engine beneath holds years of your work, so let", color=INK)
    f.note(20, 276, "the engine choose the MCP server and never the other way round.", color=INK)
    f.note(20, 308, "As of May 2026. These projects move quickly, so check before deciding.")
