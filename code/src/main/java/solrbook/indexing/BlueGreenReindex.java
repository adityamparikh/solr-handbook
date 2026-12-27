// SPDX-License-Identifier: Apache-2.0

package solrbook.indexing;

import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.SolrQuery;

/**
 * The blue/green reindex of §2.9: build the new collection beside the old one, check it,
 * and only then move the alias.
 */
public final class BlueGreenReindex {

  /** Stops and restarts whatever writes to the alias, such as a Kafka consumer. */
  public interface Writers {
    void pause() throws Exception;

    void resume() throws Exception;
  }

  private BlueGreenReindex() {}

  // snippet:blue-green
  /** Copies oldCol into newCol, checks the result, then moves the alias. */
  public static void run(
      SolrClient client, Writers writers, String alias, String oldCol, String newCol)
      throws Exception {
    writers.pause(); // the copy can't see writes that arrive after it has read past them
    try {
      BulkReindexer.reindex(client, oldCol, newCol);

      long before = count(client, oldCol);
      long after = count(client, newCol);
      if (before != after) {
        throw new IllegalStateException(oldCol + " has " + before + ", copy has " + after);
      }
      AliasSwap.pointAliasAt(client, alias, newCol); // one atomic step
    } finally {
      writers.resume(); // to the new collection, or to the old one if anything failed
    }
  }
  // end:blue-green

  static long count(SolrClient client, String collection) throws Exception {
    return client.query(collection, new SolrQuery("*:*").setRows(0)).getResults().getNumFound();
  }
}
