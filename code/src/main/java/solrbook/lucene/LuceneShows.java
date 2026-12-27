// SPDX-License-Identifier: Apache-2.0

package solrbook.lucene;

import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import org.apache.lucene.analysis.Analyzer;
import org.apache.lucene.analysis.en.EnglishAnalyzer;
import org.apache.lucene.document.Document;
import org.apache.lucene.document.Field;
import org.apache.lucene.document.IntPoint;
import org.apache.lucene.document.KnnFloatVectorField;
import org.apache.lucene.document.SortedSetDocValuesField;
import org.apache.lucene.document.StringField;
import org.apache.lucene.document.TextField;
import org.apache.lucene.index.IndexWriter;
import org.apache.lucene.index.IndexWriterConfig;
import org.apache.lucene.index.Term;
import org.apache.lucene.index.VectorSimilarityFunction;
import org.apache.lucene.search.BooleanClause.Occur;
import org.apache.lucene.search.BooleanQuery;
import org.apache.lucene.search.IndexSearcher;
import org.apache.lucene.search.KnnFloatVectorQuery;
import org.apache.lucene.search.Query;
import org.apache.lucene.search.ScoreDoc;
import org.apache.lucene.search.SearcherManager;
import org.apache.lucene.search.Sort;
import org.apache.lucene.search.SortedSetSortField;
import org.apache.lucene.search.TermQuery;
import org.apache.lucene.search.TopDocs;
import org.apache.lucene.store.Directory;
import org.apache.lucene.util.BytesRef;
import org.apache.lucene.util.QueryBuilder;
import solrbook.indexing.Show;

/**
 * The shows catalog in plain Lucene, without Solr (§1.5 of the handbook). It spells out in Java
 * what Solr's schema, commits and queries do for you.
 */
public final class LuceneShows implements AutoCloseable {

  private final Analyzer analyzer = new EnglishAnalyzer();
  private final IndexWriter writer;
  private final SearcherManager searchers;

  /** Opens an index in the given directory: {@code FSDirectory.open(path)} for one on disk. */
  public LuceneShows(Directory directory) throws IOException {
    writer = new IndexWriter(directory, new IndexWriterConfig(analyzer));
    searchers = new SearcherManager(writer, null);
  }

  // snippet:fields
  static Document toDocument(Show show) {
    Document doc = new Document();
    // StringField: the whole value is one term.
    // TextField: the analyzer splits the value into terms.
    doc.add(new StringField("id", show.id(), Field.Store.YES));
    doc.add(new TextField("title", show.title(), Field.Store.YES));

    for (String platform : show.platforms()) {
      // to filter and return
      doc.add(new StringField("platforms", platform, Field.Store.YES));
      // to count
      doc.add(new SortedSetDocValuesField("platforms", new BytesRef(platform)));
    }
    doc.add(new IntPoint("release_year", show.releaseYear())); // for ranges
    doc.add(
        new KnnFloatVectorField(
            "embedding", show.embedding(), VectorSimilarityFunction.COSINE));
    return doc;
  }
  // end:fields

  // snippet:write
  /** Lucene has no primary key. "Update" deletes whatever has this id, then adds. */
  public void put(Show show) throws IOException {
    writer.updateDocument(new Term("id", show.id()), toDocument(show));
  }

  /** New documents become searchable, but a crash would still lose them. */
  public void refresh() throws IOException {
    searchers.maybeRefreshBlocking();
  }

  /** Everything written so far is safe on disk. */
  public void commit() throws IOException {
    writer.commit();
  }
  // end:write

  // snippet:search
  public List<String> search(
      String userInput, String platform, int fromYear, int toYear) throws IOException {
    Query words = new QueryBuilder(analyzer).createBooleanQuery("title", userInput);
    if (words == null) {
      return List.of(); // only stop words, such as "the"
    }
    Query query =
        new BooleanQuery.Builder()
            // decides the score
            .add(words, Occur.MUST)
            // yes or no, no effect on the score
            .add(new TermQuery(new Term("platforms", platform)), Occur.FILTER)
            .add(IntPoint.newRangeQuery("release_year", fromYear, toYear), Occur.FILTER)
            .build();

    IndexSearcher searcher = searchers.acquire();
    try {
      List<String> titles = new ArrayList<>();
      for (ScoreDoc hit : searcher.search(query, 10).scoreDocs) {
        titles.add(searcher.storedFields().document(hit.doc).get("title"));
      }
      return titles;
    } finally {
      searchers.release(searcher); // always, or old segments stay open
    }
  }
  // end:search

  /** The ids of the shows with the closest embeddings. */
  public List<String> nearest(float[] vector, int k) throws IOException {
    return ids(new KnnFloatVectorQuery("embedding", vector, k), Sort.RELEVANCE, k);
  }

  /** The ids of the matches in order of platform name, read from doc values. */
  List<String> sortedByPlatform(Query query, int n) throws IOException {
    return ids(query, new Sort(new SortedSetSortField("platforms", false)), n);
  }

  private List<String> ids(Query query, Sort sort, int n) throws IOException {
    IndexSearcher searcher = searchers.acquire();
    try {
      TopDocs top = searcher.search(query, n, sort);
      List<String> ids = new ArrayList<>();
      for (ScoreDoc hit : top.scoreDocs) {
        ids.add(searcher.storedFields().document(hit.doc).get("id"));
      }
      return ids;
    } finally {
      searchers.release(searcher);
    }
  }

  @Override
  public void close() throws IOException {
    searchers.close();
    writer.close();
  }
}
