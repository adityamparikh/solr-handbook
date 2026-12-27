// SPDX-License-Identifier: Apache-2.0

package solrbook.search;

import org.apache.solr.client.solrj.request.SolrQuery;

/** §3.4: filter shows by documents in another collection, with the join parser. */
public final class WatchlistSearch {

  private WatchlistSearch() {}

  // snippet:join
  /** Shows that are on this person's watch list, which is a collection of its own. */
  public static SolrQuery onWatchlistOf(String user) {
    SolrQuery q = new SolrQuery("*:*");
    q.addFilterQuery(
        "{!join from=show_id_s fromIndex=watchlist to=id cache=false v=$mine}");
    q.set("mine", "{!term f=user_s}" + user);
    q.setFields("id", "title");
    return q;
  }
  // end:join
}
