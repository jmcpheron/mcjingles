"""Quick shaded pictures of a cookie, straight from its height map (no 3D app needed)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from .relief import Tile

DOUGH = np.array([226, 190, 132], dtype=np.float64)  # baked shortbread
SHADOW = np.array([122, 84, 48], dtype=np.float64)
LIGHT = np.array([-0.45, 0.55, 0.70])  # from the upper left


def shade(tile: Tile, pixels: int = 480, exaggerate: float = 1.6) -> Image.Image:
    """Top-down picture of the cookie, lit from the upper left, on transparency."""
    h = tile.height.astype(np.float64)
    dzdy, dzdx = np.gradient(h * exaggerate, tile.res)
    normal = np.dstack([-dzdx, -dzdy, np.ones_like(h)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    light = LIGHT / np.linalg.norm(LIGHT)
    lit = np.clip(normal @ light, 0.0, 1.0)
    flat = light[2]  # brightness of a level surface
    tone = np.clip(0.5 + (lit - flat) * 1.1 + 0.25 * (h / max(h.max(), 1e-6)), 0.0, 1.0)

    rgb = SHADOW + (DOUGH - SHADOW) * tone[..., None]
    alpha = np.where(h > 0, 255, 0)
    rgba = np.dstack([rgb, alpha]).round().astype(np.uint8)
    image = Image.fromarray(rgba[::-1], "RGBA")  # row 0 of the map is the bottom

    # Square canvas so every cookie preview is the same size.
    side = max(image.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(image, ((side - image.width) // 2, (side - image.height) // 2))
    return canvas.resize((pixels, pixels), Image.LANCZOS)


def contact_sheet(images: list[Image.Image], columns: int = 6, pad: int = 16) -> Image.Image:
    """Lay previews out in a grid on a warm paper background."""
    if not images:
        raise ValueError("no previews to lay out")
    columns = min(columns, len(images))
    rows = -(-len(images) // columns)
    w, h = images[0].size
    sheet = Image.new(
        "RGBA", (columns * w + (columns + 1) * pad, rows * h + (rows + 1) * pad), (250, 245, 236, 255)
    )
    for i, image in enumerate(images):
        x = pad + (i % columns) * (w + pad)
        y = pad + (i // columns) * (h + pad)
        sheet.alpha_composite(image, (x, y))
    return sheet.convert("RGB")


def save(image: Image.Image, path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path
