// SPDX-License-Identifier: Apache-2.0

package solrbook.indexing;

import java.util.List;
import org.apache.solr.client.solrj.SolrClient;

/** §2.8.5: removing shows from the index. Searches stop finding them after the next commit. */
public final class ShowRemover {

  private ShowRemover() {}

  // snippet:delete
  public static void remove(SolrClient client, String collection, List<String> ids)
      throws Exception {
    client.deleteById(collection, ids);
  }

  /** Everything that matches the query is gone. Run it as a search first. */
  public static void removeCancelled(SolrClient client, String collection) throws Exception {
    client.deleteByQuery(collection, "status:cancelled");
  }
  // end:delete
}
