"""Un-tilt the cookies in the Jingles box photo into rough top-down views.

The photo itself is not in this repo (it is somebody else's packaging). To
re-run this, save a copy of the box photo and pass its path:

    uv run --with opencv-python-headless python investigation/untilt.py box.jpg site/static/img/box

The point coordinates below were picked by eye from zoomed, gridded crops of
one particular 1320 x 1081 screenshot, so they only fit that picture.

How each cookie is un-tilted:

* Ornament and wreath: assumed to be true circles. A circle seen at an angle is
  an ellipse, and the ratio of its short side to its long side says how much to
  stretch the picture back.
* Star: assumed to be a regular five-point star. Three visible tips pin down
  the whole transformation; the two visible notches then check it.
* Bell and tree: nothing to pin them down, so they get the same stretch as the
  wreath beside them, which assumes they lie just as flat.
"""

from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

ZOOM = 2.0
DISC = 398.0  # width of the ornament and wreath in photo pixels: the yardstick
PAPER = (238, 247, 251)  # the site's background colour, as blue-green-red
CYAN = (255, 229, 0)

# Outline of the pile of cookies, so nothing else from the box art is kept.
PILE = np.array([
    [135, 862], [148, 792], [212, 742], [262, 728], [330, 722], [334, 668], [336, 640], [352, 615],
    [482, 626], [540, 596], [590, 580], [640, 596], [652, 640], [668, 600], [702, 580], [780, 574],
    [900, 615], [1090, 704], [1102, 760], [1196, 790], [1198, 850], [1142, 912], [1072, 952],
    [1002, 992], [932, 1032], [872, 1016], [802, 1038], [660, 1048], [540, 1032], [440, 1002],
    [300, 988], [200, 932],
], np.float32)  # fmt: skip


def stretch_then_turn(stretch: float, degrees: float) -> np.ndarray:
    """Stretch the photo vertically, then turn it anticlockwise on screen."""
    a = np.deg2rad(degrees)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, s], [-s, c]]) @ np.diag([1.0, stretch])


class View:
    """One cookie's top-down view: a 2 x 2 matrix, a centre, and the warped picture."""

    def __init__(self, photo: np.ndarray, mask: np.ndarray, matrix: np.ndarray, centre, size=(1000, 1000)):
        self.matrix = ZOOM * matrix
        self.shift = np.array(size) / 2 - self.matrix @ np.asarray(centre, float)
        affine = np.hstack([self.matrix, self.shift[:, None]])
        picture = cv2.warpAffine(photo, affine, size, flags=cv2.INTER_LANCZOS4, borderValue=PAPER)
        keep = cv2.warpAffine(mask, affine, size, flags=cv2.INTER_LINEAR)[..., None] / 255.0
        self.image = (picture * keep + np.array(PAPER) * (1 - keep)).astype(np.uint8)

    def place(self, points) -> np.ndarray:
        return (self.matrix @ np.asarray(points, float).T).T + self.shift

    def dashed(self, points: np.ndarray, closed=True, dash=18, thickness=3) -> None:
        pts = np.vstack([points, points[:1]]) if closed else points
        seg = np.hypot(*np.diff(pts, axis=0).T)
        along = np.concatenate([[0], np.cumsum(seg)])
        for start in np.arange(0, along[-1], 2 * dash):
            t = np.linspace(start, min(start + dash, along[-1]), 8)
            xy = np.column_stack([np.interp(t, along, pts[:, 0]), np.interp(t, along, pts[:, 1])])
            cv2.polylines(self.image, [xy.astype(np.int32)], False, CYAN, thickness, cv2.LINE_AA)

    def circle(self, centre, radius: float) -> None:
        t = np.linspace(0, 2 * np.pi, 180, endpoint=False)
        c = self.place([centre])[0]
        self.dashed(np.column_stack([c[0] + radius * np.cos(t), c[1] + radius * np.sin(t)]))

    def save(self, path: Path, pixels=640) -> None:
        small = cv2.resize(self.image, (pixels, pixels), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(path), small, [cv2.IMWRITE_JPEG_QUALITY, 86])


def star_fit():
    """The transformation that carries a regular star onto three tips seen in the photo."""
    top, left, right = np.array([590.0, 588]), np.array([337.0, 670]), np.array([736.0, 750])
    across = (right - left) / (2 * np.sin(np.deg2rad(72)))
    up = (top - (left + right) / 2) / (1 - np.cos(np.deg2rad(72)))
    centre = top - up
    to_photo = np.column_stack([across, up])  # unit star (x right, y up) -> photo pixels
    long_side, short_side = np.linalg.svd(to_photo, compute_uv=False)
    notches = {}
    for name, seen in (("left notch", [486.0, 636]), ("right notch", [645.0, 686])):
        notches[name] = float(np.hypot(*np.linalg.solve(to_photo, np.array(seen) - centre)))
    return to_photo, centre, long_side, short_side, notches


def main(photo_path: str, out_dir: str) -> None:
    photo = cv2.imread(photo_path)
    if photo is None:
        sys.exit(f"could not read {photo_path}")
    if photo.shape[:2] != (1081, 1320):
        sys.exit("this script's picked points only fit the original 1320 x 1081 screenshot")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    mask = np.zeros(photo.shape[:2], np.uint8)
    cv2.fillPoly(mask, [PILE.astype(np.int32)], 255)
    mask = cv2.GaussianBlur(cv2.dilate(mask, np.ones((17, 17), np.uint8)), (0, 0), 4)

    # The pile as photographed, cut out of the box art.
    keep = mask[..., None] / 255.0
    cut = (photo * keep + np.array(PAPER) * (1 - keep)).astype(np.uint8)[556:1062, 116:1216]
    cv2.imwrite(str(out / "pile.jpg"), cut, [cv2.IMWRITE_JPEG_QUALITY, 88])

    to_photo, star_centre, long_side, short_side, notches = star_fit()
    print(f"star: short/long = {short_side / long_side:.2f}, so it is propped up at about "
          f"{np.degrees(np.arcsin(short_side / long_side)):.0f} degrees to the line of sight")  # fmt: skip
    for name, radius in notches.items():
        print(f"  {name} sits at {radius:.2f} of the tip radius")
    star_matrix = np.array([[long_side, 0], [0, -long_side]]) @ np.linalg.inv(to_photo)

    views = {
        "ornament": View(photo, mask, stretch_then_turn(1 / 0.56, -42), (671, 895)),
        "wreath": View(photo, mask, stretch_then_turn(1 / 0.535, 0), (339, 848)),
        "star": View(photo, mask, star_matrix, star_centre + np.linalg.inv(star_matrix) @ np.array([0, -20.0])),
        "bell": View(photo, mask, stretch_then_turn(1 / 0.56, -40), (888, 700)),
        "tree": View(photo, mask, stretch_then_turn(1 / 0.545, 64.5), (1030, 880)),
    }
    disc_px = DISC * ZOOM
    views["ornament"].circle((671, 889), disc_px / 2)
    views["wreath"].circle((339, 842), disc_px / 2)
    views["wreath"].circle((339, 846), 0.08 * disc_px)
    angles = np.deg2rad(90 + 36 * np.arange(10))
    radii = np.where(np.arange(10) % 2 == 0, 1.0, 0.70)
    unit_star = np.column_stack([radii * np.cos(angles), radii * np.sin(angles)])
    views["star"].dashed(views["star"].place((to_photo @ unit_star.T).T + star_centre))
    for name, view in views.items():
        view.save(out / f"untilted-{name}.jpg")
        print(f"wrote {out / f'untilted-{name}.jpg'}")

    wall = 45 / np.cos(np.radians(33)) / DISC
    print(f"thickness: a 45-pixel wall seen from 33 degrees is {wall:.3f} of a disc width")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
