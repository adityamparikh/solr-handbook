# The Apache Solr Handbook

*A Practical, Illustrated Guide for Engineers Building Search*

A book for engineers building search with Apache Solr 10: how the index works, schemas, queries, vector search, relevance, clusters, and letting an AI assistant search your data. Read it here: https://adityamparikh.github.io/solr-handbook/

This is an independent book, not an official Apache Solr publication. Apache Solr is a trademark of the Apache Software Foundation.

This repository is the [Quarto](https://quarto.org/) source for the book **and its companion code**. The book sources produce an HTML site, a print-ready PDF, and an EPUB from a single source; the [`code/`](code/) directory is a buildable Gradle project (Solr 10.1, SolrJ 10.1, Java 21) implementing the book's examples, with unit tests and Testcontainers integration tests that run against a real Solr 10.1 in Docker.

```bash
cd code
./gradlew build              # compile + unit tests (no Docker needed)
./gradlew integrationTest    # Testcontainers integration tests (requires Docker)
```

## Quick start

```bash
make install       # one-time: Quarto + TinyTeX into ~/.local and ~/Library (no sudo)
make doctor        # verify the toolchain
make               # render HTML + PDF + EPUB into _book/
make preview       # live-reload HTML preview on http://localhost:4848
```

Individual targets: `make html`, `make pdf`, `make epub`.

The install is **user-space only** — Quarto goes to `~/.local/quarto`, TinyTeX goes to `~/Library/TinyTeX`, and TeX Gyre fonts symlink into `~/Library/Fonts`. No `sudo`, no Homebrew cask password prompts. Total disk: ~450 MB.

## Repository layout

```
solr-handbook/
├── _quarto.yml              # book config — chapters, formats, crossref settings
├── index.qmd                # preface (book home page)
├── chapters/
│   ├── 01-why-solr.qmd      # what Solr is, inverted index, Lucene in Java, query cost model
│   ├── 02-indexing.qmd      # schema, analyzers, SolrJ, partial updates, reindex
│   ├── 03-search.qmd        # eDisMax, faceting, vectors, partial + exact, query cost
│   ├── 04-solrcloud.qmd     # ZooKeeper, leader election, recovery, Kubernetes
│   ├── 05-relevance.qmd     # signals, LTR, judgment lists, the relevance loop
│   ├── 06-mcp.qmd           # letting an AI assistant search Solr
│   └── 07-alternatives.qmd  # Elasticsearch / OpenSearch comparison, licensing
├── back-matter/
│   ├── closing.qmd
│   ├── references.qmd
│   └── book-index.qmd       # alphabetical topic index
├── figures/                 # scripts that draw every illustration (chNN.py, kit.py)
├── Makefile                 # render targets
├── code/                    # companion code — Gradle project, SolrJ 10, Testcontainers
│   ├── src/main/java/solrbook/   # indexing, search, relevance examples from the book
│   └── src/test/java/solrbook/   # unit tests + Testcontainers integration tests
├── tools/snippets.py        # copies tested code from code/ into the chapters
├── tools/field_sizes.py    # measures the disk space of field copies (§3.12)
└── _book/                   # build output (git-ignored)
```

## Rendered artifacts

`dist/` holds the PDF and EPUB from the last release render. They are rebuilt with `make` at release time and may lag the chapter sources between releases — the `.qmd` files in `chapters/` are the source of truth.

## Output formats

| Target | Command | Output | Notes |
|---|---|---|---|
| HTML book site | `make html` | `_book/index.html` | Default Quarto Book theme; navigable sidebar; search; light/dark theme. |
| Print-ready PDF | `make pdf` | `_book/The-Apache-Solr-Handbook.pdf` | KOMA-Script `scrbook`, Letter, 11pt, TeX Gyre Pagella and Heros, DejaVu Sans Mono. |
| EPUB e-book | `make epub` | `_book/The-Apache-Solr-Handbook.epub` | Kindle / Apple Books / Kobo. Illustrations are SVG. |

The same `_quarto.yml` produces all three. Figure and table numbering is consistent across formats: `Figure 6.1`, `Table 6.3`, etc.

## Authoring conventions

- **Code.** Java that has a tested counterpart is never typed into a chapter. Put `<!-- snippet: File.java#region -->` above the block and run `make snippets`. CI fails if the two differ.
- **Illustrations.** Every diagram is a drawn illustration from `figures/chNN.py`, built on the small kit in `figures/kit.py`. Edit the script and run `make figures` (needs Python with `fonttools` and `brotli`, plus `rsvg-convert`). It writes an SVG for HTML and EPUB and a PDF for print, both committed, so a normal book build needs none of this. Reference figures without an extension: `![caption](figures/01-why-solr/leapfrog){#fig-01-leapfrog fig-alt="…"}`. Colors carry meaning and are listed at the top of `kit.py`.
- **Screenshots.** The Solr admin UI and Claude Desktop images are raster files in `chapters/figures/02-admin-ui/` and `chapters/figures/06-mcp/`.
- **Tables.** Pandoc tables; major ones carry a trailing caption `: Caption text {#tbl-NN-slug}` for cross-referencing.
- **Cross-references in prose.** `@fig-06-mcp-architecture` becomes "Figure 6.1"; `@tbl-06-primitives` becomes "Table 6.1". Section references stay textual (`see §6.3`).
- **Callouts.** Block-quotes that start with `**Production tip: …**`. Differences from Solr 9 go in Appendix A, not in the chapters.
- **Chapter file format.** Each chapter file starts with `# Title` (no "Chapter N:" prefix — Quarto numbers chapters from the order in `_quarto.yml`).

## Prerequisites

- macOS (tested) or Linux with a POSIX shell. Windows via WSL2 should work; not tested.
- [Quarto](https://quarto.org/docs/get-started/) ≥ 1.9 — installed automatically by `make install` to `~/.local/quarto`.
- A TeX distribution for the PDF target — `make install` installs [TinyTeX](https://yihui.org/tinytex/) via Quarto into `~/Library/TinyTeX`, then `tlmgr install`s the packages used by the book (`tex-gyre`, `tex-gyre-math`, `microtype`, `fvextra`, `xurl`, `koma-script`, `collection-fontsrecommended`, `collection-fontsextra`, `biber`, `biblatex`).
- Fonts: TeX Gyre Pagella (main), TeX Gyre Heros (sans), DejaVu Sans Mono (code). All come with TeX Live and are loaded by file name.

Run `make doctor` to verify each piece is present.

### Why the sudo-free install path

The "official" macOS installers (`brew install --cask quarto`, `brew install --cask basictex`) both run system `.pkg` installers that prompt for an admin password. That's fine interactively but breaks in CI, in remote shells, and in any agent-driven setup. The `make install` target avoids both by using the Quarto and TinyTeX project's own user-space tarballs. Re-rendering the book never needs sudo.

## Editing workflow

1. Edit the chapter file in `chapters/` (or `index.qmd` / a back-matter file).
2. `make preview` opens a live-reload HTML view at <http://localhost:4848>. Saves trigger an incremental re-render.
3. Before pushing, run `make` to confirm all three formats build cleanly. Quarto fails the build on broken cross-references, or missing labels.

## License

The book's text and drawings are © 2026 Aditya Parikh, licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) — see [`LICENSE`](LICENSE). The companion code under [`code/`](code/), including the parts of it printed in the book, is licensed under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) — see [`code/LICENSE`](code/LICENSE) and [`code/NOTICE`](code/NOTICE).
