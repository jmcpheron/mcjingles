"""The cutter, stamp and handle must print, fit each other, and face the right way."""

from dataclasses import replace
from pathlib import Path

import pytest
from shapely.geometry import Polygon, box

from mcjingles import press
from mcjingles.config import find_root, load_params
from mcjingles.mesh import MeshError, to_trimesh
from mcjingles.shapes import find_shapes, load_all, load_shape

ROOT = find_root(Path(__file__).parent)
PARAMS = load_params(ROOT)
COARSE = 0.25
NAMES = sorted(find_shapes(ROOT))
SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">{}</svg>'


@pytest.fixture(scope="module")
def shapes():
    return {s.name: s for s in load_all(ROOT, PARAMS)}


@pytest.fixture(scope="module")
def lopsided(tmp_path_factory):
    """A cookie with a lump on its right and a ridge on its right, to catch mirroring."""
    path = tmp_path_factory.mktemp("shape") / "lopsided.svg"
    path.write_text(
        SVG.format(
            '<g id="outline"><circle cx="65" cy="50" r="30"/><rect x="5" y="40" width="60" height="20"/></g>'
            '<g id="detail"><rect x="62" y="30" width="6" height="40"/></g>'
        )
    )
    return load_shape(path, PARAMS)


@pytest.mark.parametrize("name", NAMES)
def test_every_part_is_a_printable_solid(shapes, name):
    shape = shapes[name]
    for product in (press.make_cutter(shape), press.make_stamp(shape, COARSE), press.make_stamped_cookie(shape, COARSE)):
        assert product.mesh.is_watertight, product.name
        assert product.mesh.is_winding_consistent, product.name
        assert product.mesh.volume > 0
        assert product.fits_bed(PARAMS.bed_mm)


@pytest.mark.parametrize("name", NAMES)
def test_parts_fit_together_without_touching(shapes, name):
    cutter, stamp, handle = press.in_use(shapes[name], COARSE)
    assert (cutter ^ stamp).volume() == pytest.approx(0, abs=1e-6)
    assert (stamp ^ handle).volume() == pytest.approx(0, abs=1e-6)
    assert (cutter ^ handle).volume() == pytest.approx(0, abs=1e-6)


def test_cutter_is_the_height_asked_for_and_sharp_on_top(shapes):
    shape = shapes["star"]
    solid = press.cutter_solid(shape)
    assert press.make_cutter(shape).mesh.extents[2] == pytest.approx(PARAMS.cutter_height_mm, abs=1e-6)
    wall = press.footprint(shape).buffer(PARAMS.cutter_wall_mm).area - press.footprint(shape).area
    assert solid.slice(PARAMS.cutter_height_mm - 0.05).area() < 0.5 * wall  # the edge is much thinner than the wall
    assert solid.slice(6.0).area() == pytest.approx(wall, rel=0.01)
    assert solid.slice(1.0).area() > 2 * wall  # and the rim is much wider


def test_cutter_inside_matches_the_cookie(shapes):
    shape = shapes["bell"]
    rings = [Polygon(ring) for ring in press.cutter_solid(shape).slice(6.0).to_polygons()]
    assert len(rings) == 2  # the outside of the wall, and the opening
    opening = min(rings, key=lambda p: p.area)
    assert opening.area == pytest.approx(press.footprint(shape).area, rel=0.002)


def test_stamp_stops_at_the_cookie_thickness(shapes):
    """Back plate on the rim leaves exactly cookie_mm between the stamp's face and the table."""
    shape = shapes["star"]  # plain: no pattern, no hole
    _, stamp, _ = press.in_use(shape, COARSE)
    lowest = stamp.bounding_box()[2]
    assert lowest == pytest.approx(PARAMS.cookie_mm, abs=1e-4)


def test_hole_post_nearly_reaches_the_table(shapes):
    _, stamp, _ = press.in_use(shapes["wreath"], COARSE)
    assert stamp.bounding_box()[2] == pytest.approx(press.POST_GAP_MM, abs=0.05)


def test_stamp_plunger_clears_the_cutter_wall(shapes):
    shape = shapes["reindeer"]
    gap = press.footprint(shape).exterior.distance(press.plunger_outline(shape).exterior)
    assert gap == pytest.approx(PARAMS.stamp_gap_mm, abs=0.02)


def test_stamp_plate_rests_on_the_rim_all_the_way_round(shapes):
    shape = shapes["tree"]
    rim = press.footprint(shape).buffer(PARAMS.cutter_wall_mm)
    assert press.plate_outline(shape).contains(rim)


def test_raised_detail_is_a_groove_in_the_stamp_and_a_ridge_on_the_cookie(shapes):
    shape = shapes["ornament"]
    assert shape.detail_mode == "raised"
    cookie = press.make_stamped_cookie(shape, COARSE).mesh
    assert cookie.extents[2] == pytest.approx(PARAMS.cookie_mm + PARAMS.relief_mm, abs=0.05)
    plain = PARAMS.stamp_plate_mm + PARAMS.cutter_height_mm - PARAMS.cookie_mm
    stamp = press.make_stamp(shape, COARSE).mesh
    assert stamp.extents[2] == pytest.approx(plain, abs=0.01)  # nothing sticks out past the flat face
    solid_plunger = press.plunger_outline(shape).area * (plain - PARAMS.stamp_plate_mm)
    plate = press.plate_outline(shape).area * PARAMS.stamp_plate_mm
    assert stamp.volume < solid_plunger + plate - 5  # the grooves and the slot took plastic away


def test_printed_parts_are_mirrored_so_the_cookie_reads_right(lopsided):
    """The lump is on the cookie's right, so it is on the left of the parts as printed."""

    def lump_side(mesh) -> float:
        """Average x of the points far from the centre line; only the lump reaches there."""
        v = mesh.vertices
        return float(v[abs(v[:, 1]) > 8.0][:, 0].mean())

    assert lump_side(press.make_stamped_cookie(lopsided, COARSE).mesh) > 3
    assert lump_side(press.make_cutter(lopsided).mesh) < -3
    assert lump_side(press.make_stamp(lopsided, COARSE).mesh) < -3
    # And turned over into use, cutter and stamp are back on the cookie's side.
    cutter, stamp, _ = press.in_use(lopsided, COARSE)
    assert lump_side(to_trimesh(cutter)) > 3 and lump_side(to_trimesh(stamp)) > 3


def test_handle_rail_matches_the_slot_with_play_all_round():
    slot = press.slot_profile(PARAMS)
    handle = press.handle_profile(PARAMS)
    rail = handle.intersection(box(-100, -100, 100, -0.01))
    assert slot.contains(rail)
    assert rail.exterior.distance(slot.exterior.intersection(box(-100, -100, 100, -0.01))) == pytest.approx(
        PARAMS.slot_fit_mm, abs=0.01
    )
    # Wider inside than at the mouth: it cannot pull straight out.
    assert rail.bounds[2] - rail.bounds[0] > PARAMS.slot_width_mm
    foot = handle.intersection(box(-100, 0, 100, 0.5))
    assert foot.bounds[2] - foot.bounds[0] > PARAMS.slot_width_mm + 6  # it bears on the stamp's back


def test_handle_prints_lying_down():
    mesh = press.make_handle(PARAMS).mesh
    assert mesh.is_watertight
    assert mesh.extents[2] == pytest.approx(PARAMS.handle_length_mm)


def test_slot_leaves_a_roof_and_stops_in_the_middle(shapes):
    shape = shapes["ornament"]
    stamp = press.stamp_solid(shape, COARSE)
    full = press.plate_outline(shape).area
    # Just above the slot the plate is whole again.
    assert stamp.slice(PARAMS.slot_depth_mm + 0.2).area() == pytest.approx(full, rel=0.002)
    # Half-way up the slot, a strip as long as the handle (and on to the edge) is missing.
    missing = full - stamp.slice(PARAMS.slot_depth_mm / 2).area()
    assert missing > PARAMS.slot_width_mm * PARAMS.handle_length_mm
    # It is closed at one end: the plate reaches further on one side of the slot line than the other.
    strip = [Polygon(r) for r in stamp.slice(PARAMS.slot_depth_mm / 2).to_polygons()]
    assert len(strip) == 1  # still one piece, so the slot does not cut the plate in two


def test_settings_that_cannot_work_are_refused(shapes):
    shape = shapes["star"]
    short = replace(shape, params=replace(PARAMS, cutter_height_mm=8.0))
    with pytest.raises(MeshError, match="taller"):
        press.make_cutter(short)
    thin = replace(shape, params=replace(PARAMS, stamp_plate_mm=3.0))
    with pytest.raises(MeshError, match="slot"):
        press.make_stamp(thin, COARSE)


def test_dough_estimate_matches_the_model(shapes):
    shape = shapes["wreath"]
    quick = press.stamped_volume_ml(shape, 0.2)
    exact = press.make_stamped_cookie(shape, 0.1).dough_ml
    assert quick == pytest.approx(exact, rel=0.03)
