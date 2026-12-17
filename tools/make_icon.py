"""Generates crisp multi-size Windows .ico and .png app icons for RICH DISC."""
import math
import os
from PIL import Image, ImageDraw, ImageFont


def create_rich_disc_icon(out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    size = 512
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Outer squircle background with subtle indigo glow border
    pad = 24
    radius = 112
    draw.rounded_rectangle(
        [pad - 8, pad - 8, size - pad + 8, size - pad + 8],
        radius=radius + 8,
        fill=(88, 101, 242, 65),
    )
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        fill=(12, 14, 22, 255),
        outline=(99, 102, 241, 255),
        width=12,
    )

    # Subtle inner radial aura ring
    cx, cy = size // 2, size // 2
    for r, alpha in [(185, 28), (155, 45), (125, 22)]:
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=(129, 140, 248, alpha),
            width=4,
        )

    # Stylized Discord-inspired visor badge behind the 'R'
    draw.rounded_rectangle(
        [118, 134, 394, 378],
        radius=72,
        fill=(24, 28, 44, 255),
        outline=(88, 101, 242, 180),
        width=6,
    )

    # Bold geometric 'R' glyph drawn purely with polygons/arcs so it's razor-sharp at every size
    fg = (248, 250, 252, 255)
    accent = (129, 140, 248, 255)
    # Left vertical stem
    draw.rounded_rectangle([168, 174, 212, 342], radius=10, fill=fg)
    # Top loop bar + curve
    draw.rounded_rectangle([168, 174, 304, 214], radius=10, fill=fg)
    draw.rounded_rectangle([168, 244, 302, 280], radius=10, fill=fg)
    draw.rounded_rectangle([274, 174, 326, 280], radius=24, fill=fg)
    # Cutout inside the R bowl
    draw.rounded_rectangle([212, 206, 284, 248], radius=10, fill=(24, 28, 44, 255))
    # Diagonal leg
    draw.polygon(
        [(234, 274), (278, 274), (336, 342), (288, 342)],
        fill=accent,
    )

    # Orbiting emerald "LIVE / ONLINE" status dot in bottom-right corner
    dx, dy, dr = 384, 384, 48
    draw.ellipse(
        [dx - dr - 12, dy - dr - 12, dx + dr + 12, dy + dr + 12],
        fill=(12, 14, 22, 255),
    )
    draw.ellipse(
        [dx - dr, dy - dr, dx + dr, dy + dr],
        fill=(34, 197, 94, 255),
        outline=(187, 247, 208, 230),
        width=6,
    )

    # Save 256x256 PNG and multi-resolution ICO
    png_256 = img.resize((256, 256), Image.Resampling.LANCZOS)
    png_path = os.path.join(out_dir, "icon.png")
    ico_path = os.path.join(out_dir, "icon.ico")
    png_256.save(png_path, format="PNG")
    img.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"Generated {png_path} and {ico_path}")


if __name__ == "__main__":
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
    create_rich_disc_icon(base)
