"""Measures the disk space that each copy of a text field takes in Solr (§3.12).

  python3 tools/field_sizes.py docs.json FIELD [--with OTHER_FIELD] [--solr URL]

docs.json is a JSON array of documents, or one document per line. Documents without the
field are skipped. --with also skips those without OTHER_FIELD.

The numbers in the book are from Solr 10.1.0 and
https://raw.githubusercontent.com/prust/wikipedia-movie-data/master/movies.json:

  python3 tools/field_sizes.py movies.json title --with extract
  python3 tools/field_sizes.py movies.json extract

Use a test server in SolrCloud mode. Each copy gets a temporary collection named size_*,
merged to one segment and then deleted.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request as R

parser = argparse.ArgumentParser(description="Measures what each copy of a field costs on disk.")
parser.add_argument("docs", help="JSON array, or one JSON document per line")
parser.add_argument("field")
parser.add_argument("--with", dest="other", help="skip documents without this field")
parser.add_argument("--solr", default="http://localhost:8983/solr/")
args = parser.parse_args()
B = args.solr.rstrip("/") + "/"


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


with open(args.docs, encoding="utf-8") as source:
    content = source.read()
docs = (json.loads(content) if content.lstrip().startswith("[")
        else [json.loads(line) for line in content.splitlines() if line.strip()])
values = [d[args.field] for d in docs if d.get(args.field) and (not args.other or d.get(args.other))]
if not values or not isinstance(values[0], str):
    sys.exit(f"No text found in the field {args.field!r}.")
average = sum(len(v.encode()) for v in values) / len(values)
print(f"{len(values)} documents, {average:.1f} bytes of text each")
base = measure(0, values, None)
for number, (label, copy) in enumerate(COPIES.items(), 1):
    print(f"{label:22} {(measure(number, values, copy) - base) / len(values):6.1f} bytes", flush=True)
