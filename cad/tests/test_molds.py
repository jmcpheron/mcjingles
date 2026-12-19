"""The molds must be printable, the right size, and mirrored the right way."""

from pathlib import Path

import numpy as np
import pytest
import trimesh

from mcjingles.config import MoldParams, find_root, load_params
from mcjingles.mesh import export
from mcjingles.products import (
    find_boards,
    load_board,
    make_board,
    make_cookie,
    make_coupon,
    make_master,
)
from mcjingles.relief import cookie_tile, wall_profile
from mcjingles.shapes import ShapeError, find_shapes, load_all, load_shape

ROOT = find_root(Path(__file__).parent)
PARAMS = load_params(ROOT)
COARSE = 0.25  # mm; keeps the tests quick
NAMES = sorted(find_shapes(ROOT))

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">{}</svg>'


def write_shape(tmp_path, body, name="test", toml=None):
    path = tmp_path / f"{name}.svg"
    path.write_text(SVG.format(body))
    if toml:
        path.with_suffix(".toml").write_text(toml)
    return path


@pytest.fixture(scope="module")
def shapes():
    return {s.name: s for s in load_all(ROOT, PARAMS)}


def test_repo_has_the_classic_shapes():
    assert {"ornament", "wreath", "bell", "tree", "star"} <= set(NAMES)


@pytest.mark.parametrize("name", NAMES)
def test_shape_is_clean_and_sized(shapes, name):
    shape = shapes[name]
    assert shape.warnings == []
    assert max(shape.width, shape.height) == pytest.approx(shape.params.size_mm, abs=0.05)


@pytest.mark.parametrize("name", NAMES)
def test_coupon_is_a_printable_solid(shapes, name):
    shape = shapes[name]
    coupon = make_coupon(shape, COARSE)
    assert coupon.mesh.is_watertight
    assert coupon.mesh.is_winding_consistent
    assert coupon.fits_bed(shape.params.bed_mm)
    x, y, z = coupon.size
    # Thickness: cavity + room for raised detail (if the shape has any) + base.
    relief = 0.0 if shape.detail.is_empty else shape.params.relief_mm
    assert z == pytest.approx(shape.params.depth_mm + relief + shape.params.base_mm, abs=0.01)
    # The cavity removes exactly one cookie's worth of plastic from the plate.
    tile = cookie_tile(shape, COARSE)
    removed = x * y * z / 1000 - coupon.mesh.volume / 1000
    assert removed == pytest.approx(tile.volume_ml, rel=0.08)


@pytest.mark.parametrize("name", NAMES)
def test_master_and_cookie_are_solids(shapes, name):
    for product in (make_master(shapes[name], COARSE), make_cookie(shapes[name], COARSE)):
        assert product.mesh.is_watertight
        assert product.mesh.volume > 0


def test_cavity_is_as_deep_as_the_settings_say(shapes):
    p = PARAMS
    plain = cookie_tile(shapes["star"], COARSE)
    assert shapes["star"].detail.is_empty
    assert plain.max_height == pytest.approx(p.depth_mm, abs=0.01)
    banded = cookie_tile(shapes["ornament"], COARSE)
    assert banded.max_height == pytest.approx(p.depth_mm + p.relief_mm, abs=0.02)
    # The ornament's wide strip crosses the centre of the bauble (just below tile centre).
    ny, nx = banded.height.shape
    assert banded.height[ny // 2 - int(1.5 / COARSE), nx // 2] == pytest.approx(p.depth_mm + p.relief_mm, abs=0.02)


def test_wall_profile_has_draft_then_fillet_then_flat():
    p = MoldParams()
    d = np.linspace(0, 5, 2001)
    h = wall_profile(d, p)
    assert h[0] == 0 and h[-1] == p.depth_mm
    assert np.all(np.diff(h) >= -1e-9)  # never an overhang
    slope = np.diff(h) / np.diff(d)
    assert slope[0] == pytest.approx(p.wall_slope, rel=1e-6)
    assert slope.max() <= p.wall_slope * (1 + 1e-6)  # nowhere steeper than the draft
    assert h[d >= p.flat_inset_mm].min() == pytest.approx(p.depth_mm)


@pytest.mark.parametrize("board_name", sorted(find_boards(ROOT)))
def test_boards_build_and_fit_the_bed(shapes, board_name):
    layout = load_board(find_boards(ROOT)[board_name])
    board = make_board(layout, shapes, PARAMS, 0.4)
    assert board.mesh.is_watertight
    assert board.fits_bed(PARAMS.bed_mm)
    assert board.cookies == sum(1 for row in layout.rows for cell in row if cell)


def test_mold_is_a_mirror_image_and_master_is_not(tmp_path):
    # A cookie with all its weight on the right-hand side of the drawing.
    path = write_shape(
        tmp_path,
        '<g id="outline"><rect x="10" y="30" width="80" height="40"/>'
        '<rect x="60" y="10" width="30" height="80"/></g>',
    )
    shape = load_shape(path, PARAMS)

    def heavy_side(mesh, cavity):
        # Sample the top surface left and right of centre.
        x_mid = mesh.bounds[:, 0].mean()
        top = mesh.bounds[1, 2]
        v = mesh.vertices
        if cavity:
            deep = v[v[:, 2] < top - 4]  # points down inside the cavity
        else:
            deep = v[v[:, 2] > mesh.bounds[0, 2] + 6]  # points up on the cookie
        assert len(deep) > 10
        return "right" if (deep[:, 0] > x_mid).mean() > 0.5 else "left"

    assert heavy_side(make_master(shape, COARSE).mesh, cavity=False) == "right"
    assert heavy_side(make_cookie(shape, COARSE).mesh, cavity=False) == "right"
    assert heavy_side(make_coupon(shape, COARSE).mesh, cavity=True) == "left"


def test_unlayered_drawing_uses_biggest_shape_as_outline(tmp_path):
    path = write_shape(tmp_path, '<circle cx="50" cy="50" r="45"/><circle cx="50" cy="50" r="8"/>')
    shape = load_shape(path, PARAMS)
    assert shape.outline.area == pytest.approx(np.pi * 21**2, rel=0.02)
    assert shape.detail.area == pytest.approx(np.pi * (8 * 42 / 90) ** 2, rel=0.05)


def test_stroked_lines_become_detail_and_engraving_cuts_in(tmp_path):
    body = (
        '<g id="outline"><circle cx="50" cy="50" r="45"/></g>'
        '<g id="detail" fill="none" stroke="black" stroke-width="6"><path d="M 30 50 L 70 50"/></g>'
    )
    raised = load_shape(write_shape(tmp_path, body, "raised"), PARAMS)
    engraved = load_shape(write_shape(tmp_path, body, "engraved", 'detail = "engraved"\n'), PARAMS)
    assert raised.detail.area > 0
    p = PARAMS
    assert cookie_tile(raised, COARSE).max_height == pytest.approx(p.depth_mm + p.relief_mm, abs=0.05)
    cut = cookie_tile(engraved, COARSE)
    assert cut.max_height == pytest.approx(p.depth_mm, abs=0.01)
    middle = cut.height[cut.height.shape[0] // 2, cut.height.shape[1] // 2]
    assert middle == pytest.approx(p.depth_mm - p.relief_mm, abs=0.05)


def test_border_setting_adds_a_ridge_inside_the_wall(tmp_path):
    body = '<g id="outline"><circle cx="50" cy="50" r="45"/></g>'
    plain = load_shape(write_shape(tmp_path, body, "plain"), PARAMS)
    edged = load_shape(write_shape(tmp_path, body, "edged", "border_mm = 1.6\n"), PARAMS)
    assert plain.detail.is_empty and edged.warnings == []
    inner_radius = 21 - PARAMS.flat_inset_mm - PARAMS.detail_margin_mm
    ring_area = np.pi * (inner_radius**2 - (inner_radius - 1.6) ** 2)
    assert edged.detail.area == pytest.approx(ring_area, rel=0.03)
    tile = cookie_tile(edged, COARSE)
    assert tile.max_height == pytest.approx(PARAMS.depth_mm + PARAMS.relief_mm, abs=0.05)
    assert tile.height[tile.height.shape[0] // 2, tile.height.shape[1] // 2] == pytest.approx(PARAMS.depth_mm)


def test_hole_layer_cuts_through(tmp_path):
    body = '<g id="outline"><circle cx="50" cy="50" r="45"/></g><g id="hole"><circle cx="50" cy="50" r="15"/></g>'
    shape = load_shape(write_shape(tmp_path, body), PARAMS)
    assert len(shape.outline.interiors) == 1
    tile = cookie_tile(shape, COARSE)
    assert tile.height[tile.height.shape[0] // 2, tile.height.shape[1] // 2] == 0


def test_helpful_errors_and_warnings(tmp_path):
    with pytest.raises(ShapeError, match="outline"):
        load_shape(write_shape(tmp_path, '<g id="detail"><circle cx="5" cy="5" r="2"/></g>', "a"), PARAMS)
    with pytest.raises(ShapeError, match="unknown mold setting"):
        load_shape(
            write_shape(tmp_path, '<circle cx="50" cy="50" r="45"/>', "b", "[mold]\ndepht_mm = 9\n"), PARAMS
        )
    # Detail hanging over the edge is trimmed, with a warning that says so.
    hanging = '<g id="outline"><circle cx="50" cy="50" r="45"/></g><g id="detail"><circle cx="90" cy="50" r="8"/></g>'
    shape = load_shape(write_shape(tmp_path, hanging, "c"), PARAMS)
    assert any("trimmed" in w for w in shape.warnings)
    # A skinny cookie is flagged as fragile.
    skinny = '<g id="outline"><rect x="0" y="45" width="100" height="10"/></g>'
    shape = load_shape(write_shape(tmp_path, skinny, "d"), PARAMS)
    assert any("depth" in w or "narrower" in w for w in shape.warnings)


def test_exported_files_load_back(tmp_path, shapes):
    coupon = make_coupon(shapes["star"], COARSE)
    files = export(coupon.mesh, tmp_path / "coupon-star")
    assert [f.suffix for f in files] == [".stl", ".3mf"]
    for f in files:
        again = trimesh.load(f, force="mesh")
        assert again.is_watertight
        assert again.volume == pytest.approx(coupon.mesh.volume, rel=1e-4)


def test_inkscape_layers_and_transforms_are_understood(tmp_path):
    path = tmp_path / "inky.svg"
    path.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" viewBox="0 0 200 200">'
        '<g inkscape:groupmode="layer" inkscape:label="Outline" id="layer1" transform="scale(2)">'
        '<rect x="10" y="20" width="80" height="40"/></g>'
        '<g inkscape:groupmode="layer" inkscape:label="Detail" id="layer2">'
        '<circle cx="100" cy="80" r="12"/></g></svg>'
    )
    shape = load_shape(path, PARAMS)
    assert shape.warnings == []
    # An 80 x 40 rectangle, twice as wide as tall, scaled to 42 mm.
    assert shape.width == pytest.approx(42.0, abs=0.05)
    assert shape.height == pytest.approx(21.0, abs=0.1)
    # The dot sits at the rectangle's centre and scales with it (160 units -> 42 mm).
    assert shape.detail.centroid.x == pytest.approx(0.0, abs=0.05)
    assert shape.detail.centroid.y == pytest.approx(0.0, abs=0.05)
    assert shape.detail.area == pytest.approx(np.pi * (12 * 42 / 160) ** 2, rel=0.03)
