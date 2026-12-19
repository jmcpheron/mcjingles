"""Turn a shape into a height map of the cookie.

The cookie is described by one number per grid point: how tall it stands above
the baking sheet there. The mold cavity is the same surface turned upside down,
so a height map cannot have overhangs, which is exactly the rule a mold must
obey to let the dough go.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import shapely
from scipy import ndimage

from .config import MoldParams
from .shapes import Shape


@dataclass
class Tile:
    """A cookie's height map on a square grid centred on the cookie."""

    height: np.ndarray  # [ny, nx], mm above the sheet; row 0 is the lowest y
    res: float  # grid spacing, mm

    @property
    def volume_ml(self) -> float:
        return float(self.height.sum()) * self.res * self.res / 1000.0

    @property
    def max_height(self) -> float:
        return float(self.height.max())

    def mirrored(self) -> "Tile":
        """Left-right mirror: what the mold needs so the cookie reads correctly."""
        return Tile(np.ascontiguousarray(self.height[:, ::-1]), self.res)


def wall_profile(d: np.ndarray, params: MoldParams) -> np.ndarray:
    """Cookie height at distance ``d`` in from the outline.

    A straight wall leaning in by the draft angle, an arc of radius
    ``floor_fillet_mm``, then flat at ``depth_mm``.
    """
    depth = params.depth_mm
    k = params.wall_slope
    s = math.hypot(1.0, k)
    radius = params.fillet_mm
    d = np.asarray(d, dtype=np.float64)
    if radius <= 0:
        return np.minimum(k * d, depth)
    d_flat = params.flat_inset_mm  # where the flat top starts
    d_arc = d_flat - radius * k / s  # where wall hands over to arc
    arc = (depth - radius) + np.sqrt(np.clip(radius**2 - (d - d_flat) ** 2, 0.0, None))
    return np.where(d <= d_arc, k * d, np.where(d >= d_flat, depth, arc))


def _smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _inside_distance(geom, xs: np.ndarray, ys: np.ndarray, res: float, band: float):
    """For a grid, which points lie inside ``geom`` and how far in they are.

    Exact distances are only computed for points within ``band`` of the edge;
    deeper points are reported as ``band`` (all the caller needs to know).
    """
    X, Y = np.meshgrid(xs, ys)
    inside = shapely.contains_xy(geom, X, Y)
    dist = np.zeros(X.shape, dtype=np.float64)
    if not inside.any():
        return inside, dist
    rough = ndimage.distance_transform_edt(inside) * res
    near = inside & (rough <= band + 3.0 * res)
    dist[inside] = band
    if near.any():
        pts = shapely.points(X[near], Y[near])
        dist[near] = np.minimum(shapely.distance(geom.boundary, pts), band)
    return inside, dist


def cookie_tile(shape: Shape, res: float | None = None) -> Tile:
    params = shape.params
    res = float(res or params.resolution_mm)

    minx, miny, maxx, maxy = shape.outline.bounds
    half_x = math.ceil(max(abs(minx), abs(maxx)) / res) + 2
    half_y = math.ceil(max(abs(miny), abs(maxy)) / res) + 2
    xs = np.arange(-half_x, half_x + 1) * res
    ys = np.arange(-half_y, half_y + 1) * res

    inside, dist = _inside_distance(shape.outline, xs, ys, res, params.flat_inset_mm)
    height = np.where(inside, wall_profile(dist, params), 0.0)

    if not shape.detail.is_empty and params.relief_mm > 0:
        ramp = max(params.relief_ramp_mm, res)
        in_detail, d_detail = _inside_distance(shape.detail, xs, ys, res, ramp)
        bump = params.relief_mm * _smoothstep(d_detail / ramp)
        sign = 1.0 if shape.detail_mode == "raised" else -1.0
        height = height + np.where(in_detail, sign * bump, 0.0)

    return Tile(np.clip(height, 0.0, None).astype(np.float32), res)
