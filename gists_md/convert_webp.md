---
title: Convert to Webp using Python
date: 2026-12-25
language: python
---

```{.py file="convert_webp.py" label="Convert Webp"}
"""
python3 convert_webp.py /path/to/images        # whole folder
python3 convert_webp.py /path/to/photo.png     # single file
"""

import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT, Q, MAXW = Path(sys.argv[1]), 80, 1920

files = [ROOT] if ROOT.is_file() else ROOT.rglob("*")

for p in files:
    if p.suffix.lower() not in {".webp", ".jpg", ".jpeg", ".png"}:
        continue
    out = p.with_suffix(".webp")
    tmp = out.with_name("tmp.webp")
    with Image.open(p) as im:
        im = ImageOps.exif_transpose(im)
        if im.width > MAXW:
            im = im.resize((MAXW, im.height * MAXW // im.width), Image.LANCZOS)
        im.save(tmp, "WEBP", quality=Q, method=6)
    tmp.replace(out)
    if p != out:
        p.unlink()
    print(p, "->", out.stat().st_size // 1024, "KB")
```
