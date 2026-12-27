# Companion code for *The Apache Solr Handbook*

Runnable, tested Java code for the examples in the book. Everything here targets
**Solr 10.1.0** and **SolrJ 10.1.0** on **Java 21**, and is verified against a real Solr
in Docker via [Testcontainers](https://java.testcontainers.org/modules/solr/).
The one exception is `LuceneShows`, which uses Lucene 10.4.0 directly and needs no Solr.

## Quick start

```bash
./gradlew build              # compile + unit tests (no Docker needed)
./gradlew integrationTest    # Testcontainers integration tests (requires Docker)

# Test against a different Solr version:
./gradlew integrationTest -Dsolr.image=solr:10.0.0

# No Docker? Use an empty Solr you started with SOLR_MODULES=language-models,ltr:
./gradlew integrationTest -Dsolr.url=http://localhost:8983/solr
```

The integration tests pull the Docker Official Image `solr:10.1.0` on first run.

## What's here, mapped to the book

| Package / class | Book section | What it shows |
|---|---|---|
| `solrbook.lucene.LuceneShows` | §1.5 | The same catalog in plain Lucene, without Solr |
| `solrbook.indexing.Show`, `SeedCatalog` | §2.3 | The 30-show seed catalog every example draws from |
| `solrbook.indexing.ShowsSchema` | §2.3 | The shows schema built with the Schema API (field types, copyFields, in-place-update fields, `DenseVectorField`) |
| `solrbook.indexing.ShowIndexer` | §2.6 | Batched indexing and `ConcurrentUpdateJettySolrClient` fire-and-forget indexing |
| `solrbook.indexing.AtomicOp` | §2.8.1 | The six atomic-update modifier maps |
| `solrbook.indexing.OptimisticLocking` | §2.8.3 | `_version_`-based optimistic concurrency: retry loop, insert-only, update-only |
| `solrbook.indexing.ShowRemover` | §2.8.5 | Deleting by id and by query |
| `solrbook.indexing.BulkReindexer` | §2.9.4 | cursorMark bulk reindex with bounded in-flight batches |
| `solrbook.indexing.AliasSwap`, `BlueGreenReindex` | §2.9 | Pause writes, copy, check the counts, then move the alias |
| `solrbook.search.EdismaxSearch` | §3.2 | The production eDisMax query (qf/pf/pf2/mm/tie/bq/boost) |
| `solrbook.search.FacetSearch` | §3.3, §5.5 | JSON Facet API requests; multi-select filters; `relatedness()` semantic knowledge graph |
| `solrbook.search.WatchlistSearch` | §3.4 | A join: filter shows by documents in another collection |
| `solrbook.search.KnnSearch` | §3.6 | `{!knn}` vector queries and the `{!rerank}` hybrid pattern |
| `solrbook.search.HybridSearch` | §3.6 | Keyword plus vector search, merged by the rank fusion built into Solr 10.1 |
| `solrbook.search.Rrf` | §3.6 | The same fusion in the client, for Solr before 9.11 and 10.1 |
| `solrbook.search.TextToVector` | §3.6 | The `language-models` module lifecycle: parser/URP registration, model store upload, `knn_text_to_vector` queries |
| `solrbook.search.CollapseSearch` | §3.9 | Collapse + Expand, one row per franchise |
| `solrbook.search.UserInput` | §3.2 | Escaping what a person typed |
| `solrbook.search.PartialExactSearch` | §3.12 | Partial and exact matching in one query: four copies of a title, strictest first |
| `solrbook.relevance.Ndcg` | §5.1 | NDCG@k |
| `solrbook.relevance.SignalsRollup` | §5.2 | Hourly click counts per query and show, with stale pairs removed |
| `solrbook.relevance.SignalBoosts` | §5.3 | Query-time signals boosting as an eDisMax multiplicative `boost` |
| `solrbook.relevance.LearningToRank` | §5.4 | The features, model and rerank query |

## Tests

- **Unit tests** (`./gradlew test`) — pure-JVM tests for the fusion/metric/expression
  logic and the plain Lucene example. `RrfTest` and `NdcgTest` check against
  hand-computed values, and `LuceneShowsTest` runs on an in-memory index.
- **Integration tests** (`./gradlew integrationTest`, JUnit tag `integration`) — start a
  real Solr 10.1 in Docker (one shared container for the whole suite), build the schema via
  the Schema API, index the seed catalog, and exercise: eDisMax relevance, JSON facets,
  collapse/expand, `relatedness()`, atomic vs. in-place updates, optimistic-concurrency
  409s, cursorMark reindex + alias swap, `{!knn}` vector search, hybrid rerank,
  built-in and client-side rank fusion, the signals rollup, Learning to Rank, the full `language-models` text-to-vector lifecycle (the
  container runs with `SOLR_MODULES=language-models,ltr`, and a local OpenAI-compatible
  stub stands in for the embedding service so the test is hermetic), and §4.13's
  security setup (`SecurityIntegrationTest` enables Basic auth on a live cluster via
  `security.json` in ZooKeeper and asserts 401/200/403 — on its own container, since
  flipping auth on would break the shared one).

CI runs both suites on every push that touches `code/` or a chapter (see
`.github/workflows/code-ci.yml`). It also checks that the snippets printed in the book match
this code: regions marked `// snippet:name` are copied into the chapters by
`tools/snippets.py`.

## Notes that differ from a first read of the book

- The demo embeddings are **4-dimensional** unit vectors derived from genres, instead of
  the 384-dim sentence embeddings the book describes — small enough to read and assert
  on, same query-time mechanics.
- `SignalBoosts` emits `sum(1, if(...), ...)` — the leading `1` keeps documents without
  signals from being multiplied to a zero score by the eDisMax `boost` parameter.
- Tests connect with `HttpJettySolrClient` against the container's mapped port. A
  `CloudSolrClient` pointed at a Testcontainers Solr would discover the *container's
  internal* address from cluster state and fail; in production (where nodes advertise
  reachable addresses) `CloudSolrClient` is the right default.
