"""The things we print: test coupons, boards, positive masters, and cookie models."""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import trimesh

from .config import MoldParams
from .mesh import MeshError, rounded_rect_cells, solid_from_heights
from .relief import Tile, cookie_tile
from .shapes import Shape


@dataclass
class Product:
    name: str  # file stem, e.g. "coupon-star"
    kind: str  # coupon | board | master | cookie
    mesh: trimesh.Trimesh
    cookies: int = 1
    dough_ml: float = 0.0

    @property
    def size(self) -> tuple[float, float, float]:
        x, y, z = self.mesh.extents
        return float(x), float(y), float(z)

    def fits_bed(self, bed_mm: float) -> bool:
        x, y, z = self.size
        return max(x, y) <= bed_mm and z <= bed_mm


@dataclass
class BoardLayout:
    name: str
    title: str
    rows: list[list[str]]  # shape names, top row first; "" leaves a cell empty

    @property
    def shape_names(self) -> list[str]:
        return sorted({cell for row in self.rows for cell in row if cell})


def load_board(path: Path) -> BoardLayout:
    with open(path, "rb") as fh:
        data = tomllib.load(fh)
    rows = data.get("rows")
    if not rows or not all(isinstance(r, list) and r for r in rows):
        raise ValueError(f'{path.name}: needs "rows", a list of rows of shape names')
    if len({len(r) for r in rows}) != 1:
        raise ValueError(f"{path.name}: every row must have the same number of cells")
    return BoardLayout(path.stem, str(data.get("title", path.stem)), [list(map(str, r)) for r in rows])


def find_boards(root: Path) -> dict[str, Path]:
    return {p.stem: p for p in sorted((root / "boards").glob("*.toml"))}


def _relief_above(shape: Shape) -> float:
    """Extra depth the mold needs beyond depth_mm for raised detail."""
    raised = shape.detail_mode == "raised" and not shape.detail.is_empty
    return shape.params.relief_mm if raised else 0.0


def _paste(sheet: np.ndarray, tile: Tile, row: int, col: int) -> None:
    """Add a tile's heights into a bigger sheet, centred on grid point (row, col)."""
    ny, nx = tile.height.shape
    r0, c0 = row - ny // 2, col - nx // 2
    if r0 < 0 or c0 < 0 or r0 + ny > sheet.shape[0] or c0 + nx > sheet.shape[1]:
        raise MeshError("a cookie does not fit on its plate; increase the margin")
    sheet[r0 : r0 + ny, c0 : c0 + nx] += tile.height


def _mold_plate(
    name: str,
    kind: str,
    tiles: list[list[Tile | None]],
    extra_depth: float,
    params: MoldParams,
    res: float,
) -> Product:
    """A plate with one mirrored cavity per tile, laid out on a regular grid."""
    present = [t for row in tiles for t in row if t is not None]
    if not present:
        raise MeshError(f"{name}: no cookies to place")
    rows, cols = len(tiles), len(tiles[0])

    # Cell size comes from the biggest cookie, so mixed boards stay on a grid.
    def cells_across(tile: Tile, axis: int) -> int:
        filled = np.flatnonzero(tile.height.max(axis=axis) > 0)
        return int(filled[-1] - filled[0])

    wide = max(cells_across(t, 0) for t in present) * res
    tall = max(cells_across(t, 1) for t in present) * res
    pitch_x = math.ceil((wide + params.gap_mm) / res)
    pitch_y = math.ceil((tall + params.gap_mm) / res)
    edge = math.ceil(params.margin_mm / res)
    span_x = math.ceil(wide / res) + (cols - 1) * pitch_x
    span_y = math.ceil(tall / res) + (rows - 1) * pitch_y
    nx = span_x + 2 * edge + 1
    ny = span_y + 2 * edge + 1

    cavity = np.zeros((ny, nx), dtype=np.float64)
    first_col = edge + math.ceil(wide / res) // 2
    first_row = edge + math.ceil(tall / res) // 2
    dough = 0.0
    for r, row in enumerate(tiles):
        for c, tile in enumerate(row):
            if tile is None:
                continue
            # Row 0 of the layout is the top of the board, the highest y.
            grid_row = first_row + (rows - 1 - r) * pitch_y
            _paste(cavity, tile.mirrored(), grid_row, first_col + c * pitch_x)
            dough += tile.volume_ml

    thickness = params.depth_mm + extra_depth + params.base_mm
    top = thickness - cavity
    cells = rounded_rect_cells(nx, ny, res, params.plate_corner_mm)
    mesh = solid_from_heights(top, res, cells, params.simplify_mm)
    return Product(name, kind, mesh, cookies=len(present), dough_ml=dough)


def make_coupon(shape: Shape, res: float | None = None) -> Product:
    """One cavity in a small plate: a quick print for tuning depth and draft."""
    res = float(res or shape.params.resolution_mm)
    tile = cookie_tile(shape, res)
    return _mold_plate(
        f"coupon-{shape.name}", "coupon", [[tile]], _relief_above(shape), shape.params, res
    )


def make_board(
    layout: BoardLayout, shapes: dict[str, Shape], params: MoldParams, res: float | None = None
) -> Product:
    """A press board: a grid of cavities."""
    res = float(res or params.resolution_mm)
    missing = [n for n in layout.shape_names if n not in shapes]
    if missing:
        raise ValueError(f"board {layout.name!r} uses unknown shape(s): {', '.join(missing)}")
    cache = {n: cookie_tile(shapes[n], res) for n in layout.shape_names}
    tiles = [[cache[cell] if cell else None for cell in row] for row in layout.rows]
    extra = max(_relief_above(shapes[n]) for n in layout.shape_names)
    return _mold_plate(f"board-{layout.name}", "board", tiles, extra, params, res)


def make_master(shape: Shape, res: float | None = None) -> Product:
    """The cookie standing on a plate: pour food-grade silicone over it to cast a mold."""
    params = shape.params
    res = float(res or params.resolution_mm)
    tile = cookie_tile(shape, res)
    edge = math.ceil(params.margin_mm / res)
    ny, nx = tile.height.shape
    sheet = np.zeros((ny + 2 * edge, nx + 2 * edge), dtype=np.float64)
    _paste(sheet, tile, sheet.shape[0] // 2, sheet.shape[1] // 2)
    top = params.master_base_mm + sheet
    cells = rounded_rect_cells(sheet.shape[1], sheet.shape[0], res, params.plate_corner_mm)
    mesh = solid_from_heights(top, res, cells, params.simplify_mm)
    return Product(f"master-{shape.name}", "master", mesh, dough_ml=tile.volume_ml)


def make_cookie(shape: Shape, res: float | None = None) -> Product:
    """The cookie on its own, for pictures and for checking the design."""
    res = float(res or shape.params.resolution_mm)
    tile = cookie_tile(shape, res)
    h = tile.height
    solid = (h[:-1, :-1] > 0) & (h[:-1, 1:] > 0) & (h[1:, 1:] > 0) & (h[1:, :-1] > 0)
    mesh = solid_from_heights(h, res, solid, shape.params.simplify_mm)
    return Product(f"cookie-{shape.name}", "cookie", mesh, dough_ml=tile.volume_ml)
