// SPDX-License-Identifier: Apache-2.0

package solrbook.relevance;

import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.SolrRequest;
import org.apache.solr.client.solrj.request.GenericSolrRequest;
import org.apache.solr.common.params.ModifiableSolrParams;

/**
 * The hourly rollup of §5.2 of the handbook: count clicks per (query, show) with a
 * Streaming Expression, then drop pairs that no longer have any.
 */
public final class SignalsRollup {

  // snippet:rollup-expression
  static final String EXPRESSION =
      """
      update(shows_signals_aggr, batchSize=500,
        select(
          rollup(
            search(shows_signals,
                   q="type:click AND timestamp:[NOW-30DAYS TO *]",
                   fl="query_s,doc_id", sort="query_s asc,doc_id asc",
                   qt="/export"),
            over="query_s,doc_id", count(*)),
          concat(query_s, doc_id) as id,
          query_s, doc_id, count(*) as count_i))
      """;
  // end:rollup-expression

  private SignalsRollup() {}

  // snippet:rollup-run
  public static void run(SolrClient solr) throws Exception {
    var params = new ModifiableSolrParams().set("expr", EXPRESSION);
    var request =
        new GenericSolrRequest(SolrRequest.METHOD.POST, "/stream", params)
            .setRequiresCollection(true);
    String response = String.valueOf(solr.request(request, "shows_signals"));
    if (response.contains("EXCEPTION")) { // errors arrive inside a normal response
      throw new IllegalStateException(response);
    }
    // The rollup rewrote every pair that still has clicks, so whatever is older has none.
    solr.deleteByQuery("shows_signals_aggr", "rolled_up_at:[* TO NOW-30MINUTES]");
    solr.commit("shows_signals_aggr");
  }
  // end:rollup-run
}
