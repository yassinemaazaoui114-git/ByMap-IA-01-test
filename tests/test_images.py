from pathlib import Path

from PIL import Image

from app.images import cut, find_reused, fingerprint

FOLDER = Path("data/images/originals")
known = {name: fingerprint(Image.open(FOLDER / f"{name}.jpg")) for name in ("table_1", "street_1")}


def test_smaller_copy_is_found():
    copy = Image.open(FOLDER / "table_1.jpg").resize((320, 240))
    assert find_reused(copy, known)[0] == "table_1"


def test_cropped_copy_is_found():
    copy = cut(Image.open(FOLDER / "street_1.jpg"), 0.1, 0.3, 0.8)
    assert find_reused(copy, known)[0] == "street_1"


def test_another_image_is_not_reused():
    assert find_reused(Image.open(FOLDER / "table_2.jpg"), known) is None


def test_nothing_known_yet():
    assert find_reused(Image.open(FOLDER / "table_1.jpg"), {}) is None
