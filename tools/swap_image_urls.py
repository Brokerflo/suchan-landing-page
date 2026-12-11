#!/usr/bin/env python3
"""Rewrite image URLs across the site.

The pages reference images by absolute URL (AI Studio serves text files only, so images
cannot live beside the HTML). Before bathroom.suchanrenovations.com stops pointing at
WordPress, upload every image listed in docs/IMAGES.md to the GHL media library, then:

  1. Fill docs/image-map.json with {"<current url>": "<new hosted url>", ...}
  2. Run:  python3 tools/swap_image_urls.py            (dry run, prints what would change)
           python3 tools/swap_image_urls.py --write    (applies it)

Longest URLs are replaced first so sized variants (-1024x622.jpg) never get clipped.
"""
import json, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent
mapping = json.loads((root / "docs" / "image-map.json").read_text(encoding="utf-8"))
mapping = {k: v for k, v in mapping.items() if v and v != k}
write = "--write" in sys.argv
total = 0
for path in sorted(list(root.rglob("*.html")) + list(root.rglob("*.css"))):
    text = path.read_text(encoding="utf-8")
    new = text
    for old in sorted(mapping, key=len, reverse=True):
        new = new.replace(old, mapping[old])
    if new != text:
        n = sum(text.count(o) for o in mapping)
        total += n
        print(f"{path.relative_to(root)}: {n} reference(s)")
        if write:
            path.write_text(new, encoding="utf-8")
print(("Updated" if write else "Would update"), total, "reference(s).", "" if write else "Re-run with --write to apply.")
