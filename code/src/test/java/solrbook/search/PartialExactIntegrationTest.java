// SPDX-License-Identifier: Apache-2.0

package solrbook.search;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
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
            "Strangerland", "The Strangers", "Stranger Things", "Stranger", "The Crown", "Crown Heights", "It",
            "The Office", "What If...?", "Is It Cake?", "M*A*S*H", "Law & Order",
            "Counterrevolutionaries", "Dark Matter Dark", "Dark")) {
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
    assertEquals(Set.of("The Crown", "Crown Heights"), Set.copyOf(search(PartialExactSearch.titleQuery("cro"))));
    assertEquals(List.of("Stranger Things"), search(PartialExactSearch.titleQuery("stranger thi")));
  }

  @Test
  void stopWordTitlesAreFindable() throws Exception {
    assertEquals("It", search(PartialExactSearch.titleQuery("it")).get(0));
    assertEquals(List.of("The Office"), search(PartialExactSearch.titleQuery("the office")));
  }

  @Test
  void exactOnlyIgnoresCaseAndNothingElse() throws Exception {
    assertEquals(List.of("Stranger"), search(PartialExactSearch.exactTitleQuery("STRANGER")));
    assertEquals(List.of(), search(PartialExactSearch.exactTitleQuery("strange")));
  }

  @Test
  void everyKeystrokeOfATitleFindsIt() throws Exception {
    for (String title : List.of("Stranger Things", "The Crown", "What If...?", "Law & Order")) {
      for (int end = 1; end <= title.length(); end++) {
        String typed = title.substring(0, end);
        assertTrue(
            search(PartialExactSearch.titleQuery(typed).setRows(50)).contains(title),
            "'" + typed + "' should find " + title);
      }
    }
  }

  @Test
  void punctuationIsTextAndNotSyntax() throws Exception {
    for (String title : List.of("What If...?", "Is It Cake?", "M*A*S*H", "Law & Order")) {
      assertEquals(title, search(PartialExactSearch.titleQuery(title)).get(0));
    }
    // A leading wildcard typed by a user is just a word that matches nothing.
    assertEquals(List.of(), search(PartialExactSearch.titleQuery("*ranger")));
  }

  @Test
  void anExtraStopWordDoesNotHideTheResult() throws Exception {
    assertEquals("Stranger Things", search(PartialExactSearch.titleQuery("the stranger things")).get(0));
    assertEquals(List.of("The Crown"), search(PartialExactSearch.titleQuery("the crown")));
  }

  @Test
  void exactTitleBeatsAStrongerWordMatch() throws Exception {
    // "Dark Matter Dark" repeats the word, so without the exact bonus it can score higher.
    SolrQuery exact = PartialExactSearch.titleQuery("dark");
    assertEquals("Dark", search(exact).get(0));
    float top =
        (Float) solr.query(COLLECTION, exact).getResults().get(0).getFieldValue("score");
    assertTrue(top > 1000, "the whole-title bonus is missing, score " + top);
  }

  @Test
  void wordsLongerThanTheLargestPrefixStillMatch() throws Exception {
    SolrQuery q = new SolrQuery("title_prefix:counterrevolutionaries").setFields("id");
    assertEquals(List.of("Counterrevolutionaries"), search(q));
  }
}
