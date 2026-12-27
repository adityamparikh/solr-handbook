// SPDX-License-Identifier: Apache-2.0

package solrbook.relevance;

import java.io.InputStream;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.SolrRequest;
import org.apache.solr.client.solrj.request.GenericSolrRequest;
import org.apache.solr.client.solrj.request.SolrQuery;
import solrbook.search.UserInput;

/** Reranking with the {@code ltr} module (§5.4 of the handbook). */
public final class LearningToRank {

  private LearningToRank() {}

  /** Adds the query parser and the feature-logging transformer, then the features and model. */
  public static void install(SolrClient solr, String collection) throws Exception {
    send(
        solr,
        collection,
        SolrRequest.METHOD.POST,
        "/config",
        """
        {"add-queryparser": {"name": "ltr",
           "class": "org.apache.solr.ltr.search.LTRQParserPlugin"},
         "add-transformer": {"name": "features",
           "class": "org.apache.solr.ltr.response.transform.LTRFeatureLoggerTransformerFactory"}}
        """
            .getBytes(java.nio.charset.StandardCharsets.UTF_8));
    send(solr, collection, SolrRequest.METHOD.PUT, "/schema/feature-store", file("features.json"));
    send(solr, collection, SolrRequest.METHOD.PUT, "/schema/model-store", file("model.json"));
  }

  // snippet:ltr-query
  /** A keyword search whose best 200 results are reordered by the model. */
  public static SolrQuery rerank(String userInput) {
    SolrQuery q = new SolrQuery(UserInput.escape(userInput)).setRows(20);
    q.set("defType", "edismax");
    q.set("qf", "title^3 description text_all^0.5");
    q.set("asked", userInput); // passed by reference, so quotes and braces are harmless
    q.set("rq", "{!ltr model=shows_v1 reRankDocs=200 efi.user_query=$asked}");
    q.setFields("id", "title", "score", "[features]"); // also log what the model saw
    return q;
  }
  // end:ltr-query

  private static byte[] file(String name) throws Exception {
    try (InputStream in = LearningToRank.class.getResourceAsStream("/ltr/" + name)) {
      return in.readAllBytes();
    }
  }

  private static void send(
      SolrClient solr, String collection, SolrRequest.METHOD method, String path, byte[] json)
      throws Exception {
    new GenericSolrRequest(method, path)
        .withContent(json, "application/json")
        .setRequiresCollection(true)
        .process(solr, collection);
  }
}
