// SPDX-License-Identifier: Apache-2.0

package solrbook.relevance;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.SolrQuery;
import org.apache.solr.common.SolrDocumentList;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import solrbook.indexing.SeedCatalog;
import solrbook.indexing.ShowIndexer;
import solrbook.indexing.ShowsSchema;
import solrbook.support.SolrTestHarness;

/** §5.4 against a real Solr: the printed features, model and query. */
@Tag("integration")
class LearningToRankIntegrationTest {

  static final String COLLECTION = "shows_ltr";
  static SolrClient solr;

  @BeforeAll
  static void setUp() throws Exception {
    solr = SolrTestHarness.createCollection(COLLECTION);
    ShowsSchema.create(solr, COLLECTION);
    ShowIndexer.indexShows(solr, COLLECTION, SeedCatalog.shows());
    LearningToRank.install(solr, COLLECTION);
  }

  private static List<Object> ids(SolrDocumentList docs) {
    return docs.stream().map(d -> d.getFieldValue("id")).toList();
  }

  @Test
  void theModelReordersTheKeywordResults() throws Exception {
    SolrQuery reranked = LearningToRank.rerank("drama");
    SolrQuery plain = reranked.getCopy();
    plain.remove("rq");
    plain.setFields("id", "title", "score");
    assertNotEquals(
        ids(solr.query(COLLECTION, plain).getResults()),
        ids(solr.query(COLLECTION, reranked).getResults()));
  }

  @Test
  void everyFeatureIsLoggedForTheTypedTitle() throws Exception {
    var top = solr.query(COLLECTION, LearningToRank.rerank("Stranger Things")).getResults().get(0);
    assertEquals("ST-001", top.getFieldValue("id"));
    String features = (String) top.getFieldValue("[features]");
    assertTrue(features.contains("isOngoing=1.0"), features);
    // titleMatch is only above zero if the typed text reached the feature.
    assertTrue(features.matches(".*titleMatch=[1-9].*"), features);
  }

  @Test
  void quotesAndBracesInTheInputAreJustText() throws Exception {
    solr.query(COLLECTION, LearningToRank.rerank("schitt's \"creek\" } {!func}1"));
  }
}
