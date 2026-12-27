// SPDX-License-Identifier: Apache-2.0

package solrbook.indexing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.SolrQuery;
import org.apache.solr.common.SolrInputDocument;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import solrbook.support.SolrTestHarness;

/**
 * The §2.9 blue/green reindex: bulk-copy with cursorMark into a new collection, verify
 * counts, atomically swap the alias, and roll back by repointing the alias.
 */
@Tag("integration")
class ReindexAliasIntegrationTest {

  static final String V1 = "shows_v1";
  static final String V2 = "shows_v2";
  static final String ALIAS = "shows_alias";
  static SolrClient solr;

  @BeforeAll
  static void setUp() throws Exception {
    solr = SolrTestHarness.createCollection(V1);
    ShowsSchema.create(solr, V1);
    ShowIndexer.indexShows(solr, V1, SeedCatalog.shows());
    solr.commit(V1);
  }

  private boolean served(String id) throws Exception {
    return solr.query(ALIAS, new SolrQuery("id:" + id).setRows(0)).getResults().getNumFound() == 1;
  }

  /** Records whether writes were paused for the copy and resumed afterwards. */
  private static final class RecordingWriters implements BlueGreenReindex.Writers {
    final List<String> calls = new ArrayList<>();

    @Override
    public void pause() {
      calls.add("pause");
    }

    @Override
    public void resume() {
      calls.add("resume");
    }
  }

  @Test
  void aliasMovesOnlyAfterACompleteCopy() throws Exception {
    AliasSwap.pointAliasAt(solr, ALIAS, V1);
    SolrTestHarness.createCollection(V2);
    ShowsSchema.create(solr, V2);

    // A stray document in the target makes the counts differ, so the swap must not happen.
    SolrInputDocument stray = new SolrInputDocument();
    stray.addField("id", "STRAY");
    solr.add(V2, stray);
    var writers = new RecordingWriters();
    assertThrows(
        IllegalStateException.class, () -> BlueGreenReindex.run(solr, writers, ALIAS, V1, V2));
    assertEquals(List.of("pause", "resume"), writers.calls);
    assertFalse(served("STRAY"), "alias must still serve the old collection");

    solr.deleteById(V2, "STRAY");
    BlueGreenReindex.run(solr, writers, ALIAS, V1, V2);

    // A document that exists only in V2 proves which collection the alias serves.
    SolrInputDocument marker = new SolrInputDocument();
    marker.addField("id", "ONLY-IN-V2");
    solr.add(V2, marker);
    solr.commit(V2);
    assertTrue(served("ONLY-IN-V2"));
    assertTrue(served("ST-001"));

    AliasSwap.pointAliasAt(solr, ALIAS, V1); // rollback
    assertFalse(served("ONLY-IN-V2"));
  }

  @Test
  void reindexCopiesEveryPage() throws Exception {
    String target = "shows_paged";
    SolrTestHarness.createCollection(target);
    ShowsSchema.create(solr, target);
    // 30 documents in pages of 1000 always ends on an empty page, which must not be sent.
    assertEquals(30, BulkReindexer.reindex(solr, V1, target));
    assertEquals(30, BlueGreenReindex.count(solr, target));
  }
}
