// SPDX-License-Identifier: Apache-2.0

package solrbook.lucene;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import java.util.List;
import org.apache.lucene.index.DirectoryReader;
import org.apache.lucene.search.MatchAllDocsQuery;
import org.apache.lucene.store.ByteBuffersDirectory;
import org.apache.lucene.store.Directory;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import solrbook.indexing.SeedCatalog;
import solrbook.indexing.Show;

/** What §1.5 says about plain Lucene, checked against the seed catalog in memory. */
class LuceneShowsTest {

  private final Directory directory = new ByteBuffersDirectory();
  private LuceneShows shows;

  @BeforeEach
  void indexTheCatalog() throws Exception {
    shows = new LuceneShows(directory);
    for (Show show : SeedCatalog.shows()) {
      shows.put(show);
    }
  }

  @AfterEach
  void close() throws Exception {
    shows.close();
  }

  private static Show show(String id) {
    return SeedCatalog.shows().stream().filter(s -> s.id().equals(id)).findFirst().orElseThrow();
  }

  private static Show retitled(Show s, String title) {
    return new Show(
        s.id(), title, s.description(), s.genres(), s.platforms(), s.creator(), s.cast(),
        s.releaseYear(), s.runtimeMinutes(), s.seasons(), s.rating(), s.status(), s.addedAt(),
        s.embedding(), s.franchiseId());
  }

  @Test
  void refreshMakesWritesSearchableAndCommitMakesThemDurable() throws Exception {
    assertEquals(List.of(), shows.search("stranger", "Netflix", 1990, 2030));

    shows.refresh();
    assertEquals(List.of("Stranger Things"), shows.search("stranger", "Netflix", 1990, 2030));
    // What a restart after a crash would find: nothing has been committed yet.
    assertFalse(DirectoryReader.indexExists(directory));

    shows.commit();
    try (DirectoryReader afterRestart = DirectoryReader.open(directory)) {
      assertEquals(30, afterRestart.numDocs());
    }
  }

  @Test
  void commitAloneDoesNotMakeWritesSearchable() throws Exception {
    shows.commit();
    assertEquals(List.of(), shows.search("stranger", "Netflix", 1990, 2030));
  }

  @Test
  void textIsAnalyzedAndStringsAreNot() throws Exception {
    shows.refresh();
    assertEquals(List.of("Stranger Things"), shows.search("THING", "Netflix", 1990, 2030));
    assertEquals(List.of(), shows.search("THING", "netflix", 1990, 2030));
    assertEquals(List.of(), shows.search("the", "Netflix", 1990, 2030)); // a stop word
  }

  @Test
  void filtersNarrowTheResult() throws Exception {
    shows.refresh();
    assertEquals(List.of("Stranger Things"), shows.search("stranger", "Netflix", 2016, 2016));
    assertEquals(List.of(), shows.search("stranger", "Netflix", 2017, 2030));
    assertEquals(List.of(), shows.search("stranger", "Netflix", 1990, 2015));
    assertEquals(List.of(), shows.search("stranger", "Hulu", 1990, 2030));
  }

  @Test
  void onlyTheWordsDecideTheOrder() throws Exception {
    shows.refresh();
    // Breaking Bad was indexed first, but Black Mirror matches two of the words.
    assertEquals(
        List.of("Black Mirror", "Breaking Bad"),
        shows.search("breaking black mirror", "Netflix", 1990, 2030));
  }

  @Test
  void punctuationInTheInputIsNotSyntax() throws Exception {
    shows.refresh();
    assertEquals(
        List.of("Stranger Things"), shows.search("stranger* OR (things", "Netflix", 1990, 2030));
  }

  @Test
  void puttingTheSameIdAgainReplacesTheShow() throws Exception {
    shows.put(retitled(show("ST-001"), "Upside Down"));
    shows.refresh();
    assertEquals(List.of(), shows.search("stranger", "Netflix", 1990, 2030));
    assertEquals(List.of("Upside Down"), shows.search("upside", "Netflix", 1990, 2030));
    assertEquals(30, shows.sortedByPlatform(MatchAllDocsQuery.INSTANCE, 100).size());
  }

  @Test
  void docValuesPutTheShowsInPlatformOrder() throws Exception {
    shows.refresh();
    List<String> platforms =
        shows.sortedByPlatform(MatchAllDocsQuery.INSTANCE, 30).stream()
            .map(id -> show(id).platforms().stream().sorted().findFirst().orElseThrow())
            .toList();
    assertEquals(platforms.stream().sorted().toList(), platforms);
  }

  @Test
  void theNearestVectorComesFirst() throws Exception {
    shows.refresh();
    float[] query = show("ST-001").embedding();
    List<String> ids = shows.nearest(query, 3);
    assertEquals(3, ids.size());
    assertArrayEquals(query, show(ids.get(0)).embedding()); // shows can share an embedding
    assertEquals(3, ids.stream().distinct().count());
  }
}
