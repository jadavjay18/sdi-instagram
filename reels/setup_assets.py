"""Put the fonts and logo tile where the Baggu series code expects them (reels/series/assets/).

Uses files already in this repo: fonts/Poppins-*.ttf and assets/logo.b64.
Run from the repo root:  python reels/setup_assets.py
"""
import base64
import io
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "reels" / "series" / "assets"


def build_tile(size=260):
    """Rounded logo tile (amber-brown frame, cream inside) used on the end card."""
    raw = (ROOT / "assets" / "logo.b64").read_text().strip()
    if raw.startswith("data:"):
        raw = raw.split(",", 1)[1]
    logo = Image.open(io.BytesIO(base64.b64decode(raw))).convert("RGBA")
    s = 4  # draw 4x larger, then shrink, for smooth corners
    w = size * s
    tile = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle([0, 0, w - 1, w - 1], radius=48 * s, fill=(150, 108, 33, 255))
    d.rounded_rectangle([6 * s, 6 * s, w - 1 - 6 * s, w - 1 - 6 * s], radius=42 * s, fill=(248, 236, 220, 255))
    inner = w - 12 * s
    lg = logo.resize((inner, inner), Image.LANCZOS)
    mask = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, inner - 1, inner - 1], radius=42 * s, fill=255)
    tile.paste(lg, (6 * s, 6 * s), mask)
    return tile.resize((size, size), Image.LANCZOS)


def main():
    (DEST / "fonts").mkdir(parents=True, exist_ok=True)
    for name in ("Poppins-Bold.ttf", "Poppins-Medium.ttf"):
        shutil.copyfile(ROOT / "fonts" / name, DEST / "fonts" / name)
    build_tile().save(DEST / "logo_tile.png")
    print("Assets ready in", DEST)


if __name__ == "__main__":
    main()
