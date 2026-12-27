// SPDX-License-Identifier: Apache-2.0

package solrbook.relevance;

import java.util.List;
import java.util.Locale;
import java.util.stream.Collectors;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.SolrQuery;
import org.apache.solr.common.SolrDocument;

/** Query-time signals boosting (§5.3 of the handbook). */
public final class SignalBoosts {

  private SignalBoosts() {}

  /** The same cleanup when a click is logged and when it is looked up. */
  public static String normalize(String userQuery) {
    return userQuery.strip().toLowerCase(Locale.ROOT);
  }

  // snippet:signal-boost
  /** The boost for this search, or null if nobody has clicked on its results yet. */
  public static String boostFor(SolrClient solr, String userQuery) throws Exception {
    SolrQuery lookup =
        new SolrQuery("{!term f=query_s v=$asked}")
            .setFields("doc_id", "count_i")
            .setSort("count_i", SolrQuery.ORDER.desc)
            .setRows(50);
    lookup.set("asked", normalize(userQuery));
    return boostExpression(solr.query("shows_signals_aggr", lookup).getResults());
  }

  static String boostExpression(List<SolrDocument> mostClickedFirst) {
    if (mostClickedFirst.isEmpty()) {
      return null;
    }
    double most = Math.log1p(clicks(mostClickedFirst.get(0)));
    return mostClickedFirst.stream()
        .map(
            d ->
                String.format( // Locale.ROOT: some locales would print 0,605
                    Locale.ROOT,
                    "if(termfreq(id,'%s'),%.3f,0)",
                    d.getFieldValue("doc_id"),
                    Math.log1p(clicks(d)) / most))
        // boost multiplies. The leading 1 keeps shows without clicks at their own score.
        .collect(Collectors.joining(",", "sum(1,", ")"));
  }
  // end:signal-boost

  private static long clicks(SolrDocument d) {
    return ((Number) d.getFieldValue("count_i")).longValue();
  }
}
