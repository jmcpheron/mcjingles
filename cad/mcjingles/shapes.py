"""Read a cookie shape from an SVG drawing.

A shape is one SVG file. The drawing shows the cookie face-up, the way it looks
on the plate. Three layers (groups) matter, named by ``id`` or by Inkscape layer
name:

``outline``  everything in it is merged into the cookie's footprint
``hole``     cut out of the footprint (a wreath's middle)
``detail``   surface decoration: filled shapes, or lines with a stroke width

A shape may have a ``.toml`` file beside it with a title, credit and notes, plus
``detail = "engraved"`` to cut the decoration in rather than raise it,
``border_mm`` to add a ridge round the cookie's edge and round any hole, and a
``[mold]`` table overriding any setting from ``mold.toml``.

If the file has no such layers, the largest shape is taken as the outline and
everything else as detail.
"""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union
from svgelements import SVG, Close, Group, Line, Move, Path as SvgPath
from svgelements import Shape as SvgShape

from .config import MoldParams

LAYERS = ("outline", "hole", "detail")
CATEGORIES = ("classic", "family", "whimsical")
INKSCAPE_LABEL = "{http://www.inkscape.org/namespaces/inkscape}label"
CURVE_STEPS_PER_DRAWING = 600  # curve sampling: steps across the drawing's width


class ShapeError(ValueError):
    """The drawing cannot be turned into a cookie."""


@dataclass
class Shape:
    name: str
    category: str
    path: Path
    params: MoldParams
    outline: Polygon  # mm, centred on the origin, y up, cookie face-up
    detail: BaseGeometry  # mm; for the one-piece press mold: kept off the sloped wall, border included
    detail_mode: str = "raised"  # "raised" or "engraved", as seen on the cookie
    title: str = ""
    credit: str = ""
    notes: str = ""
    warnings: list[str] = field(default_factory=list)
    drawn: BaseGeometry = field(default_factory=Polygon)  # mm; the detail as drawn, right to the edge
    border_mm: float = 0.0  # width of the ridge round the edge and round holes; 0 for none

    @property
    def width(self) -> float:
        minx, _, maxx, _ = self.outline.bounds
        return maxx - minx

    @property
    def height(self) -> float:
        _, miny, _, maxy = self.outline.bounds
        return maxy - miny


# --------------------------------------------------------------------------- #
# SVG -> shapely


def _layer_of(node) -> str | None:
    for key in ("id", INKSCAPE_LABEL):
        value = str(node.values.get(key) or "").strip().lower()
        for layer in LAYERS:
            if value == layer or value == layer + "s":
                return layer
    return None


def _collect(node, layer: str | None, found: list[tuple[str | None, SvgShape]]):
    for child in node:
        child_layer = _layer_of(child) or layer
        if isinstance(child, Group):
            _collect(child, child_layer, found)
        elif isinstance(child, SvgShape):
            found.append((child_layer, child))


def _subpath_points(subpath, step: float) -> tuple[list[tuple[float, float]], bool]:
    """Flatten one subpath to points. Returns (points, closed)."""
    points: list[tuple[float, float]] = []
    closed = False
    for seg in subpath:
        if isinstance(seg, Move):
            if seg.end is not None:
                points.append((seg.end.x, seg.end.y))
        elif isinstance(seg, Close):
            closed = True
        elif isinstance(seg, Line):
            points.append((seg.end.x, seg.end.y))
        else:  # Arc, CubicBezier, QuadraticBezier
            n = max(8, math.ceil(seg.length(error=1e-3) / step))
            for t in np.linspace(0.0, 1.0, n + 1)[1:]:
                p = seg.point(float(t))
                points.append((p.x, p.y))
    return points, closed


def _shape_geometry(shape: SvgShape, step: float) -> BaseGeometry | None:
    """One SVG element as a filled region: its fill, or its stroke if unfilled."""
    path = abs(SvgPath(shape))
    filled = shape.fill is not None and shape.fill.value is not None
    stroked = shape.stroke is not None and shape.stroke.value is not None
    if not filled and not stroked:
        return None

    rings: list[list[tuple[float, float]]] = []
    lines: list[tuple[list[tuple[float, float]], bool]] = []
    for subpath in path.as_subpaths():
        points, closed = _subpath_points(SvgPath(subpath), step)
        if len(points) < 2:
            continue
        lines.append((points, closed))
        if len(points) >= 3:
            rings.append(points)

    if filled:
        polys = [shapely.make_valid(Polygon(r)) for r in rings]
        polys = [p for p in polys if not p.is_empty and p.area > 0]
        if not polys:
            return None
        rule = str(shape.values.get("fill-rule") or "nonzero").lower()
        if rule == "evenodd":
            region = polys[0]
            for p in polys[1:]:
                region = region.symmetric_difference(p)
            return region
        # nonzero, approximated: rings wound against the biggest ring are holes
        signed = [(Polygon(r).exterior.is_ccw, p) for r, p in zip(rings, polys)]
        main = max(signed, key=lambda sp: sp[1].area)[0]
        solid = unary_union([p for ccw, p in signed if ccw == main])
        holes = [p for ccw, p in signed if ccw != main]
        return solid.difference(unary_union(holes)) if holes else solid

    width = float(getattr(shape, "implicit_stroke_width", None) or shape.stroke_width or 1.0)
    parts = []
    for points, closed in lines:
        if closed and points[0] != points[-1]:
            points = points + [points[0]]
        parts.append(LineString(points).buffer(width / 2.0, quad_segs=8))
    return unary_union(parts) if parts else None


def _read_layers(path: Path) -> dict[str, list[BaseGeometry]]:
    try:
        svg = SVG.parse(str(path), reify=True)
    except Exception as exc:  # svgelements raises many kinds of error
        raise ShapeError(f"{path.name}: could not read the SVG ({exc})") from exc

    found: list[tuple[str | None, SvgShape]] = []
    _collect(svg, None, found)
    if not found:
        raise ShapeError(f"{path.name}: the drawing has no shapes in it")

    box = svg.bbox()
    span = max(box[2] - box[0], box[3] - box[1]) if box else 100.0
    step = max(span, 1e-6) / CURVE_STEPS_PER_DRAWING

    geoms = [(layer, _shape_geometry(shape, step)) for layer, shape in found]
    geoms = [(layer, g) for layer, g in geoms if g is not None and not g.is_empty]
    if not geoms:
        raise ShapeError(f"{path.name}: nothing in the drawing has a fill or a stroke")

    layers: dict[str, list[BaseGeometry]] = {name: [] for name in LAYERS}
    if any(layer is not None for layer, _ in geoms):
        for layer, geom in geoms:
            if layer is not None:
                layers[layer].append(geom)
        if not layers["outline"]:
            raise ShapeError(
                f'{path.name}: found layers but none called "outline"; '
                "name the layer holding the cookie's footprint outline"
            )
    else:
        # No named layers: biggest shape is the outline, the rest is detail.
        ordered = sorted((g for _, g in geoms), key=lambda g: g.area, reverse=True)
        layers["outline"] = ordered[:1]
        layers["detail"] = ordered[1:]
    return layers


# --------------------------------------------------------------------------- #
# Fitting the drawing to the mold


def _largest(geom: BaseGeometry) -> tuple[Polygon | None, float]:
    """Largest polygon in a geometry, and the area of everything else."""
    polys = [g for g in getattr(geom, "geoms", [geom]) if isinstance(g, Polygon) and not g.is_empty]
    if not polys:
        return None, 0.0
    polys.sort(key=lambda p: p.area, reverse=True)
    return polys[0], sum(p.area for p in polys[1:])


def _round_corners(geom: BaseGeometry, radius: float) -> BaseGeometry:
    if radius <= 0:
        return geom
    closed = geom.buffer(radius, quad_segs=16).buffer(-radius, quad_segs=16)  # inside corners
    return closed.buffer(-radius, quad_segs=16).buffer(radius, quad_segs=16)  # outside corners


def _polygons_only(geom: BaseGeometry) -> BaseGeometry:
    polys = [g for g in getattr(geom, "geoms", [geom]) if isinstance(g, Polygon) and not g.is_empty]
    return MultiPolygon(polys) if polys else Polygon()


def load_shape(svg_path: Path, base: MoldParams, category: str = "") -> Shape:
    svg_path = Path(svg_path)
    name = svg_path.stem
    meta: dict = {}
    meta_path = svg_path.with_suffix(".toml")
    if meta_path.is_file():
        with open(meta_path, "rb") as fh:
            meta = tomllib.load(fh)
    try:
        params = base.with_overrides(meta.get("mold", {}))
    except ValueError as exc:
        raise ShapeError(f"{meta_path.name}: {exc}") from exc
    detail_mode = str(meta.get("detail", "raised")).lower()
    if detail_mode not in ("raised", "engraved"):
        raise ShapeError(f'{meta_path.name}: detail must be "raised" or "engraved"')
    try:
        border = float(meta.get("border_mm", 0.0))
    except (TypeError, ValueError):
        raise ShapeError(f"{meta_path.name}: border_mm must be a number of millimetres") from None
    if border < 0:
        raise ShapeError(f"{meta_path.name}: border_mm cannot be negative")

    layers = _read_layers(svg_path)
    warnings: list[str] = []

    footprint = unary_union(layers["outline"])
    if layers["hole"]:
        footprint = footprint.difference(unary_union(layers["hole"]))
    detail = unary_union(layers["detail"]) if layers["detail"] else Polygon()

    # SVG y runs down the page; flip so the model is the right way up.
    footprint = affinity.scale(footprint, 1, -1, origin=(0, 0))
    detail = affinity.scale(detail, 1, -1, origin=(0, 0))

    def fit(geoms, reference):
        minx, miny, maxx, maxy = reference.bounds
        span = max(maxx - minx, maxy - miny)
        if span <= 0:
            raise ShapeError(f"{svg_path.name}: the outline has no size")
        f = params.size_mm / span
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
        return [
            affinity.scale(affinity.translate(g, -cx, -cy), f, f, origin=(0, 0)) for g in geoms
        ]

    # Scale, round the corners, then rescale: rounding pulls sharp tips in a little.
    footprint, detail = fit([footprint, detail], footprint)
    rounded = _round_corners(footprint, params.corner_round_mm)
    outline, dropped = _largest(rounded)
    if outline is None:
        raise ShapeError(f"{svg_path.name}: the outline is too thin to make a cookie")
    if dropped > 0.01 * outline.area:
        warnings.append(
            f"the outline is in separate pieces; kept the biggest and dropped "
            f"{dropped:.0f} mm² of the rest. Overlap the pieces so they join."
        )
    outline, detail = fit([outline, detail], outline)

    # Parts of the footprint too narrow to reach full depth make fragile cookies.
    inset = params.flat_inset_mm
    floor = outline.buffer(-inset, quad_segs=16)
    reach = floor.buffer(inset, quad_segs=16)
    shallow = outline.difference(reach).area / outline.area
    if floor.is_empty:
        warnings.append(
            f"no part of the cookie is wide enough to reach the full {params.depth_mm:g} mm depth"
        )
    elif shallow > 0.08:
        warnings.append(
            f"{shallow:.0%} of the cookie is narrower than {2 * inset:.1f} mm, so it will be "
            "thin there and may break; fatten those parts or make the cookie bigger"
        )

    # A stamp can press detail right up to the cookie's edge, so keep all that lies on the cookie.
    drawn = Polygon()
    if not detail.is_empty:
        area = detail.area
        drawn = _polygons_only(detail.intersection(outline))
        outside = 1.0 - (drawn.area / area if area else 0.0)
        if outside > 0.02:
            warnings.append(
                f"{outside:.0%} of the detail lies outside the cookie's outline and was trimmed off"
            )

    # In a one-piece mold, detail only makes sense on the flat top, away from the sloped wall.
    allowed = outline.buffer(-(inset + params.detail_margin_mm), quad_segs=16)
    if not detail.is_empty:
        detail = _polygons_only(detail.intersection(allowed))
        if not detail.is_empty:
            half = params.min_feature_mm / 2.0
            sturdy = detail.buffer(-half, quad_segs=8).buffer(half, quad_segs=8)
            thin = detail.difference(sturdy).area / detail.area
            if thin > 0.10:
                warnings.append(
                    f"{thin:.0%} of the detail is thinner than {params.min_feature_mm:g} mm "
                    "and will print and bake faintly; thicken it"
                )

    # An optional ridge that follows the outline. In a one-piece mold it sits just
    # inside the wall; the cutter and stamp put it right at the edge (see press.py).
    if border > 0:
        ring = allowed.difference(allowed.buffer(-border, quad_segs=16))
        if ring.is_empty:
            warnings.append("the cookie is too narrow to carry a border; border_mm was ignored")
        else:
            detail = _polygons_only(unary_union([detail, ring]))

    return Shape(
        name=name,
        category=category,
        path=svg_path,
        params=params,
        outline=outline,
        detail=detail,
        detail_mode=detail_mode,
        title=str(meta.get("title", name.replace("-", " ").title())),
        credit=str(meta.get("credit", "")),
        notes=str(meta.get("notes", "")),
        warnings=warnings,
        drawn=drawn,
        border_mm=border,
    )


def find_shapes(root: Path) -> dict[str, tuple[str, Path]]:
    """All shape drawings in the repo: name -> (category, svg path)."""
    found: dict[str, tuple[str, Path]] = {}
    shapes_dir = root / "shapes"
    for svg_path in sorted(shapes_dir.glob("*/*.svg")):
        category = svg_path.parent.name
        name = svg_path.stem
        if name in found:
            other = found[name][1].relative_to(root)
            raise ShapeError(
                f"two shapes are both called {name!r}: {other} and "
                f"{svg_path.relative_to(root)}. Rename one."
            )
        found[name] = (category, svg_path)
    return found


def load_all(root: Path, base: MoldParams, names: list[str] | None = None) -> list[Shape]:
    index = find_shapes(root)
    if names:
        missing = [n for n in names if n not in index]
        if missing:
            raise ShapeError(
                f"no shape called {', '.join(missing)}. Available: {', '.join(index) or 'none'}"
            )
    else:
        names = list(index)

    def order(name: str):
        category = index[name][0]
        rank = CATEGORIES.index(category) if category in CATEGORIES else len(CATEGORIES)
        return (rank, name)

    return [load_shape(index[n][1], base, index[n][0]) for n in sorted(names, key=order)]
