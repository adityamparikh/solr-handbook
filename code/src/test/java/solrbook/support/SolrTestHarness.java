// SPDX-License-Identifier: Apache-2.0

package solrbook.support;

import java.util.concurrent.TimeUnit;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.jetty.HttpJettySolrClient;
import org.apache.solr.client.solrj.request.CollectionAdminRequest;
import org.testcontainers.containers.SolrContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;

/**
 * Shared Testcontainers harness for the integration tests: one Solr container for the
 * whole suite (the singleton-container pattern), reached through the Jetty HTTP client at
 * the mapped port.
 *
 * <p>The image is the Docker Official Image {@code solr} (§2.7 of the handbook), pinned
 * to a concrete version and overridable with {@code -Dsolr.image=solr:9.11}. Without
 * Docker, {@code -Dsolr.url=http://localhost:8983/solr} runs the suite against a Solr you
 * started yourself; it must be empty and have {@code SOLR_MODULES=language-models,ltr}.
 */
public final class SolrTestHarness {

  public static final String IMAGE = System.getProperty("solr.image", "solr:10.1.0");
  public static final String SHOWS = "shows";

  /**
   * A host port reserved for stub services the container must reach back into (the
   * OpenAI-compatible embedding stub in the text-to-vector test). Exposed to the
   * container as {@code host.testcontainers.internal:<port>} — which only works when
   * registered before the container starts, hence the harness owns it.
   */
  public static final int HOST_STUB_PORT = reservePort();

  private static final SolrContainer CONTAINER =
      new SolrContainer(DockerImageName.parse(IMAGE))
          .withCollection(SHOWS)
          // Solr 10.1 opens its port before it can create collections, so wait for the API.
          .waitingFor(Wait.forHttp("/solr/admin/collections?action=LIST").forPort(8983))
          // §3.6: the text-to-vector capability ships as the language-models module
          // (named "llm" in Solr 9.8/9.9).
          .withEnv("SOLR_MODULES", "language-models,ltr");

  private static SolrClient client;
  private static boolean showsReady;

  private SolrTestHarness() {}

  private static int reservePort() {
    try (java.net.ServerSocket socket = new java.net.ServerSocket(0)) {
      return socket.getLocalPort();
    } catch (java.io.IOException e) {
      throw new IllegalStateException("could not reserve a host port for stub services", e);
    }
  }

  public static synchronized SolrClient client() {
    if (client == null) {
      String baseUrl = System.getProperty("solr.url");
      boolean ownContainer = baseUrl == null;
      if (ownContainer) {
        org.testcontainers.Testcontainers.exposeHostPorts(HOST_STUB_PORT);
        CONTAINER.start();
        baseUrl = "http://" + CONTAINER.getHost() + ":" + CONTAINER.getSolrPort() + "/solr";
      }
      client =
          new HttpJettySolrClient.Builder(baseUrl)
              .withConnectionTimeout(10, TimeUnit.SECONDS)
              .withRequestTimeout(60, TimeUnit.SECONDS)
              .build();
      Runtime.getRuntime()
          .addShutdownHook(
              new Thread(
                  () -> {
                    try {
                      client.close();
                    } catch (Exception ignored) {
                      // closing on JVM shutdown; nothing useful left to do
                    }
                    if (ownContainer) {
                      CONTAINER.stop();
                    }
                  }));
    }
    return client;
  }

  /**
   * The {@code shows} collection with the §2.3 schema and the 30-show seed catalog,
   * indexed once and shared by read-only tests. Tests that mutate documents must create
   * their own collection via {@link #createCollection(String)}.
   */
  public static synchronized SolrClient showsCollection() throws Exception {
    SolrClient c = client();
    if (!showsReady) {
      if (System.getProperty("solr.url") != null) {
        createCollection(SHOWS);
      }
      solrbook.indexing.ShowsSchema.create(c, SHOWS);
      solrbook.indexing.ShowIndexer.indexShows(c, SHOWS, solrbook.indexing.SeedCatalog.shows());
      c.commit(SHOWS);
      showsReady = true;
    }
    return c;
  }

  /**
   * Creates a fresh single-shard collection on the shared container. The configset is
   * deliberately NOT specified: Solr then copies {@code _default} into a per-collection
   * configset. Passing {@code "_default"} explicitly would make every collection SHARE
   * the live {@code _default} configset, and the second collection's Schema API setup
   * would collide with fields the first one already added.
   */
  /** The name a container uses to reach a stub on this host. */
  public static String stubHost() {
    return System.getProperty("solr.url") == null ? "host.testcontainers.internal" : "localhost";
  }

  public static SolrClient createCollection(String name) throws Exception {
    SolrClient c = client();
    CollectionAdminRequest.createCollection(name, 1, 1).process(c);
    return c;
  }
}
