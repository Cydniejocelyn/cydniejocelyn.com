#!/usr/bin/env python3
"""Phone frames from Costa Rica (April 2026) for the 2027 Retreats hub.

December 2026 rewrite of /retreats/: the page now shows what the week is
(move, rest, explore, eat) with real frames from the trip, not stock. The
sources are iPhone HEIC files in `Costa Rica copy/Pictures  2/`; sips turns
each into a full size JPEG (Pillow here cannot read HEIC), then emit() from
retreat_images.py crops and writes the webp sizes.

If a frame changes, change it here and add the stem to PICK in
build_artifact.py in the same commit.

    python3 tools/retreats_hub_images.py
"""
import os, subprocess, tempfile
from retreat_images import emit, ROOT

SRC = os.path.join(ROOT, "Costa Rica copy", "Pictures  2")
OUT = os.path.join(ROOT, "assets", "img", "retreats")

MAXIME = os.path.join(ROOT, "Costa Rica copy", "Maxime Photos copy")

FRAMES = {
    # Move: the coach laughing waist deep in the pool, mid water workout.
    # A photographer's JPEG, not a phone HEIC, so it is read directly.
    "cr-move":         (os.path.join(MAXIME, "DSC08962.JPG"), [600, 1000], {"ratio": 0.8, "center": (0.5, 0.45)}),
    # The hero: five women barefoot on the beach at sunset, laughing.
    "cr-sunset-group": ("IMG_4672.HEIC", [600, 1000], {"ratio": 0.62, "center": (0.5, 0.62)}),
    # Explore: a zip line over the dry forest. A guest mid-run.
    "cr-zip":          ("IMG_3534.HEIC", [600, 1000], {"ratio": 0.8, "center": (0.5, 0.5)}),
    # Eat: the long table under the open roof, mid lunch.
    "cr-table":        ("IMG_0816.HEIC", [600, 1000], {"ratio": 0.8, "center": (0.5, 0.5)}),
    # Rest: sitting on a towel on the sand while the sun goes down.
    "cr-sand":         ("IMG_4698.HEIC", [600, 1000], {"ratio": 0.8, "center": (0.5, 0.6)}),
}

if __name__ == "__main__":
    tmp = tempfile.mkdtemp()
    for slug, (name, widths, grade) in FRAMES.items():
        if name.upper().endswith(".JPG"):
            emit(name, OUT, slug, widths, grade)
            print("wrote", slug)
            continue
        jpg = os.path.join(tmp, slug + ".jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "95",
                        os.path.join(SRC, name), "--out", jpg], check=True, capture_output=True)
        emit(jpg, OUT, slug, widths, grade)
        print("wrote", slug)
