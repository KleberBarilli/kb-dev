"""Renders favicon candidates at their real pixel sizes, for design/mockups/favicon-options.html.

The current favicon (the full logo, scaled down) is hard to read at 16 px. These candidates are
drawn per size with FreeType hinting, so stems land on whole pixels instead of being blurred.

Run from the repo root after `pnpm build` (it reads the font file Astro downloaded into dist/):
  python -I design/brand/favicon_options.py
"""

import re
import sys
import tempfile
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "design" / "brand" / "favicon-options"

NIGHT = (7, 11, 17, 255)
SIGNAL_WHITE = (234, 240, 245, 255)
TRACER_ORANGE = (240, 115, 30, 255)
CAP = 0.688  # Saira cap height, in em
SIZES = (16, 32, 48)


def font_file() -> Path:
    """Saira Condensed 700 from the build, converted from WOFF2 to TTF so FreeType can hint it."""
    html = (ROOT / "dist" / "index.html").read_text(encoding="utf-8")
    for block in re.findall(r"@font-face\{[^}]*\}", html):
        if "Saira Condensed" in block and "font-weight:700" in block and "fallback" not in block:
            woff2 = ROOT / "dist" / re.search(r'url\("([^"]+\.woff2)"\)', block).group(1).lstrip("/")
            font = TTFont(woff2)
            font.flavor = None
            ttf = Path(tempfile.gettempdir()) / "saira-condensed-700.ttf"
            font.save(ttf)
            return ttf
    sys.exit("Saira Condensed 700 not found in dist/index.html: run `pnpm build` first.")


FONT = font_file()


def tile(size: int, fill=NIGHT) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=round(size * 3 / 16), fill=fill)
    return image, draw


def letters(draw, size: int, text: str, cap_px: int, baseline: int, fill) -> tuple[int, int]:
    """Draws `text` centered, with its cap height close to `cap_px`. Returns the ink's left and right."""
    font = ImageFont.truetype(str(FONT), round(cap_px / CAP))
    left, _, right, _ = draw.textbbox((0, 0), text, font=font, anchor="ls")
    x = round((size - (right - left)) / 2 - left)
    draw.text((x, baseline), text, font=font, fill=fill, anchor="ls")
    return x + left, x + right


def kb_bar(size: int) -> Image.Image:
    """A: KB intact, the orange trail becomes a bar under the letters."""
    s = size / 16
    image, draw = tile(size)
    cap, gap, bar = round(9 * s), round(1.5 * s), max(2, round(2 * s))
    top = round((size - (cap + gap + bar)) / 2)
    left, right = letters(draw, size, "KB", cap, top + cap, SIGNAL_WHITE)
    draw.rectangle([left, top + cap + gap, right - 1, top + cap + gap + bar - 1], fill=TRACER_ORANGE)
    return image


def k_cut(size: int) -> Image.Image:
    """B: just the K, bigger, with the trail cutting through it like the logo."""
    s = size / 16
    image, draw = tile(size)
    cap = round(11 * s)
    baseline = round((size + cap) / 2)
    letters(draw, size, "K", cap, baseline, SIGNAL_WHITE)
    line = max(1, round(1 * s))
    center = baseline - cap // 2
    margin = max(1, round(1.5 * s))
    draw.rectangle([margin, center - line, size - 1 - margin, center + line - 1 + (line if s < 2 else 0)], fill=NIGHT)
    draw.rectangle([margin, center - line // 2 - (0 if s < 2 else 0), size - 1 - margin, center - line // 2 + line - 1], fill=TRACER_ORANGE)
    return image


def k_bar(size: int) -> Image.Image:
    """C: just the K, intact, with the orange bar under it."""
    s = size / 16
    image, draw = tile(size)
    cap, gap, bar = round(10 * s), round(1.5 * s), max(2, round(2 * s))
    top = round((size - (cap + gap + bar)) / 2)
    letters(draw, size, "K", cap, top + cap, SIGNAL_WHITE)
    margin = round(4 * s)
    draw.rectangle([margin, top + cap + gap, size - 1 - margin, top + cap + gap + bar - 1], fill=TRACER_ORANGE)
    return image


def kb_orange(size: int) -> Image.Image:
    """D: KB in Night on an orange tile. Breaks the palette rule (no large orange fills), so it needs an exception."""
    s = size / 16
    image, draw = tile(size, fill=TRACER_ORANGE)
    cap = round(9.5 * s)
    letters(draw, size, "KB", cap, round((size + cap) / 2), NIGHT)
    return image


CANDIDATES = {"a-kb-bar": kb_bar, "b-k-cut": k_cut, "c-k-bar": k_bar, "d-kb-orange": kb_orange}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, render in CANDIDATES.items():
        for size in SIZES:
            render(size).save(OUT / f"{name}-{size}.png")
    current = Image.open(ROOT / "public" / "favicon.ico")
    for size in SIZES:
        current.size = (size, size)
        current.copy().convert("RGBA").save(OUT / f"current-{size}.png")
    print(f"wrote {len(CANDIDATES) * len(SIZES) + len(SIZES)} files to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
