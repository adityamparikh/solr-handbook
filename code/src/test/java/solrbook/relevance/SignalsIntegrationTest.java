// SPDX-License-Identifier: Apache-2.0

package solrbook.relevance;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Map;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.SolrQuery;
import org.apache.solr.client.solrj.request.schema.SchemaRequest;
import org.apache.solr.common.SolrInputDocument;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import solrbook.support.SolrTestHarness;

/** §5.2 and §5.3 against a real Solr: log clicks, roll them up, boost with them. */
@Tag("integration")
class SignalsIntegrationTest {

  static SolrClient solr;

  @BeforeAll
  static void setUp() throws Exception {
    solr = SolrTestHarness.showsCollection();
    SolrTestHarness.createCollection("shows_signals");
    SolrTestHarness.createCollection("shows_signals_aggr");
    for (String c : List.of("shows_signals", "shows_signals_aggr")) {
      field(c, Map.of("name", "query_s", "type", "string", "docValues", true));
      field(c, Map.of("name", "doc_id", "type", "string", "docValues", true));
    }
    field("shows_signals", Map.of("name", "type", "type", "string"));
    field("shows_signals", Map.of("name", "timestamp", "type", "pdate", "docValues", true));
    field(
        "shows_signals_aggr",
        Map.of("name", "rolled_up_at", "type", "pdate", "docValues", true, "default", "NOW"));
  }

  private static void field(String collection, Map<String, Object> f) throws Exception {
    new SchemaRequest.AddField(f).process(solr, collection);
  }

  private static void click(String query, String docId, Instant when) throws Exception {
    SolrInputDocument d = new SolrInputDocument();
    d.addField("id", java.util.UUID.randomUUID().toString());
    d.addField("type", "click");
    d.addField("query_s", SignalBoosts.normalize(query));
    d.addField("doc_id", docId);
    d.addField("timestamp", when.toString());
    solr.add("shows_signals", d);
  }

  @Test
  void clicksLiftAShowAndStalePairsDisappear() throws Exception {
    Instant now = Instant.now();
    for (int i = 0; i < 5; i++) {
      click("  Crime ", "BRG-001", now);
    }
    click("crime", "OZ-001", now);
    click("schitt's creek", "TL-001", now);
    click("crime", "MH-001", now.minus(60, ChronoUnit.DAYS)); // outside the 30-day window

    // Left over from an earlier rollup: nobody has clicked it since.
    SolrInputDocument stale = new SolrInputDocument();
    stale.addField("id", "crime|PB-001");
    stale.addField("query_s", "crime");
    stale.addField("doc_id", "PB-001");
    stale.addField("count_i", 99);
    stale.addField("rolled_up_at", now.minus(1, ChronoUnit.DAYS).toString());
    solr.add("shows_signals_aggr", stale);
    solr.commit("shows_signals");

    SignalsRollup.run(solr);

    assertEquals(
        "sum(1,if(termfreq(id,'BRG-001'),1.000,0),if(termfreq(id,'OZ-001'),0.387,0))",
        SignalBoosts.boostFor(solr, "CRIME "));
    assertTrue(SignalBoosts.boostFor(solr, "Schitt's Creek").contains("TL-001"));
    assertNull(SignalBoosts.boostFor(solr, "never searched"));

    // Solr accepts the expression and it changes the winner.
    SolrQuery q = new SolrQuery("drama").setRows(1).setFields("id");
    q.set("defType", "edismax");
    q.set("qf", "genres");
    q.set("boost", "sum(1,if(termfreq(id,'BRG-001'),1.000,0))");
    assertEquals("BRG-001", solr.query("shows", q).getResults().get(0).getFieldValue("id"));
  }
}
