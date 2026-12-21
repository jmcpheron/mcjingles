"""Cutter, stamp and handle: shape a cookie in two steps instead of one.

The cutter gives the outline. The stamp slides down inside the cutter and
presses the pattern into the dough, which has nowhere to go but into the
pattern. A handle slides into a slot on the stamp's back.

Everything here is described the way it is *used*: the table is z = 0, the
cutter stands on it with its sharp edge down, and the stamp comes down from
above until its back plate lands on the cutter's rim. That stop is what sets
the cookie's thickness.

Each part is then written out the way it is *printed*:

- the cutter rim-down, sharp edge up;
- the stamp back-down, pattern up, so the pattern is printed at full detail
  and nothing overhangs except the roof of the handle slot, a short bridge;
- the handle lying on its side, so it has no overhangs at all.
"""

from __future__ import annotations

import math
from dataclasses import replace

import manifold3d
import numpy as np
import shapely
import trimesh
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from .config import MoldParams
from .mesh import MeshError, heights_solid, prism, to_trimesh
from .products import Product
from .relief import Tile, _inside_distance, _smoothstep, wall_profile
from .shapes import Shape

RIM_THICK_MM = 2.0  # thickness of the cutter's rim
BEVEL_MM = 2.4  # height over which the cutter wall thins to its edge
BEVEL_STEPS = 6
POST_GAP_MM = 0.4  # a hole post stops this far short of the table
SLOT_FLANK_DEG = 30.0  # how far the slot's sides lean from upright
SLOT_ROOF_MM = 1.6  # least plastic left above the handle slot
PAD_WIDTH_MM = 22.0  # the handle's foot, which rests on the stamp's back
PAD_THICK_MM = 3.0
STEM_WIDTH_MM = 10.0
GRIP_RADIUS_MM = 8.0
GRIP_CENTRE_MM = 21.0  # height of the middle of the grip above the stamp's back
TIDY_MM = 0.01  # outlines are tidied to this before they become walls
FAR = 500.0


def _mirror(geom):
    """Left-right mirror. Parts printed face-up are used face-down, which flips them."""
    return affinity.scale(geom, -1.0, 1.0, origin=(0, 0))


def footprint(shape: Shape):
    """The cookie's outline with any holes filled in: what the cutter cuts."""
    filled = unary_union([Polygon(p.exterior) for p in getattr(shape.outline, "geoms", [shape.outline])])
    return filled.simplify(TIDY_MM)  # far finer than a printer can show; keeps the files small


def holes(shape: Shape):
    """Everything cut right through the cookie (the middle of a wreath)."""
    rings = [Polygon(r) for p in getattr(shape.outline, "geoms", [shape.outline]) for r in p.interiors]
    return unary_union(rings) if rings else Polygon()


def _check(params: MoldParams) -> None:
    if params.cookie_mm <= 0:
        raise MeshError("cookie_mm must be more than zero")
    if params.cutter_height_mm < params.cookie_mm + 4.0:
        raise MeshError(
            f"the cutter ({params.cutter_height_mm:g} mm) must stand at least 4 mm taller than "
            f"the cookie ({params.cookie_mm:g} mm), so the stamp is inside it before it touches dough"
        )
    if not 0 < params.cutter_edge_mm <= params.cutter_wall_mm:
        raise MeshError("cutter_edge_mm must be more than zero and no more than cutter_wall_mm")
    if params.cutter_rim_mm <= params.cutter_wall_mm:
        raise MeshError("cutter_rim_mm must be wider than cutter_wall_mm")
    if params.stamp_plate_mm < params.slot_depth_mm + SLOT_ROOF_MM:
        raise MeshError(
            f"stamp_plate_mm ({params.stamp_plate_mm:g}) must be at least slot_depth_mm + "
            f"{SLOT_ROOF_MM:g} mm, or the handle slot cuts through the plate"
        )


# ---------- the cookie this pair of tools makes ----------


def stamped_detail(shape: Shape):
    """The pattern a stamp presses, apart from the edge ridge.

    Unlike a one-piece mold, a stamp can press right to the edge, so this is the
    detail as drawn. It is only kept back from the dimple round each hole, and
    ``border_mm`` adds a ridge round that dimple.
    """
    pattern = shape.drawn
    gaps = holes(shape)
    if gaps.is_empty:
        return pattern
    params = shape.params
    dimple = replace(params, depth_mm=params.cookie_mm).flat_inset_mm + params.detail_margin_mm
    keep_off = gaps.buffer(dimple, quad_segs=16)
    pattern = pattern.difference(keep_off)
    if shape.border_mm > 0:
        ring = gaps.buffer(dimple + shape.border_mm, quad_segs=16).difference(keep_off)
        pattern = unary_union([pattern, ring.intersection(footprint(shape))])
    return pattern


def stamped_heights(shape: Shape, res: float | None = None, cover=None):
    """Height of the cookie's top face on a grid, ignoring where its outline is.

    Flat at ``cookie_mm``, plus the detail and the edge ridge, minus a dimple
    round each hole.
    Returns ``(xs, ys, height)`` in the cookie's own coordinates. The grid is
    just big enough for the cookie, or for ``cover`` if that is given.
    """
    params = shape.params
    res = float(res or params.resolution_mm)
    area = footprint(shape)
    minx, miny, maxx, maxy = (cover if cover is not None else area).bounds
    half_x = math.ceil(max(abs(minx), abs(maxx)) / res) + 3
    half_y = math.ceil(max(abs(miny), abs(maxy)) / res) + 3
    xs = np.arange(-half_x, half_x + 1) * res
    ys = np.arange(-half_y, half_y + 1) * res
    height = np.full((len(ys), len(xs)), params.cookie_mm, dtype=np.float64)

    # Holes: the stamp carries a tapered post, which leaves a dimple with a hole in it.
    gaps = holes(shape)
    if not gaps.is_empty:
        dimple = replace(params, depth_mm=params.cookie_mm)
        reach = dimple.flat_inset_mm
        X, Y = np.meshgrid(xs, ys)
        bx0, by0, bx1, by1 = gaps.buffer(reach + res).bounds
        near = (X >= bx0) & (X <= bx1) & (Y >= by0) & (Y <= by1)
        dist = shapely.distance(gaps, shapely.points(X[near], Y[near]))
        height[near] = np.minimum(height[near], wall_profile(np.minimum(dist, reach), dimple))

    if params.relief_mm > 0:
        ramp = max(params.relief_ramp_mm, res)
        bump = np.zeros_like(height)
        pattern = stamped_detail(shape)
        if not pattern.is_empty:
            in_detail, d_detail = _inside_distance(pattern, xs, ys, res, ramp)
            bump = np.where(in_detail, _smoothstep(d_detail / ramp), 0.0)
        if shape.border_mm > 0:
            # The edge ridge: full height from the very edge, sloping down on its inner side only.
            # Its outer face is the cutter wall, so on the stamp it is a step open to the side.
            wide = shape.border_mm
            inside, d_edge = _inside_distance(area, xs, ys, res, wide)
            edge = np.where(inside, _smoothstep((wide - d_edge) / ramp), 1.0)  # carried on past the edge
            bump = np.maximum(bump, edge)
        sign = 1.0 if shape.detail_mode == "raised" else -1.0
        height = height + sign * params.relief_mm * bump

    return xs, ys, np.clip(height, POST_GAP_MM, None)


def stamped_tile(shape: Shape, res: float | None = None) -> Tile:
    """The cut-and-stamped cookie as a height map: zero outside it and in its holes."""
    res = float(res or shape.params.resolution_mm)
    xs, ys, heights = stamped_heights(shape, res)
    X, Y = np.meshgrid(xs, ys)
    inside = shapely.contains_xy(shape.outline, X, Y)
    return Tile(np.where(inside, heights, 0.0).astype(np.float32), res)


def stamp_tile(shape: Shape, res: float | None = None) -> Tile:
    """The stamp as printed (back down, pattern up) as a height map, for the website's 3D view.

    Everything about the stamp is a height map except the handle slot underneath.
    """
    params = shape.params
    res = float(res or params.resolution_mm)
    plate = plate_outline(shape)
    xs, ys, cookie = stamped_heights(shape, res, cover=plate)
    X, Y = np.meshgrid(xs, ys)
    face = params.stamp_plate_mm + params.cutter_height_mm - cookie
    heights = np.where(
        shapely.contains_xy(plunger_outline(shape), X, Y),
        face,
        np.where(shapely.contains_xy(plate, X, Y), params.stamp_plate_mm, 0.0),
    )
    return Tile(np.ascontiguousarray(heights[:, ::-1]).astype(np.float32), res)


def stamped_volume_ml(shape: Shape, res: float = 0.2) -> float:
    """How much dough one cut-and-stamped cookie takes. Quick, from the grid alone."""
    return stamped_tile(shape, res).volume_ml


def _field(xs, ys, heights, res: float, simplify_mm: float) -> manifold3d.Manifold:
    return heights_solid(heights, res, None, simplify_mm).translate([float(xs[0]), float(ys[0]), 0.0])


def make_stamped_cookie(shape: Shape, res: float | None = None) -> Product:
    """The cookie the cutter and stamp should produce, for pictures and dough estimates."""
    params = shape.params
    _check(params)
    res = float(res or params.resolution_mm)
    xs, ys, heights = stamped_heights(shape, res)
    solid = _field(xs, ys, heights, res, params.simplify_mm) ^ prism(shape.outline, FAR)
    mesh = to_trimesh(solid)
    return Product(f"stamped-{shape.name}", "stamped", mesh, dough_ml=mesh.volume / 1000.0)


# ---------- the cutter ----------


def cutter_solid(shape: Shape) -> manifold3d.Manifold:
    """The cutter as printed: rim on the bed, sharp edge up."""
    params = shape.params
    _check(params)
    inside = _mirror(footprint(shape))
    tall = params.cutter_height_mm

    def ring(thickness: float, top: float) -> manifold3d.Manifold:
        return prism(inside.buffer(thickness, quad_segs=12).difference(inside), top)

    bevel = min(BEVEL_MM, tall - RIM_THICK_MM)
    parts = [ring(params.cutter_rim_mm, RIM_THICK_MM), ring(params.cutter_wall_mm, tall - bevel)]
    for step in range(1, BEVEL_STEPS + 1):
        t = step / BEVEL_STEPS
        thickness = params.cutter_wall_mm + (params.cutter_edge_mm - params.cutter_wall_mm) * t
        parts.append(ring(thickness, tall - bevel + bevel * t))
    return manifold3d.Manifold.batch_boolean(parts, manifold3d.OpType.Add)


def make_cutter(shape: Shape, res: float | None = None) -> Product:
    return Product(f"cutter-{shape.name}", "cutter", to_trimesh(cutter_solid(shape)))


# ---------- the stamp ----------


def slot_profile(params: MoldParams) -> Polygon:
    """Cross-section of the handle slot: u across it, v up out of the stamp's back.

    The back surface is v = 0. The slot is narrowest there and widens as it
    goes in, so a handle slid in from the side cannot pull straight out.
    """
    narrow = params.slot_width_mm / 2.0
    wide = narrow + params.slot_depth_mm * math.tan(math.radians(SLOT_FLANK_DEG))
    return Polygon([(-narrow, 0.0), (narrow, 0.0), (wide, -params.slot_depth_mm), (-wide, -params.slot_depth_mm)])


def plunger_outline(shape: Shape):
    """The part of the stamp that goes down inside the cutter, seen from above in use."""
    inner = footprint(shape).buffer(-shape.params.stamp_gap_mm, quad_segs=12)
    if inner.is_empty:
        raise MeshError(f"{shape.name}: the cookie is too thin to fit a stamp inside its cutter")
    return inner


def plate_outline(shape: Shape):
    """The stamp's back plate, seen from above in use. It overhangs the cutter's rim."""
    params = shape.params
    half = params.handle_length_mm / 2.0 + 3.0
    side = max(PAD_WIDTH_MM, 2 * slot_profile(params).bounds[2] + 6.0) / 2.0
    boss = box(-half, -side, half, side).buffer(-2.0).buffer(2.0, quad_segs=8)  # room for the handle
    return unary_union([footprint(shape).buffer(params.cutter_rim_mm, quad_segs=12), boss])


def stamp_solid(shape: Shape, res: float | None = None) -> manifold3d.Manifold:
    """The stamp as printed: back plate on the bed, pattern up."""
    params = shape.params
    _check(params)
    res = float(res or params.resolution_mm)
    plate = params.stamp_plate_mm
    xs, ys, cookie = stamped_heights(shape, res)

    # In use the plate's underside sits on the rim, cutter_height above the table,
    # and the face is wherever the cookie's top is. Printed, that is upside down.
    face = plate + params.cutter_height_mm - cookie[:, ::-1]
    plunger = _field(xs, ys, face, res, params.simplify_mm) ^ prism(_mirror(plunger_outline(shape)), FAR)
    body = plunger + prism(_mirror(plate_outline(shape)), plate)

    # The slot: cut into the back, closed at one end so the handle stops in the middle.
    profile = affinity.scale(slot_profile(params), 1.0, -1.0, origin=(0, 0))  # v into the part
    profile = unary_union([profile, box(-params.slot_width_mm / 2.0, -1.0, params.slot_width_mm / 2.0, 0.01)])
    start = -(params.handle_length_mm / 2.0 + params.slot_fit_mm)
    slot = prism(profile, FAR).transform([[0, 0, 1, start], [1, 0, 0, 0], [0, 1, 0, 0]])
    return body - slot


def make_stamp(shape: Shape, res: float | None = None) -> Product:
    return Product(f"stamp-{shape.name}", "stamp", to_trimesh(stamp_solid(shape, res)))


# ---------- the handle ----------


def handle_profile(params: MoldParams) -> Polygon:
    """Side view of the handle: u across it, v up from the stamp's back (v = 0)."""
    fit = params.slot_fit_mm
    narrow = params.slot_width_mm / 2.0
    slot = slot_profile(params)
    wide = slot.bounds[2]
    # The rail is the slot shrunk by the fit on its three inner faces.
    # (Carried a little above the back surface along the same slope, so it joins the foot.)
    neck = narrow - 1.0 * math.tan(math.radians(SLOT_FLANK_DEG))
    rail = Polygon([(-neck, 1.0), (neck, 1.0), (wide, -params.slot_depth_mm), (-wide, -params.slot_depth_mm)])
    rail = rail.buffer(-fit, join_style="mitre").intersection(box(-FAR, -FAR, FAR, 1.0))

    pad = box(-PAD_WIDTH_MM / 2.0, 0.0, PAD_WIDTH_MM / 2.0, PAD_THICK_MM)
    stem = box(-STEM_WIDTH_MM / 2.0, 0.0, STEM_WIDTH_MM / 2.0, GRIP_CENTRE_MM)
    grip = Point(0.0, GRIP_CENTRE_MM).buffer(GRIP_RADIUS_MM, quad_segs=24)
    top = unary_union([pad, stem, grip])
    r = 1.2
    top = top.buffer(r, quad_segs=8).buffer(-2 * r, quad_segs=8).buffer(r, quad_segs=8)  # soften every corner
    top = unary_union([top, box(-PAD_WIDTH_MM / 2.0 + r, 0.0, PAD_WIDTH_MM / 2.0 - r, r)])  # keep the foot flat
    profile = unary_union([top, rail])
    if not isinstance(profile, Polygon):
        raise MeshError("the handle came out in pieces; check the slot settings")
    return profile


def handle_solid(params: MoldParams) -> manifold3d.Manifold:
    """The handle as printed: lying on its side, so there is nothing to support."""
    _check(params)
    return prism(handle_profile(params), params.handle_length_mm)


def make_handle(params: MoldParams) -> Product:
    return Product("handle", "handle", to_trimesh(handle_solid(params)))


# ---------- how they go together ----------

_FLIP = [[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0]]  # turn a printed part over


def in_use(shape: Shape, res: float | None = None, lift: tuple[float, float] = (0.0, 0.0)):
    """The three parts where they sit in use, as ``(cutter, stamp, handle)``.

    ``lift`` raises the stamp, and then the handle above the stamp, for an
    exploded picture.
    """
    params = shape.params
    rim = params.cutter_height_mm
    back = rim + params.stamp_plate_mm  # the stamp's back surface when it is fully down
    cutter = cutter_solid(shape).transform(_FLIP).translate([0, 0, rim])
    stamp = stamp_solid(shape, res).transform(_FLIP).translate([0, 0, back + lift[0]])
    handle = (
        handle_solid(params)
        .transform([[0, 0, 1, -params.handle_length_mm / 2.0], [1, 0, 0, 0], [0, 1, 0, 0]])
        .translate([0, 0, back + lift[0] + lift[1]])
    )
    return cutter, stamp, handle


def make_assembly(shape: Shape, res: float | None = None) -> Product:
    """Cutter, stamp and handle pulled apart above each other. A picture, not a print."""
    parts = [to_trimesh(part) for part in in_use(shape, res, lift=(20.0, 9.0))]
    return Product(f"assembly-{shape.name}", "assembly", trimesh.util.concatenate(parts))
