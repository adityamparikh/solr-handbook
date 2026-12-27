// SPDX-License-Identifier: Apache-2.0

package solrbook.search;

import java.util.List;
import java.util.Map;
import org.apache.solr.client.solrj.request.json.JsonQueryRequest;

/**
 * Hybrid search with the rank fusion built into Solr 10.1 and 9.11 (§3.6 of the handbook).
 * The request goes to a {@code solr.CombinedQuerySearchHandler}, here named /hybrid. On
 * older versions, run the two queries yourself and use {@link Rrf}.
 */
public final class HybridSearch {

  private HybridSearch() {}

  // snippet:hybrid
  /** Runs a keyword query and a vector query, and lets Solr merge the two rankings. */
  public static JsonQueryRequest hybrid(String userInput, String vector, int rows) {
    Map<String, Object> keyword =
        Map.of("edismax", Map.of("query", UserInput.escape(userInput), "qf", "title^3 description"));
    Map<String, Object> meaning =
        Map.of("knn", Map.of("f", "embedding", "topK", 50, "query", vector));

    JsonQueryRequest request =
        new JsonQueryRequest()
            .setQueries(Map.of("keyword", keyword, "meaning", meaning))
            .setLimit(rows)
            .returnFields("id", "title", "score")
            .withParam("combiner", true)
            .withParam("combiner.query", List.of("keyword", "meaning"));
    request.setPath("/hybrid");
    return request;
  }
  // end:hybrid
}
