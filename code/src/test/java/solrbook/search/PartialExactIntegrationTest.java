// SPDX-License-Identifier: Apache-2.0

package solrbook.search;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.SolrQuery;
import org.apache.solr.common.SolrInputDocument;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import solrbook.indexing.ShowsSchema;
import solrbook.support.SolrTestHarness;

/** §3.12 against a real Solr: exact, word, stem and prefix matches, in that order. */
@Tag("integration")
class PartialExactIntegrationTest {

  static final String COLLECTION = "shows_partial_exact";
  static SolrClient solr;

  @BeforeAll
  static void setUp() throws Exception {
    solr = SolrTestHarness.createCollection(COLLECTION);
    ShowsSchema.create(solr, COLLECTION);
    PartialExactSearch.addFields(solr, COLLECTION);
    List<SolrInputDocument> docs = new ArrayList<>();
    // Indexed loosest first, so index order cannot produce the expected ranking.
    for (String title :
        List.of(
            "Strangerland", "The Strangers", "Stranger Things", "Stranger", "The Crown", "It",
            "The Office")) {
      SolrInputDocument doc = new SolrInputDocument();
      doc.addField("id", title);
      doc.addField("title", title);
      docs.add(doc);
    }
    solr.add(COLLECTION, docs);
    solr.commit(COLLECTION);
  }

  static List<String> search(SolrQuery q) throws Exception {
    return solr.query(COLLECTION, q).getResults().stream()
        .map(d -> (String) d.getFieldValue("id"))
        .toList();
  }

  @Test
  void strictestMatchRanksFirst() throws Exception {
    assertEquals(
        List.of("Stranger", "Stranger Things", "The Strangers", "Strangerland"),
        search(PartialExactSearch.titleQuery("stranger")));
  }

  @Test
  void partialInputStillMatches() throws Exception {
    assertEquals(List.of("The Crown"), search(PartialExactSearch.titleQuery("cro")));
    assertEquals(List.of("Stranger Things"), search(PartialExactSearch.titleQuery("stranger thi")));
  }

  @Test
  void stopWordTitlesAreFindable() throws Exception {
    assertEquals(List.of("It"), search(PartialExactSearch.titleQuery("it")));
    assertEquals(List.of("The Office"), search(PartialExactSearch.titleQuery("the office")));
  }

  @Test
  void exactOnlyIgnoresCaseAndNothingElse() throws Exception {
    assertEquals(List.of("Stranger"), search(PartialExactSearch.exactTitleQuery("STRANGER")));
    assertEquals(List.of(), search(PartialExactSearch.exactTitleQuery("strange")));
  }
}
