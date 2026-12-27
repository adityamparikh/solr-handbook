// SPDX-License-Identifier: Apache-2.0

package solrbook.indexing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.FieldAnalysisRequest;
import org.apache.solr.client.solrj.request.SolrQuery;
import org.apache.solr.client.solrj.response.AnalysisResponseBase.AnalysisPhase;
import org.apache.solr.client.solrj.response.AnalysisResponseBase.TokenInfo;
import org.apache.solr.common.SolrInputDocument;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import solrbook.support.SolrTestHarness;

/** §2.8.5 (deleting shows) and the language field types in §2.4, against a real Solr. */
@Tag("integration")
class DeletesAndLanguagesIntegrationTest {

  static final String COLLECTION = "shows_deletes";
  static SolrClient solr;

  @BeforeAll
  static void setUp() throws Exception {
    solr = SolrTestHarness.createCollection(COLLECTION);
    ShowsSchema.create(solr, COLLECTION);
    ShowIndexer.indexShows(solr, COLLECTION, SeedCatalog.shows());
    SolrInputDocument cancelled = new SolrInputDocument();
    cancelled.addField("id", "X-001");
    cancelled.addField("status", "cancelled");
    solr.add(COLLECTION, cancelled);
    solr.commit(COLLECTION);
  }

  private static long count(String q) throws Exception {
    return solr.query(COLLECTION, new SolrQuery(q)).getResults().getNumFound();
  }

  @Test
  void deletedShowsDisappearAtTheNextCommit() throws Exception {
    long before = count("*:*");
    long cancelled = count("status:cancelled");
    assertTrue(cancelled >= 1);

    ShowRemover.remove(solr, COLLECTION, List.of("ST-001", "BB-001"));
    ShowRemover.removeCancelled(solr, COLLECTION);
    assertEquals(before, count("*:*"));

    solr.commit(COLLECTION);
    assertEquals(before - 2 - cancelled, count("*:*"));
    assertEquals(0, count("id:ST-001 OR id:BB-001 OR status:cancelled"));
  }

  @Test
  void eachLanguageNeedsItsOwnAnalysis() throws Exception {
    assertEquals(terms("text_de", "Haus"), terms("text_de", "H\u00e4user"));
    assertNotEquals(terms("text_en", "Haus"), terms("text_en", "H\u00e4user"));

    assertEquals(terms("text_es", "canci\u00f3n"), terms("text_es", "canciones"));
    assertNotEquals(terms("text_en", "canci\u00f3n"), terms("text_en", "canciones"));

    String attackOnTitan = "\u9032\u6483\u306e\u5de8\u4eba";
    assertEquals(5, terms("text_general", attackOnTitan).size());
    assertEquals(List.of("\u9032\u6483", "\u5de8\u4eba"), terms("text_ja", attackOnTitan));
  }

  private static List<String> terms(String fieldType, String text) throws Exception {
    FieldAnalysisRequest request = new FieldAnalysisRequest();
    request.addFieldType(fieldType).setFieldValue(text);
    List<AnalysisPhase> phases = new java.util.ArrayList<>();
    request
        .process(solr, COLLECTION)
        .getFieldTypeAnalysis(fieldType)
        .getIndexPhases()
        .forEach(phases::add);
    return phases.get(phases.size() - 1).getTokens().stream().map(TokenInfo::getText).toList();
  }
}
