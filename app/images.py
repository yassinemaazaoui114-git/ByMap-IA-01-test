"""Find reused images with a perceptual hash (dHash).

A normal hash changes completely when one pixel changes. A perceptual hash describes what the image looks like,
so a compressed or slightly cropped copy keeps almost the same hash.
"""
from PIL import Image, ImageOps

SIZE = 8            # 8 x 8 comparisons = a hash of 64 bits
REUSE_LIMIT = 10    # under or equal: same image. Justified by evaluation/evaluate_images.py


def image_hash(image):
    """Make the image tiny and grey, then ask for each pixel: is it brighter than its right neighbour?"""
    image = image.convert("L").resize((SIZE + 1, SIZE), Image.Resampling.LANCZOS)
    pixels = list(image.tobytes())
    rows = [pixels[start:start + SIZE + 1] for start in range(0, len(pixels), SIZE + 1)]
    return [left > right for row in rows for left, right in zip(row, row[1:])]


def distance(hash_a, hash_b):
    """The number of different answers: 0 = same look, about 32 = nothing in common."""
    return sum(a != b for a, b in zip(hash_a, hash_b))


def cut(image, part, across, down):
    """Remove `part` of the width and height. across and down (0 to 1) say where the piece we keep is."""
    w, h = image.size
    x, y = int(w * part * across), int(h * part * down)
    return image.crop((x, y, x + int(w * (1 - part)), y + int(h * (1 - part))))


def fingerprint(image):
    """What we store for a known image: its hash, and the hashes of 18 cropped versions (2 sizes, 9 places).

    Cropping moves everything in the tiny image, so one hash alone misses most cropped copies.
    """
    image = ImageOps.exif_transpose(image)
    places = [(part, across, down) for part in (0.1, 0.2) for across in (0, 0.5, 1) for down in (0, 0.5, 1)]
    return [image_hash(image)] + [image_hash(cut(image, *place)) for place in places]


def find_reused(image, known, limit=REUSE_LIMIT):
    """known is a dictionary {name: fingerprint}. Return (name, distance) of the closest image, or None."""
    new_hash = image_hash(ImageOps.exif_transpose(image))
    distances = {name: min(distance(new_hash, stored) for stored in hashes) for name, hashes in known.items()}
    if not distances:
        return None
    name = min(distances, key=distances.get)
    return (name, distances[name]) if distances[name] <= limit else None
