---
title: Compress audio folder using FFMPEG and Python
date: 2026-12-25
language: python
---

```{.py file="compress.py" label="Compress"}
import shutil
import subprocess
from pathlib import Path

from mutagen import File

SOURCE = Path("songs")
TARGET = Path("songs_tiny")
EXTENSIONS = {".mp3", ".m4a", ".flac", ".wav", ".ogg", ".opus"}

for path in sorted(SOURCE.rglob("*")):
    if path.suffix.lower() not in EXTENSIONS or path.name.startswith("."):
        continue
    output = TARGET / path.relative_to(SOURCE).with_suffix(".mp3")
    if output.exists():
        print(f"Skipped (Already done): {path}")
        continue
    output.parent.mkdir(parents=True, exist_ok=True)
    audio = File(path)
    bitrate = getattr(getattr(audio, "info", None), "bitrate", 0)
    if path.suffix.lower() == ".mp3" and 0 < bitrate <= 70000:
        shutil.copy2(path, output)
        print(f"Copied: {path}")
        continue
    metadata = "0:s:0" if path.suffix.lower() in {".ogg", ".opus"} else "0"
    result = subprocess.run([
        "ffmpeg", "-loglevel", "error", "-n", "-i", str(path),
        "-map", "0:a:0", "-map", "0:v?", "-c:v", "copy",
        "-map_metadata", metadata, "-id3v2_version", "3",
        "-c:a", "libmp3lame", "-ac", "1", "-b:a", "64k", str(output),
    ])
    if result.returncode:
        output.unlink(missing_ok=True)
        print(f"Failed: {path}")
    else:
        print(f"Compressed: {path}")
```
