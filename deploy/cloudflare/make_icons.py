"""Generate site icons in static/ from the brand logo (white background, black cube).

Run from the repo root:  python3 deploy/cloudflare/make_icons.py   (needs Pillow)
"""
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
# The 1.1 beta cube logo (the page's #brand-icon); packaged with a content hash.
LOGO = next((HERE.parent.parent / "work/ailifang/assets").glob("lifang-logo-*.webp"))
STATIC = HERE / "static"
MARGIN = 0.06          # padding around the cube, as a share of the icon side
WHITE_THRESHOLD = 60   # flood-fill tolerance for the off-white background


def transparent_cube(path):
    """Cut the outer white background away; white letters inside the cube stay."""
    img = Image.open(path).convert("RGBA")
    marker = (255, 0, 255, 0)
    w, h = img.size
    for corner in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if img.getpixel(corner) != marker:
            ImageDraw.floodfill(img, corner, marker, thresh=WHITE_THRESHOLD)
    alpha = img.getchannel("A").point(lambda a: 0 if a == 0 else 255)
    out = img.copy()
    out.putalpha(alpha)
    return out.crop(out.getbbox())


def square(img, side, background=None):
    inner = round(side * (1 - 2 * MARGIN))
    scale = inner / max(img.size)
    resized = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS)
    canvas = Image.new("RGBA", (side, side), background or (0, 0, 0, 0))
    canvas.alpha_composite(resized, ((side - resized.width) // 2, (side - resized.height) // 2))
    return canvas


def main():
    cube = transparent_cube(LOGO)
    square(cube, 32).save(STATIC / "favicon.png", optimize=True)
    square(cube, 256).save(STATIC / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    # iOS fills transparency with black, so the touch icon keeps the white background.
    square(cube, 180, (255, 255, 255, 255)).convert("RGB").save(STATIC / "apple-touch-icon.png", optimize=True)
    square(cube, 512).save(STATIC / "assets/logo-mark.png", optimize=True)
    print("icons written to", STATIC)


if __name__ == "__main__":
    main()
