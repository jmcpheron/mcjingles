"""Mold parameters and where to find things in the repo."""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, fields, replace
from pathlib import Path


@dataclass(frozen=True)
class MoldParams:
    """Every dimension of the mold. All lengths are millimetres.

    Defaults live in ``mold.toml`` at the repo root; a shape can override any of
    them in the ``[mold]`` table of its own ``.toml`` file.
    """

    # The cookie
    size_mm: float = 42.0  # longest side of the cookie's footprint
    depth_mm: float = 8.0  # cookie thickness = cavity depth
    draft_deg: float = 10.0  # wall slope away from vertical, so dough releases
    floor_fillet_mm: float = 1.0  # rounding where wall meets cavity floor
    corner_round_mm: float = 0.6  # rounding applied to every corner of the outline

    # Surface detail
    relief_mm: float = 1.2  # how far detail stands proud of (or sinks into) the cookie
    relief_ramp_mm: float = 0.6  # width of the sloped edge around each detail
    detail_margin_mm: float = 0.6  # gap kept between detail and the foot of the wall
    min_feature_mm: float = 1.2  # thinner detail than this gets a warning

    # The plastic around it
    base_mm: float = 2.4  # plastic left under the deepest point
    gap_mm: float = 5.0  # wall between neighbouring cavities, at the surface
    margin_mm: float = 6.0  # rim around the outside of a board or coupon
    plate_corner_mm: float = 6.0  # rounded corners of the plate
    master_base_mm: float = 3.0  # plate thickness under a positive master

    # Cutter and stamp
    cookie_mm: float = 6.0  # thickness of a cut-and-stamped cookie
    cutter_height_mm: float = 14.0  # cutting edge to rim
    cutter_wall_mm: float = 1.2  # wall thickness
    cutter_edge_mm: float = 0.45  # wall thickness at the cutting edge
    cutter_rim_mm: float = 4.0  # width of the rim you press on
    stamp_gap_mm: float = 0.35  # play between the stamp and the cutter wall, each side
    stamp_plate_mm: float = 5.0  # thickness of the stamp's back plate
    slot_width_mm: float = 10.0  # handle slot, at the back surface
    slot_depth_mm: float = 3.0  # handle slot, how deep
    slot_fit_mm: float = 0.2  # play between the handle and its slot, each side
    handle_length_mm: float = 30.0  # how long the handle is

    # Meshing and printing
    resolution_mm: float = 0.1  # height-map grid spacing
    simplify_mm: float = 0.005  # mesh simplification tolerance
    bed_mm: float = 256.0  # printer bed, for the fit check
    dough_g_per_ml: float = 1.15  # for the dough estimate

    @property
    def wall_slope(self) -> float:
        """Millimetres the wall drops per millimetre in from the outline."""
        return 1.0 / math.tan(math.radians(self.draft_deg))

    @property
    def fillet_mm(self) -> float:
        return max(0.0, min(self.floor_fillet_mm, self.depth_mm * 0.95))

    @property
    def flat_inset_mm(self) -> float:
        """How far in from the outline the cookie reaches its full thickness."""
        k = self.wall_slope
        return (self.fillet_mm * (math.hypot(1.0, k) - 1.0) + self.depth_mm) / k

    def with_overrides(self, overrides: dict) -> "MoldParams":
        known = {f.name: f.type for f in fields(self)}
        unknown = sorted(set(overrides) - set(known))
        if unknown:
            raise ValueError(
                f"unknown mold setting(s): {', '.join(unknown)}. "
                f"Known settings: {', '.join(sorted(known))}"
            )
        return replace(self, **{k: float(v) for k, v in overrides.items()})


def find_root(start: Path | None = None) -> Path:
    """The repo root: the nearest folder at or above ``start`` holding mold.toml."""
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        if (folder / "mold.toml").is_file():
            return folder
    # Fall back to the checkout this package was installed from.
    packaged = Path(__file__).resolve().parents[2]
    if (packaged / "mold.toml").is_file():
        return packaged
    raise FileNotFoundError(
        "could not find mold.toml; run this from inside the mcjingles repo"
    )


def load_params(root: Path) -> MoldParams:
    with open(root / "mold.toml", "rb") as fh:
        data = tomllib.load(fh)
    return MoldParams().with_overrides(data.get("mold", {}))
