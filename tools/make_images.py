"""Draw the 24 original images of data/images/originals. Everything is invented and drawn by this code.

    python tools/make_images.py
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FOLDER = Path("data/images/originals")
WIDTH, HEIGHT = 640, 480


def colour(r, low=0, high=255):
    return tuple(r.randint(low, high) for _ in range(3))


def poster(r, title, price):
    """A shop poster: title, price in a circle, a band."""
    image = Image.new("RGB", (WIDTH, HEIGHT), colour(r, 120))
    draw = ImageDraw.Draw(image)
    band = r.randint(60, 300)
    draw.rectangle([0, band, WIDTH, band + r.randint(60, 140)], fill=colour(r, 0, 140))
    x, y, size = r.randint(80, 420), r.randint(180, 300), r.randint(120, 170)
    draw.ellipse([x, y, x + size, y + size], fill=colour(r, 150))
    draw.text((x + 15, y + size / 2 - 22), price, fill="black", font=ImageFont.load_default(38))
    draw.text((r.randint(20, 120), r.randint(20, 70)), title, fill=colour(r, 0, 90), font=ImageFont.load_default(54))
    return image


def table(r):
    """Objects on a table, a little blurred and grainy like a phone photo."""
    image = Image.new("RGB", (WIDTH, HEIGHT), colour(r, 100, 230))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, r.randint(200, 330), WIDTH, HEIGHT], fill=colour(r, 40, 160))
    for _ in range(r.randint(4, 8)):
        x, y, w, h = r.randint(0, 540), r.randint(100, 380), r.randint(50, 180), r.randint(50, 160)
        shape = r.choice([draw.ellipse, draw.rectangle])
        shape([x, y, x + w, y + h], fill=colour(r), outline="black")
    image = image.filter(ImageFilter.GaussianBlur(2))
    noise = Image.frombytes("RGB", image.size, r.randbytes(WIDTH * HEIGHT * 3))
    return Image.blend(image, noise, 0.12)


def street(r):
    """Buildings with windows."""
    image = Image.new("RGB", (WIDTH, HEIGHT), colour(r, 140))
    draw = ImageDraw.Draw(image)
    x = 0
    while x < WIDTH:
        w, top = r.randint(80, 200), r.randint(60, 300)
        draw.rectangle([x, top, x + w, HEIGHT], fill=colour(r, 30, 200))
        for wx in range(x + 12, x + w - 25, 40):
            for wy in range(top + 15, HEIGHT - 40, 55):
                draw.rectangle([wx, wy, wx + 20, wy + 28], fill=colour(r, 150))
        x += w
    return image


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    images = []
    offers = [("Pizza Nour", "9 DT"), ("Salon Yasmine", "25 DT"), ("Sabbat jdid", "45 DT"), ("Fruits frais", "3 DT")]
    for number, (title, price) in enumerate(offers):
        images.append(poster(random.Random(number), title, price))
    # Hard case: another offer with the same template (same random numbers, other words)
    for number, (title, price) in enumerate([("Pizza Thon", "12 DT"), ("Salon Lina", "30 DT")]):
        images.append(poster(random.Random(number), title, price))
    images += [table(random.Random(100 + number)) for number in range(9)]
    images += [street(random.Random(200 + number)) for number in range(9)]
    names = [f"poster_{n}" for n in "abcd"] + ["poster_a_other_offer", "poster_b_other_offer"]
    names += [f"table_{n}" for n in range(1, 10)] + [f"street_{n}" for n in range(1, 10)]
    for name, image in zip(names, images):
        image.save(FOLDER / f"{name}.jpg", quality=92)
    print(len(images), "images written in", FOLDER)


if __name__ == "__main__":
    main()
