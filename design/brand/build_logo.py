"""Builds the KB logo (logo A, chosen by the user) from the real Saira Condensed 700 outlines.

The letters are converted to paths, so the logo never depends on a font loading. The orange
trail is the light trail from the background scene; it cuts through the letters (a real cut,
transparent, so the logo works on any background).

Outputs:
  src/assets/brand/kb-logo.svg   inline logo: letters use currentColor, the trail uses --accent
  public/favicon.svg             tab icon: the logo on a Night tile, with a thicker cut for small sizes
  public/favicon.ico             16, 32 and 48 px raster fallback
  public/apple-touch-icon.png    180 px home screen icon

Run from the repo root after `pnpm build` (it reads the font file Astro downloaded into dist/):
  python -I design/brand/build_logo.py
"""

import re
import sys
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[2]

# Palette A "Night operation" (AGENTS.md)
NIGHT = "#070B11"
SIGNAL_WHITE = "#EAF0F5"
TRACER_ORANGE = "#F0731E"

TRACKING = 10  # font units between K and B (0.01 em)

# Logo proportions, in em (1 em = 1000 font units). Approved in design/mockups/logo-intro.html.
CUT_CENTER = 0.5  # of the cap height, from the baseline
CUT_HEIGHT = 0.075  # transparent gap through the letters
TRAIL_HEIGHT = 0.032  # orange line inside the gap
TRAIL_LEFT = 0.12  # how far the trail starts before K
TRAIL_RIGHT = 0.18  # how far it runs past B
TRAIL_FADE = 0.18  # the tail fades in over the first 18% of the trail

# Favicon: same idea, bolder cut so it survives 16 px.
ICON_VIEW = 64
ICON_RADIUS = 12
ICON_LETTERS_WIDTH = 46
ICON_CUT = 0.16  # of the cap height
ICON_TRAIL = 0.075  # of the cap height


def find_font() -> Path:
    html_file = ROOT / "dist" / "index.html"
    if not html_file.exists():
        sys.exit("dist/index.html not found: run `pnpm build` first.")
    for block in re.findall(r"@font-face\{[^}]*\}", html_file.read_text(encoding="utf-8")):
        if "Saira Condensed" in block and "font-weight:700" in block and "fallback" not in block:
            url = re.search(r'url\("([^"]+\.woff2)"\)', block).group(1)
            return ROOT / "dist" / url.lstrip("/")
    sys.exit("Saira Condensed 700 not found in dist/index.html: run `pnpm build` first.")


font = TTFont(find_font())
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
cap = font["OS/2"].sCapHeight

# K and B with their x offsets, and the ink bounds of the pair.
letters = []
x = 0
for char in "KB":
    name = cmap[ord(char)]
    letters.append((name, x))
    x += font["hmtx"][name][0] + TRACKING

bounds_pen = BoundsPen(glyphs)
for name, dx in letters:
    glyphs[name].draw(TransformPen(bounds_pen, Transform().translate(dx, 0)))
x_min, y_min, x_max, y_max = bounds_pen.bounds
ink_width = x_max - x_min


def draw_letters(pen, transform: Transform) -> None:
    """Draws K and B through `transform`, which maps font units (y up) to the target space."""
    for name, dx in letters:
        glyphs[name].draw(TransformPen(pen, transform.translate(dx, 0)))


def svg_path(transform: Transform) -> str:
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    draw_letters(pen, transform)
    return pen.getCommands()


def fmt(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- inline logo
def build_logo() -> str:
    left = TRAIL_LEFT * 1000
    right = TRAIL_RIGHT * 1000
    width = left + ink_width + right
    height = y_max - y_min
    # font (x, y up) -> svg (x, y down), letters start at `left`
    to_svg = Transform().translate(left - x_min, y_max).scale(1, -1)
    cut_y = y_max - cap * CUT_CENTER
    cut_h = CUT_HEIGHT * 1000
    trail_h = TRAIL_HEIGHT * 1000
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(width)} {fmt(height)}" role="img" aria-label="KB">
  <defs>
    <mask id="kb-cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{fmt(width)}" height="{fmt(height)}">
      <rect width="{fmt(width)}" height="{fmt(height)}" fill="#fff"/>
      <rect y="{fmt(cut_y - cut_h / 2)}" width="{fmt(width)}" height="{fmt(cut_h)}" fill="#000"/>
    </mask>
    <linearGradient id="kb-trail" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" style="stop-color:var(--accent, {TRACER_ORANGE});stop-opacity:0"/>
      <stop offset="{TRAIL_FADE}" style="stop-color:var(--accent, {TRACER_ORANGE})"/>
    </linearGradient>
  </defs>
  <path fill="currentColor" mask="url(#kb-cut)" d="{svg_path(to_svg)}"/>
  <rect y="{fmt(cut_y - trail_h / 2)}" width="{fmt(width)}" height="{fmt(trail_h)}" fill="url(#kb-trail)"/>
</svg>
"""


# ---------------------------------------------------------------- favicon geometry
def icon_geometry(size: float):
    """Transform and cut/trail boxes for a square tile `size` units wide."""
    scale = size / ICON_VIEW * ICON_LETTERS_WIDTH / ink_width
    letters_h = (y_max - y_min) * scale
    left = (size - ink_width * scale) / 2
    top = (size - letters_h) / 2
    transform = Transform().translate(left - x_min * scale, top + y_max * scale).scale(scale, -scale)
    cut_y = top + (y_max - cap * CUT_CENTER) * scale
    cut_h = cap * ICON_CUT * scale
    trail_h = cap * ICON_TRAIL * scale
    margin = size * 6 / ICON_VIEW
    return transform, cut_y, cut_h, trail_h, margin


def build_favicon() -> str:
    size = ICON_VIEW
    transform, cut_y, cut_h, trail_h, margin = icon_geometry(size)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}">
  <defs>
    <mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="{size}" height="{size}">
      <rect width="{size}" height="{size}" fill="#fff"/>
      <rect y="{fmt(cut_y - cut_h / 2)}" width="{size}" height="{fmt(cut_h)}" fill="#000"/>
    </mask>
    <linearGradient id="trail" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0" stop-color="{TRACER_ORANGE}" stop-opacity="0"/>
      <stop offset="{TRAIL_FADE}" stop-color="{TRACER_ORANGE}"/>
    </linearGradient>
  </defs>
  <rect width="{size}" height="{size}" rx="{ICON_RADIUS}" fill="{NIGHT}"/>
  <path fill="{SIGNAL_WHITE}" mask="url(#cut)" d="{svg_path(transform)}"/>
  <rect x="{fmt(margin)}" y="{fmt(cut_y - trail_h / 2)}" width="{fmt(size - 2 * margin)}" height="{fmt(trail_h)}" fill="url(#trail)"/>
</svg>
"""


# ---------------------------------------------------------------- raster icons
class PolygonPen(BasePen):
    """Flattens glyph outlines into polygons (one per contour)."""

    def __init__(self, glyph_set, steps=24):
        super().__init__(glyph_set)
        self.contours, self.current, self.steps = [], [], steps

    def _moveTo(self, pt):
        self.current = [pt]

    def _lineTo(self, pt):
        self.current.append(pt)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.current[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            m = 1 - t
            self.current.append(tuple(m**3 * a + 3 * m * m * t * b + 3 * m * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3)))

    def _qCurveToOne(self, p1, p2):
        p0 = self.current[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            m = 1 - t
            self.current.append(tuple(m * m * a + 2 * m * t * b + t * t * c for a, b, c in zip(p0, p1, p2)))

    def _closePath(self):
        self.contours.append(self.current)
        self.current = []

    _endPath = _closePath


def hex_rgb(value: str):
    return tuple(int(value[i : i + 2], 16) for i in (1, 3, 5))


def render_icon(size: int, rounded: bool) -> Image.Image:
    work = 1024  # supersampled, then downscaled for smooth edges
    transform, cut_y, cut_h, trail_h, margin = icon_geometry(work)
    image = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if rounded:
        draw.rounded_rectangle([0, 0, work - 1, work - 1], radius=work * ICON_RADIUS / ICON_VIEW, fill=NIGHT)
    else:
        draw.rectangle([0, 0, work, work], fill=NIGHT)

    pen = PolygonPen(glyphs)
    draw_letters(pen, transform)
    letters_mask = Image.new("1", (work, work), 0)
    for contour in pen.contours:  # even-odd fill keeps the counters of B open
        shape = Image.new("1", (work, work), 0)
        ImageDraw.Draw(shape).polygon(contour, fill=1)
        letters_mask = ImageChops.logical_xor(letters_mask, shape)
    image.paste(hex_rgb(SIGNAL_WHITE) + (255,), (0, 0, work, work), letters_mask.convert("L"))

    draw.rectangle([0, cut_y - cut_h / 2, work, cut_y + cut_h / 2], fill=NIGHT)  # the cut, on the Night tile

    trail = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    trail_draw = ImageDraw.Draw(trail)
    x0, x1 = int(margin), int(work - margin)
    fade = (x1 - x0) * TRAIL_FADE
    for x in range(x0, x1):
        alpha = int(255 * min(1.0, (x - x0) / fade))
        trail_draw.line([(x, cut_y - trail_h / 2), (x, cut_y + trail_h / 2)], fill=hex_rgb(TRACER_ORANGE) + (alpha,))
    image = Image.alpha_composite(image, trail)
    if rounded:  # keep the corners transparent after drawing the cut across the tile
        corner_mask = Image.new("L", (work, work), 0)
        ImageDraw.Draw(corner_mask).rounded_rectangle([0, 0, work - 1, work - 1], radius=work * ICON_RADIUS / ICON_VIEW, fill=255)
        image.putalpha(ImageChops.multiply(image.getchannel("A"), corner_mask))
    return image.resize((size, size), Image.LANCZOS)


def main() -> None:
    logo_file = ROOT / "src" / "assets" / "brand" / "kb-logo.svg"
    logo_file.parent.mkdir(parents=True, exist_ok=True)
    logo_file.write_text(build_logo(), encoding="utf-8")
    (ROOT / "public" / "favicon.svg").write_text(build_favicon(), encoding="utf-8")
    icons = {size: render_icon(size, rounded=True) for size in (48, 32, 16)}
    icons[48].save(ROOT / "public" / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[icons[32], icons[16]])
    render_icon(180, rounded=False).convert("RGB").save(ROOT / "public" / "apple-touch-icon.png")
    print(f"font: {font['name'].getDebugName(4)}; ink {ink_width:.0f}x{y_max - y_min:.0f} units")
    for path in (logo_file, ROOT / "public/favicon.svg", ROOT / "public/favicon.ico", ROOT / "public/apple-touch-icon.png"):
        print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
