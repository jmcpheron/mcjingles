"""Height map -> watertight, printable mesh."""

from __future__ import annotations

from pathlib import Path

import manifold3d
import numpy as np
import trimesh


class MeshError(RuntimeError):
    pass


def rounded_rect_cells(nx: int, ny: int, res: float, radius: float) -> np.ndarray:
    """Which grid cells of an nx-by-ny point grid fall inside a rounded rectangle."""
    width, height = (nx - 1) * res, (ny - 1) * res
    radius = max(0.0, min(radius, width / 2, height / 2))
    cx = (np.arange(nx - 1) + 0.5) * res
    cy = (np.arange(ny - 1) + 0.5) * res
    # Distance past the inner rectangle whose corners are the arc centres.
    dx = np.clip(np.maximum(radius - cx, cx - (width - radius)), 0.0, None)
    dy = np.clip(np.maximum(radius - cy, cy - (height - radius)), 0.0, None)
    return (dx[None, :] ** 2 + dy[:, None] ** 2) <= radius**2


def to_trimesh(solid: manifold3d.Manifold) -> trimesh.Trimesh:
    """A checked, printable mesh from a solid."""
    if solid.status() != manifold3d.Error.NoError:
        raise MeshError(f"mesh is not a valid solid: {solid.status()}")
    out = solid.to_mesh()
    mesh = trimesh.Trimesh(
        vertices=np.asarray(out.vert_properties[:, :3], dtype=np.float64),
        faces=np.asarray(out.tri_verts, dtype=np.int64),
        process=False,
    )
    if not mesh.is_watertight or mesh.volume <= 0:
        raise MeshError("mesh came out with holes in it")
    return mesh


def solid_from_heights(
    top: np.ndarray,
    res: float,
    cells: np.ndarray | None = None,
    simplify_mm: float = 0.005,
) -> trimesh.Trimesh:
    """Build the solid lying between z = 0 and the surface ``top``, as a mesh."""
    return to_trimesh(heights_solid(top, res, cells, simplify_mm))


def heights_solid(
    top: np.ndarray,
    res: float,
    cells: np.ndarray | None = None,
    simplify_mm: float = 0.005,
) -> manifold3d.Manifold:
    """Build the solid lying between z = 0 and the surface ``top``.

    ``top`` holds one height per grid point. ``cells`` says which grid squares
    are part of the solid (default: all of them); its edge becomes a vertical
    wall. The result sits with its corner at the origin.
    """
    top = np.asarray(top, dtype=np.float64)
    ny, nx = top.shape
    if cells is None:
        cells = np.ones((ny - 1, nx - 1), dtype=bool)
    if cells.shape != (ny - 1, nx - 1):
        raise MeshError("cells must have one entry per grid square")
    if not cells.any():
        raise MeshError("nothing to build: the solid is empty")
    if (top[:-1, :-1][cells] <= 0).any():
        raise MeshError("the solid has zero thickness somewhere")

    n = nx * ny
    index = np.arange(n).reshape(ny, nx)
    a = index[:-1, :-1][cells]
    b = index[:-1, 1:][cells]
    c = index[1:, 1:][cells]
    d = index[1:, :-1][cells]

    faces = [
        np.column_stack([a, b, c]),  # top, facing up
        np.column_stack([a, c, d]),
        np.column_stack([c, b, a]) + n,  # bottom, facing down
        np.column_stack([d, c, a]) + n,
    ]

    # A wall wherever a cell in the solid borders a cell that is not.
    padded = np.pad(cells, 1, constant_values=False)
    for (p, q), (dr, dc) in (
        ((a, b), (-1, 0)),
        ((b, c), (0, 1)),
        ((c, d), (1, 0)),
        ((d, a), (0, -1)),
    ):
        neighbour = padded[1 + dr : 1 + dr + ny - 1, 1 + dc : 1 + dc + nx - 1][cells]
        open_edge = ~neighbour
        p, q = p[open_edge], q[open_edge]
        faces.append(np.column_stack([p + n, q + n, q]))
        faces.append(np.column_stack([p + n, q, p]))

    xs = np.arange(nx) * res
    ys = np.arange(ny) * res
    X, Y = np.meshgrid(xs, ys)
    upper = np.column_stack([X.ravel(), Y.ravel(), top.ravel()])
    lower = upper.copy()
    lower[:, 2] = 0.0
    vertices = np.vstack([upper, lower])
    triangles = np.vstack(faces)

    # Drop grid points no triangle uses.
    used = np.zeros(len(vertices), dtype=bool)
    used[triangles.ravel()] = True
    remap = np.cumsum(used) - 1
    vertices = vertices[used]
    triangles = remap[triangles]

    solid = manifold3d.Manifold(
        manifold3d.Mesh(
            vert_properties=np.ascontiguousarray(vertices, dtype=np.float32),
            tri_verts=np.ascontiguousarray(triangles, dtype=np.uint32),
        )
    )
    if solid.status() != manifold3d.Error.NoError:
        raise MeshError(f"mesh is not a valid solid: {solid.status()}")
    if simplify_mm > 0:
        solid = solid.simplify(simplify_mm)
    return solid


def prism(shape, height: float) -> manifold3d.Manifold:
    """A flat drawing (shapely polygon or polygons) stood up ``height`` mm from z = 0."""
    from shapely.geometry.polygon import orient

    contours = []
    for poly in getattr(shape, "geoms", [shape]):
        if poly.is_empty:
            continue
        poly = orient(poly, 1.0)  # outside anticlockwise, holes clockwise
        for ring in (poly.exterior, *poly.interiors):
            contours.append(np.asarray(ring.coords[:-1], dtype=np.float64))
    if not contours:
        raise MeshError("nothing to build: the drawing is empty")
    solid = manifold3d.Manifold.extrude(manifold3d.CrossSection(contours), float(height))
    if solid.is_empty():
        raise MeshError("nothing to build: the drawing has no area")
    return solid


def export(mesh: trimesh.Trimesh, stem: Path, formats: tuple[str, ...] = ("stl", "3mf")) -> list[Path]:
    """Write the mesh as ``stem.stl``, ``stem.3mf``; returns the files written."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    written = []
    for fmt in formats:
        target = stem.parent / f"{stem.name}.{fmt}"
        mesh.export(target, file_type=fmt)
        written.append(target)
    return written
