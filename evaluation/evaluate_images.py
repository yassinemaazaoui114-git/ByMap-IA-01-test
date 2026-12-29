"""Measure the distances that justify REUSE_LIMIT.

    python evaluation/evaluate_images.py

The limit is chosen on one half of the images and checked on the other half.
"""
import io
import random
import sys
from pathlib import Path

import pandas as pd
from PIL import Image, ImageEnhance

sys.path.insert(0, str(Path(__file__).parent.parent))
from app.images import REUSE_LIMIT, cut, distance, fingerprint, image_hash

FOLDER = Path("data/images/originals")
LIMITS = [4, 6, 8, 10, 12, 14]


def jpeg(image, quality):
    memory = io.BytesIO()
    image.save(memory, "JPEG", quality=quality)
    return Image.open(memory)


def crop(image, part, r):
    """Like a real user: the cut is anywhere, not in the centre."""
    return cut(image, part, r.random(), r.random())


CHANGES = {
    "compressed, quality 30": lambda image, r: jpeg(image, 30),
    "compressed, quality 10": lambda image, r: jpeg(image, 10),
    "half size": lambda image, r: image.resize((image.width // 2, image.height // 2)),
    "brighter by 30 %": lambda image, r: ImageEnhance.Brightness(image).enhance(1.3),
    "cropped by 5 %": lambda image, r: crop(image, 0.05, r),
    "cropped by 10 %": lambda image, r: crop(image, 0.10, r),
    "cropped by 20 %": lambda image, r: crop(image, 0.20, r),
    "cropped by 30 %": lambda image, r: crop(image, 0.30, r),
    "cropped by 10 % + quality 30": lambda image, r: jpeg(crop(image, 0.10, r), 30),
}


def closest(image, known):
    new_hash = image_hash(image)
    return min(distance(new_hash, stored) for stored in known)


def same_template(a, b):
    return a.replace("_other_offer", "") == b.replace("_other_offer", "")


def report(title, files):
    r = random.Random(42)
    images = {file.stem: Image.open(file).convert("RGB") for file in files}
    known = {name: fingerprint(image) for name, image in images.items()}

    copies = pd.DataFrame([{"change": change, "distance": closest(make(image, r), known[name])}
                           for change, make in CHANGES.items() for name, image in images.items() for _ in range(3)])
    different = pd.Series([closest(images[a], known[b]) for a in images for b in images if not same_template(a, b)])
    twins = [closest(images[a], known[b]) for a in images for b in images if a != b and same_template(a, b)]

    print(f"\n=== {title}: {len(files)} images ===")
    table = copies.groupby("change", sort=False)["distance"].agg(["min", "median", "max"])
    for limit in LIMITS:
        table[f"<={limit}"] = copies.groupby("change", sort=False)["distance"].apply(lambda d: f"{(d <= limit).mean():.0%}")
    print("Copies: distance to their original, and share found for each possible limit")
    print(table.to_string())
    print(f"Different images ({len(different)} comparisons): min {different.min()}, median {different.median():.0f}")
    print("Wrongly called reused:", {f"<={limit}": int((different <= limit).sum()) for limit in LIMITS})
    print("Same template, other offer (distance):", twins)


if __name__ == "__main__":
    files = sorted(FOLDER.glob("*.jpg"))
    others = [file for file in files if "poster" not in file.stem]
    # a poster and its twin with another offer stay in the same half
    tuning = others[::2] + [file for file in files if file.stem in ("poster_a", "poster_a_other_offer", "poster_c")]
    print("Limit used by the program:", REUSE_LIMIT, "of 64")
    report("Images used to choose the limit", tuning)
    report("Other images, used to check it", [file for file in files if file not in tuning])
