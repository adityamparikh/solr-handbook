// SPDX-License-Identifier: Apache-2.0

package solrbook.relevance;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.util.List;
import java.util.Locale;
import java.util.Map;
import org.apache.solr.common.SolrDocument;
import org.junit.jupiter.api.Test;

class SignalBoostsTest {

  private static SolrDocument row(String id, long clicks) {
    return new SolrDocument(Map.of("doc_id", id, "count_i", clicks));
  }

  @Test
  void mostClickedShowDoublesAndOthersScaleDown() {
    assertEquals(
        "sum(1,if(termfreq(id,'ST-001'),1.000,0),if(termfreq(id,'BM-001'),0.605,0))",
        SignalBoosts.boostExpression(List.of(row("ST-001", 940), row("BM-001", 62))));
  }

  @Test
  void decimalCommaLocalesDoNotLeakIntoTheQuery() {
    Locale before = Locale.getDefault();
    try {
      Locale.setDefault(Locale.GERMANY);
      assertEquals(
          "sum(1,if(termfreq(id,'ST-001'),1.000,0))",
          SignalBoosts.boostExpression(List.of(row("ST-001", 3))));
    } finally {
      Locale.setDefault(before);
    }
  }

  @Test
  void noClicksMeansNoBoost() {
    assertNull(SignalBoosts.boostExpression(List.of()));
  }
}
