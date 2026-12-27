"""Chapter 6 figures. In this chapter brown marks Solr itself."""
from kit import BAD, INK, MUTED, STORE, TINT, WHITE, figure

fig = lambda name, h, alt, w=800: figure("06-mcp", name, w, h, alt)  # noqa: E731


@fig("why-mcp", 380, "Without a shared protocol, three clients and three systems need nine connectors. With MCP each side implements the protocol once, so six are enough.")
def _(f):
    L, R = ["Claude", "Cursor", "JetBrains"], ["Solr", "GitHub", "Postgres"]
    for x, t, c in ((20, "Without MCP: 3 x 3 = 9 connectors", BAD), (410, "With MCP: 3 + 3 = 6", INK)):
        f.head(x, 30, t, c, 17)
    for i in range(3):
        for j in range(3):
            f.line(132, 90 + i * 70, 258, 90 + j * 70, BAD, 2)
        f.line(522, 90 + i * 70, 566, 160, INK, 2.5)
        f.line(614, 160, 658, 90 + i * 70, INK, 2.5)
    for i in range(3):
        y = 90 + i * 70
        for x in (20, 410):
            f.box(x, y - 21, 110, 42, L[i], None, 16, "sans")
        for x in (260, 660):
            f.box(x, y - 21, 110, 42, R[i], STORE if R[i] == "Solr" else None, 16, "sans", R[i] == "Solr", solid=R[i] == "Solr")
    f.box(560, 134, 60, 52, "MCP", INK, 17, "sans", True, solid=True)
    f.line(390, 20, 390, 270)
    f.note(20, 308, "Add a fourth client on the left and you write three more connectors. On the right you write one, and it", color=INK)
    f.note(20, 330, "reaches every system at once. That is why a single Solr MCP server serves Claude, Cursor and the rest.", color=INK)


@fig("skills-vs-mcp", 350, "A skill is a playbook loaded into the model. MCP is the connection that lets the model act on a live Solr. The skill says read the schema first, and MCP carries out the call.")
def _(f):
    f.rect(20, 20, 420, 210, WHITE, INK, 10, 2)
    f.head(36, 44, "Inside the agent")
    f.card(36, 66, 178, 140, "Skill", ["the playbook:", "read the schema first,", "filter with fq,", "keep rows under 100"], INK, align="middle")
    f.card(256, 96, 168, 80, "Model", ["decides what to do"], INK, align="middle", solid=True)
    f.arrow(218, 136, 250, 136, INK, 3)
    f.card(520, 96, 130, 80, "MCP server", ["runs the call"], None, align="middle")
    f.arrow(428, 124, 514, 124, INK, 3)
    f.text(480, 106, "search()", 14, "mono", anchor="middle")
    f.arrow(514, 154, 428, 154, INK, 2.5, dash="6 5")
    f.text(480, 172, "results", 15, anchor="middle")
    f.box(700, 106, 80, 60, "Solr", STORE, 17, "sans", True, solid=True)
    f.arrow(654, 136, 694, 136, STORE, 3)
    f.text(585, 206, "separate process", 15, color=MUTED, anchor="middle")
    f.note(20, 264, "A skill on its own knows the right steps but can't touch the cluster. MCP on its own can touch the cluster", color=INK)
    f.note(20, 286, "but has no house rules. Used together, the model searches the way your team would.", color=INK)
    f.note(20, 320, "A skill runs with the agent's own trust. MCP crosses a boundary, so its arguments are checked.")


@fig("mcp-architecture", 340, "Clients speak MCP to a Spring Boot server built on Spring AI. The server speaks SolrJ to an ordinary Solr cluster and keeps no state of its own.")
def _(f):
    for i, n in enumerate(["Claude Desktop", "Claude Code", "Cursor", "MCP Inspector"]):
        f.box(20, 34 + i * 50, 150, 40, n, None, 15, "sans")
    f.arrow(176, 128, 262, 128, INK, 3)
    f.text(218, 106, "MCP", 16, bold=True, anchor="middle")
    f.text(218, 150, "JSON-RPC", 14, "mono", color=MUTED, anchor="middle")
    f.rect(268, 24, 260, 210, WHITE, INK, 10, 2)
    f.head(284, 46, "Solr MCP server")
    f.box(284, 64, 228, 36, "Spring AI MCP", INK, 15, "sans", True, solid=True)
    f.box(284, 108, 228, 32, "SearchService", None, 14)
    f.box(284, 146, 110, 32, "Indexing", None, 14)
    f.box(402, 146, 110, 32, "Schema", None, 14)
    f.box(284, 188, 228, 34, "SolrJ", STORE, 15, bold=True)
    f.arrow(532, 128, 614, 128, STORE, 3)
    f.text(573, 106, "HTTP", 16, bold=True, anchor="middle")
    f.rect(620, 64, 160, 128, TINT[STORE], STORE, 10, 2)
    f.head(636, 88, "Your cluster", STORE)
    f.box(636, 106, 128, 32, "shows", None, 15)
    f.box(636, 146, 128, 32, "shows_signals", None, 14)
    f.note(20, 270, "The server is only a translator. It stores nothing and Solr needs no plugin, so to the cluster it looks like", color=INK)
    f.note(20, 292, "any other application. You can stop it, upgrade it or run several without touching your data.", color=INK)


@fig("mcp-primitives", 390, "The four MCP primitives by who triggers them: the model calls tools, the app reads resources, and the user picks prompts and gets completions.")
def _(f):
    rows = [("The model decides", "Tool", "search, index-json-documents", "does something and returns data", 1), ("The app decides", "Resource", "solr://shows/schema", "read-only facts, no call needed", 1), ("The user decides", "Prompt", "/search-collection", "a ready-made set of instructions", 0), ("The user is typing", "Completion", "sho... shows", "fills in a collection name", 1)]
    for i, (who, n, ex, why, solr) in enumerate(rows):
        y = 50 + i * 78
        f.text(20, y, who, 16)
        f.arrow(168, y, 200, y, INK, 2.5)
        f.box(206, y - 24, 120, 48, n, INK, 17, "sans", True, solid=True)
        f.text(344, y - 11, ex, 15, "mono", True)
        f.note(344, y + 13, why)
        if solr:
            f.arrow(640, y, 690, y, STORE, 2.5)
            f.box(696, y - 18, 84, 36, "Solr", STORE, 15, "sans", True)
        else:
            f.note(664, y, "text only")
    f.note(20, 346, "A prompt never reaches Solr by itself. It tells the model which tools to call, and those do.", color=INK)
    f.note(20, 370, "Choose by asking who should be in charge: the model, the app or the person.", color=INK)


@fig("search-tool-call", 480, "The client reads the schema first so the model knows the real field names. Then it calls the search tool, the server checks the arguments and queries Solr, and the model writes the answer.")
def _(f):
    f.seq([(80, "User"), (290, "LLM client"), (510, "MCP server"), (720, "Solr")],
          [(0, 1, "top sci-fi from the 90s?"), (1, 2, "read solr://shows/schema"), (2, 3, "get schema", STORE), (2, 1, "genres, release_year ...", INK, "6 5"), (1, None, "now it knows the real names"),
           (1, 2, "search(...)"), (2, None, "check the arguments"), (2, 3, "query", STORE), (3, 2, "documents, facets", STORE, "6 5"), (2, 1, "structured result", INK, "6 5"), (1, 0, "answer, citing shows", INK, "6 5")], step=37, hw=62)


@fig("mcp-transports", 380, "In STDIO mode the client starts the server as its own child process with no network port. In HTTP mode one server listens for many clients, and needs tokens and TLS.")
def _(f):
    f.rect(20, 20, 370, 250, WHITE, INK, 10, 2)
    f.head(36, 46, "STDIO", size=18)
    f.note(104, 46, "one developer, one laptop")
    f.rect(36, 70, 214, 150, "none", MUTED, 8, 2, "6 5")
    f.note(48, 90, "your machine")
    f.box(50, 106, 186, 36, "Claude Desktop", None, 15, "sans")
    f.arrow(120, 146, 120, 170, INK, 2.5)
    f.arrow(166, 170, 166, 146, INK, 2.5)
    f.box(50, 174, 186, 36, "MCP server", INK, 15, "sans", True, solid=True)
    f.text(180, 158, "stdin, out", 14, color=MUTED)
    f.arrow(254, 192, 296, 192, STORE, 2.5)
    f.box(302, 172, 74, 40, "Solr", STORE, 15, "sans", True, solid=True)
    f.note(36, 248, "No port, so nothing to log in to.", color=INK)
    f.rect(410, 20, 370, 250, WHITE, INK, 10, 2)
    f.head(426, 46, "HTTP", size=18)
    f.note(486, 46, "a team, one shared server")
    for i, n in enumerate(["Claude", "VS Code", "Cursor"]):
        f.box(426, 76 + i * 48, 90, 38, n, None, 15, "sans")
        f.arrow(520, 95 + i * 48, 574, 126 + i * 16, INK, 2)
    f.box(580, 116, 104, 54, "MCP server", INK, 15, "sans", True, solid=True)
    f.arrow(688, 143, 700, 143, STORE, 2.5)
    f.box(704, 123, 66, 40, "Solr", STORE, 15, "sans", True, solid=True)
    f.note(426, 248, "Port 8080, so it needs OAuth2 and TLS.", color=INK)
    f.note(20, 306, "In STDIO mode the output stream is the wire. One stray log line printed there corrupts the conversation,", color=INK)
    f.note(20, 328, "which is why the server logs nothing to the console and why its image is built without banners.", color=INK)
    f.note(20, 358, "Tracing and metrics are HTTP only, for the same reason.")


@fig("mcp-oauth2-flow", 470, "The client is refused with 401, learns where to sign in, sends the user to log in, gets a token, and repeats the request with it. The server verifies the token.")
def _(f):
    f.seq([(120, "MCP client"), (400, "Solr MCP server"), (680, "Identity provider")],
          [(0, 1, "connect to /mcp"), (1, 0, "401, and where to look", BAD, "6 5"), (0, 1, "who handles sign-in?"), (1, 0, "that provider", INK, "6 5"), (0, 2, "open the browser: user signs in and agrees"),
           (2, 0, "access token (JWT)", INK, "6 5"), (0, 1, "same request, with the token"), (1, None, "check signature, expiry, audience"), (1, 0, "results", INK, "6 5")], step=41, hw=84)
    f.note(400, 448, "The server never sees the password. It checks the token using keys it fetched once and cached.", anchor="middle", color=INK)


@fig("input-validation", 340, "Signing in proves who is calling, not that the request is safe. Four checks stop parser injection, unknown fields, huge pages and odd collection names.")
def _(f):
    f.head(20, 30, "A signed-in caller sends")
    f.head(420, 30, "The check that stops it")
    rows = [("query: {!terms f=ssn}123", "only allow known parsers"), ("sort: private_field", "field must be in the schema"), ("rows: 1000000", "cap rows and start"), ("collection: ../configs", "letters, digits, underscore")]
    for i, (a, b) in enumerate(rows):
        y = 72 + i * 50
        f.box(20, y - 18, 300, 36, a, BAD, 15, align="start")
        f.arrow(324, y, 392, y, BAD, 2.5)
        f.line(404, y - 20, 404, y + 20, INK, 5)
        f.text(420, y, b, 16)
    f.note(20, 274, "The server today passes q, fq, sort and rows straight through, so for anything beyond a trusted team these", color=INK)
    f.note(20, 296, "four checks are yours to add. A language model can be talked into sending any of them.", color=INK)
    f.note(20, 324, "A clear error matters too: the model reads it and corrects itself.")


@fig("observability", 340, "One tool call becomes a trace with nested spans. The Solr span takes most of the time, which tells you where to look.")
def _(f):
    f.head(20, 30, "One search call, as a trace")
    spans = [("HTTP request /mcp", 0, 100, None), ("check token", 2, 6, None), ("tool: search", 10, 88, INK), ("SolrJ query", 16, 74, STORE), ("build response", 91, 6, None)]
    for i, (n, s, w, c) in enumerate(spans):
        y = 64 + i * 34
        f.text(20, y, n, 15)
        f.rect(170 + s * 3.6, y - 11, w * 3.6, 22, c or WHITE, c or MUTED, 3)
    f.text(170 + 53 * 3.6, 64 + 3 * 34, "74% of the time is Solr", 15, bold=True, color=WHITE, anchor="middle")
    f.arrow(536, 132, 572, 132, INK, 3)
    f.rect(578, 20, 202, 210, WHITE, INK, 10, 2)
    f.head(594, 44, "Grafana LGTM")
    for i, (a, b) in enumerate([("Tempo", "traces"), ("Loki", "logs"), ("Mimir", "metrics")]):
        f.box(594, 62 + i * 52, 170, 42, f"{a}: {b}", None, 15, "sans")
    f.note(20, 268, "When someone says the assistant is slow, the longest bar answers the question. Here it is Solr, so go to", color=INK)
    f.note(20, 290, "debug=timing next (section 3.10). The span also records which tool ran and with what arguments.", color=INK)
    f.note(20, 322, "(Durations are illustrative.)")


@fig("packaging", 320, "One Gradle build makes three artifacts: a jar for local development, a JVM container image for shared servers, and a native image that starts in under a second.")
def _(f):
    f.box(20, 108, 130, 54, "Gradle build", INK, 16, "sans", True, solid=True)
    rows = [("Boot jar", "java -jar", "Your laptop", "simplest to debug"), ("JVM image, by Jib", "no startup banner", "Shared HTTP server", "best sustained speed"), ("Native image", "-Pnative", "Started per session", "ready in under a second")]
    for i, (n, how, wh, why) in enumerate(rows):
        y = 52 + i * 84
        f.arrow(154, 135, 204, y, INK, 2.5)
        f.card(210, y - 31, 210, 62, n, [how], INK, align="middle")
        f.arrow(424, y, 484, y, INK, 2.5)
        f.head(496, y - 11, wh)
        f.note(496, y + 13, why)
    f.note(20, 294, "STDIO clients launch the server every session, so startup time is time the user waits. That is what native buys.", 14.5, color=INK)
