#!/usr/bin/env python3
"""Copy tested code from code/ into the chapters.

In a source file, mark a region:      // snippet:name  ...  // end:name
In a chapter, put this above a block: <!-- snippet: path/under/code#name -->
Leave out "#name" to print the whole file.

    python3 tools/snippets.py           rewrite the blocks
    python3 tools/snippets.py --check   fail if a block differs from the code (used in CI)
"""
import pathlib, re, sys, textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOCK = re.compile(r"(<!-- snippet: (\S+?)(?:#(\S+))? -->\n+```\w+\n)(.*?)(^```$)", re.S | re.M)


def source(path, name):
    files = [p for p in (ROOT / "code/src").rglob(path) if p.is_file()]
    if len(files) != 1:
        sys.exit(f"{path}: expected one file under code/src, found {len(files)}")
    text = files[0].read_text()
    if not name:
        return text.strip("\n")
    m = re.search(rf"^[^\n]*// snippet:{re.escape(name)}\n(.*?)^[^\n]*// end:{re.escape(name)}$", text, re.S | re.M)
    if not m:
        sys.exit(f"{path}: no region named {name}")
    return textwrap.dedent(m.group(1)).strip("\n")


def lint(chapter, text):
    """Catch the two slips that silently garble a page: a missing fence and a picture glued to a paragraph."""
    lines, code = text.split("\n"), False
    for n, line in enumerate(lines, 1):
        if line.startswith("```"):
            code = not code
        elif not code and line.startswith("![") and lines[n - 2]:
            sys.exit(f"{chapter.name}:{n}: put a blank line before the picture")
    if code:
        sys.exit(f"{chapter.name}: a code block is not closed")


def main():
    check, stale, total = "--check" in sys.argv, [], 0
    for chapter in sorted((ROOT / "chapters").glob("*.qmd")):
        old = chapter.read_text()
        lint(chapter, old)
        def fill(m):
            nonlocal total
            total += 1
            return m[1] + source(m[2], m[3]) + "\n" + m[5]
        new = BLOCK.sub(fill, old)
        if old.count("<!-- snippet:") != len(BLOCK.findall(old)):
            sys.exit(f"{chapter.name}: a snippet marker has no code block right below it")
        if new != old:
            stale.append(chapter.name)
            if not check:
                chapter.write_text(new)
    if check and stale:
        sys.exit("Out of date, run python3 tools/snippets.py: " + ", ".join(stale))
    print(f"{total} snippets " + ("match the code" if check else f"written, changed: {stale or 'none'}"))


main()
