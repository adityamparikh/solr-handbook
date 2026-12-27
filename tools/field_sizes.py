"""Measures the disk space that each copy of a text field takes in Solr (§3.12).

Usage: python3 tools/field_sizes.py movies.json title|extract [http://localhost:8983/solr/]

movies.json: https://github.com/prust/wikipedia-movie-data (film data from Wikipedia).
Each copy gets a temporary collection named size_*, merged to one segment and then deleted.
Needs a SolrCloud node. The sizes in the book are from Solr 10.1.0.
"""
import json
import sys
import time
import urllib.error
import urllib.request as R

if len(sys.argv) < 3:
    sys.exit(__doc__)
B = sys.argv[3] if len(sys.argv) > 3 else "http://localhost:8983/solr/"


def call(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = R.Request(B + path, data, {"Content-Type": "application/json"})
    try:
        return json.load(R.urlopen(request, timeout=300))
    except urllib.error.HTTPError as e:
        sys.exit(path + " " + e.read().decode()[:600])


LOWER = {"name": "lowercase"}


def text(*filters):
    return {"tokenizer": {"name": "standard"}, "filters": [LOWER, *filters]}


def reverse(with_original):
    return text({"class": "solr.ReversedWildcardFilterFactory", "withOriginal": with_original,
                 "maxPosAsterisk": "3", "maxPosQuestion": "2", "maxFractionAsterisk": "0.33"})


STEMMED = {"tokenizer": {"name": "standard"},
           "filters": [{"name": "englishPossessive"}, LOWER,
                       {"name": "stop", "words": "lang/stopwords_en.txt", "ignoreCase": "true"},
                       {"class": "solr.SnowballPorterFilterFactory", "language": "English"}]}
EDGE = {"name": "edgeNGram", "minGramSize": "1", "maxGramSize": "15", "preserveOriginal": "true"}
NGRAM = {"class": "solr.NGramFilterFactory", "minGramSize": "3", "maxGramSize": "6",
         "preserveOriginal": "true"}

# name -> (index analyzer or None for a string, extra type properties, field properties)
INDEXED = {"indexed": True, "stored": False}
COPIES = {
    "stored original": (None, {"docValues": "false"}, {"indexed": False, "stored": True}),
    "stemmed text": (STEMMED, {}, INDEXED),
    "words as typed": (text(), {}, INDEXED),
    "string": (None, {"docValues": "true"}, INDEXED),
    "string, no docValues": (None, {"docValues": "false"}, INDEXED),
    "words and reversed": (reverse("true"), {}, INDEXED),
    "reversed only": (reverse("false"), {}, INDEXED),
    "prefixes": (text(EDGE), {}, INDEXED),
    "n-grams, 3 to 6": (text(NGRAM), {}, INDEXED),
}


def measure(number, values, copy):
    name = f"size_{number}"
    call(f"admin/collections?action=CREATE&name={name}&numShards=1&replicationFactor=1")
    call(name + "/config", {"set-user-property": {"update.autoCreateFields": "false"}})
    if copy:
        analyzer, type_props, field_props = copy
        kind = {"name": "size_type", "class": "solr.StrField", **type_props}
        if analyzer:
            kind = {"name": "size_type", "class": "solr.TextField", "positionIncrementGap": "100",
                    "indexAnalyzer": analyzer, "queryAnalyzer": text()}
        call(name + "/schema", {"add-field-type": kind})
        call(name + "/schema", {"add-field": {"name": "f", "type": "size_type", **field_props}})
    docs = [{"id": str(i), **({"f": v} if copy else {})} for i, v in enumerate(values)]
    for i in range(0, len(docs), 5000):
        call(name + "/update", docs[i:i + 5000])
    call(name + "/update?commit=true&optimize=true&maxSegments=1", {})
    call(name + "/update?commit=true", {})
    time.sleep(1.5)
    cores = call("admin/cores?action=STATUS")["status"]
    index = next(v["index"] for k, v in cores.items() if k.startswith(name + "_shard"))
    assert index["segmentCount"] == 1 and index["numDocs"] == len(values), index
    call(f"admin/collections?action=DELETE&name={name}")
    call(f"admin/configs?action=DELETE&name={name}.AUTOCREATED")
    return index["sizeInBytes"]


films = [film for film in json.load(open(sys.argv[1])) if film.get("extract")]
values = [film[sys.argv[2]] for film in films]
average = sum(len(v.encode()) for v in values) / len(values)
print(f"{len(values)} films, {average:.1f} bytes of text each")
base = measure(0, values, None)
for number, (label, copy) in enumerate(COPIES.items(), 1):
    print(f"{label:22} {(measure(number, values, copy) - base) / len(values):6.1f} bytes", flush=True)
