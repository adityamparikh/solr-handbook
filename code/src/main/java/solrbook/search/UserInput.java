// SPDX-License-Identifier: Apache-2.0

package solrbook.search;

import java.util.Arrays;
import java.util.Locale;
import java.util.stream.Collectors;
import org.apache.solr.client.solrj.util.ClientUtils;

/** Makes text typed by a person safe to use as an eDisMax query (§3.2 of the handbook). */
public final class UserInput {

  private UserInput() {}

  // snippet:escape
  /**
   * Escapes each word, so "What If...?" is a title and not a wildcard. Lower-casing stops
   * AND, OR and NOT from being read as operators.
   */
  public static String escape(String input) {
    return Arrays.stream(input.strip().toLowerCase(Locale.ROOT).split("\\s+"))
        .filter(word -> word.chars().anyMatch(Character::isLetterOrDigit))
        .map(ClientUtils::escapeQueryChars)
        .collect(Collectors.joining(" "));
  }
  // end:escape
}
