// SPDX-License-Identifier: Apache-2.0

package solrbook.search;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.apache.solr.client.solrj.SolrClient;
import org.apache.solr.client.solrj.request.SolrQuery;
import org.apache.solr.client.solrj.request.schema.AnalyzerDefinition;
import org.apache.solr.client.solrj.request.schema.FieldTypeDefinition;
import org.apache.solr.client.solrj.request.schema.SchemaRequest;

/**
 * Partial and exact matching in one query (§3.12 of the handbook): the same title is
 * indexed four ways, from strictest to loosest, and one eDisMax query searches them all.
 *
 * <p>The collection must already have a stemmed {@code title} field (see
 * {@link solrbook.indexing.ShowsSchema}).
 */
public final class PartialExactSearch {

  private PartialExactSearch() {}

  /** Adds the three extra copies of {@code title}. Run before indexing. */
  public static void addFields(SolrClient client, String collection) throws Exception {
    Map<String, Object> standard = Map.of("name", "standard");
    Map<String, Object> lowercase = Map.of("name", "lowercase");

    // The whole title as one lower-cased term.
    addType(
        client,
        collection,
        "text_exact",
        analyzer(Map.of("name", "keyword"), List.of(lowercase, Map.of("name", "trim"))),
        null);
    // Each word as typed: no stemming, no stop words.
    addType(client, collection, "text_words", analyzer(standard, List.of(lowercase)), null);
    // Every prefix of every word, at index time only.
    addType(
        client,
        collection,
        "text_prefix",
        analyzer(
            standard,
            List.of(
                lowercase,
                Map.of(
                    "name", "edgeNGram",
                    "minGramSize", "1",
                    "maxGramSize", "15",
                    "preserveOriginal", "true"))),
        analyzer(standard, List.of(lowercase)));

    for (String suffix : List.of("exact", "words", "prefix")) {
      Map<String, Object> field = new LinkedHashMap<>();
      field.put("name", "title_" + suffix);
      field.put("type", "text_" + suffix);
      field.put("indexed", true);
      field.put("stored", false);
      new SchemaRequest.AddField(field).process(client, collection);
    }
    new SchemaRequest.AddCopyField("title", List.of("title_exact", "title_words", "title_prefix"))
        .process(client, collection);
  }

  // snippet:title-query
  /** One query over all four copies; the boosts put the strictest match first. */
  public static SolrQuery titleQuery(String userInput) {
    SolrQuery q = new SolrQuery(UserInput.escape(userInput));
    q.set("defType", "edismax");
    q.set("qf", "title_words^10 title^3 title_prefix");
    q.set("sow", "true"); // score word by word, even though the fields analyze differently
    q.set("mm", "2<-1"); // one or two words: all must match; more: one may be missing
    q.set("tie", "0");
    // The whole title equals the whole input: a flat bonus, whatever BM25 thinks.
    q.set("bq", "({!field f=title_exact v=$raw})^=1000");
    q.set("raw", userInput);
    q.setFields("id", "title", "score");
    return q;
  }
  // end:title-query

  // snippet:exact-only
  /** Exact only: the title is the input, give or take letter case. */
  public static SolrQuery exactTitleQuery(String userInput) {
    SolrQuery q = new SolrQuery("{!field f=title_exact v=$title_input}");
    q.set("title_input", userInput);
    q.setFields("id", "title", "score");
    return q;
  }
  // end:exact-only

  private static AnalyzerDefinition analyzer(
      Map<String, Object> tokenizer, List<Map<String, Object>> filters) {
    AnalyzerDefinition a = new AnalyzerDefinition();
    a.setTokenizer(tokenizer);
    a.setFilters(filters);
    return a;
  }

  private static void addType(
      SolrClient client,
      String collection,
      String name,
      AnalyzerDefinition index,
      AnalyzerDefinition query)
      throws Exception {
    FieldTypeDefinition def = new FieldTypeDefinition();
    Map<String, Object> attrs = new LinkedHashMap<>();
    attrs.put("name", name);
    attrs.put("class", "solr.TextField");
    attrs.put("positionIncrementGap", "100");
    def.setAttributes(attrs);
    if (query == null) {
      def.setAnalyzer(index);
    } else {
      def.setIndexAnalyzer(index);
      def.setQueryAnalyzer(query);
    }
    new SchemaRequest.AddFieldType(def).process(client, collection);
  }
}
