#!/usr/bin/env python3
"""Point the site's images and fonts at a new host.

  1. Fill docs/asset-map.json with {"<current url>": "<new hosted url>", ...}
  2. python3 tools/swap_asset_urls.py            (dry run)
     python3 tools/swap_asset_urls.py --write    (applies it to public/)

Longest URLs are replaced first so sized variants (-1024x622.jpg) never get clipped.
"""
import json, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
mapping = {k: v for k, v in json.loads((root / "docs" / "asset-map.json").read_text(encoding="utf-8")).items() if v and v != k}
write, total = "--write" in sys.argv, 0
for path in sorted(p for p in (root / "public").rglob("*") if p.suffix in (".html", ".css", ".js")):
    text = path.read_text(encoding="utf-8")
    new = text
    for old in sorted(mapping, key=len, reverse=True):
        new = new.replace(old, mapping[old])
    if new != text:
        n = sum(text.count(o) for o in mapping); total += n
        print(f"{path.relative_to(root)}: {n} reference(s)")
        if write:
            path.write_text(new, encoding="utf-8")
print(("Updated" if write else "Would update"), total, "reference(s).", "" if write else "Re-run with --write to apply.")
