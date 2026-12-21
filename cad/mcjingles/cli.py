"""Command line: ``mcjingles check | build | preview | render | site``."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from . import press
from .config import find_root, load_params
from .mesh import MeshError, export
from .products import (
    Product,
    find_boards,
    load_board,
    make_board,
    make_cookie,
    make_coupon,
    make_master,
)
from .relief import cookie_tile
from .shapes import Shape, ShapeError, find_shapes, load_all

KINDS = ("cutter", "stamp", "stamped", "assembly", "coupon", "master", "cookie")
BLENDER_PATHS = (
    "/Applications/Blender.app/Contents/MacOS/Blender",
    "/usr/bin/blender",
    "/snap/bin/blender",
)


def _rel(path: Path, root: Path) -> str:
    """A path for printing: relative to the repo when it is inside it."""
    try:
        return str(Path(path).resolve().relative_to(root))
    except ValueError:
        return str(path)


def _describe(shape: Shape) -> str:
    tile = cookie_tile(shape, max(shape.params.resolution_mm, 0.2))
    grams = tile.volume_ml * shape.params.dough_g_per_ml
    return (
        f"{shape.name:<12} {shape.category:<10} "
        f"{shape.width:4.1f} x {shape.height:4.1f} mm, "
        f"{tile.max_height:.1f} mm tall, about {grams:.0f} g of dough"
    )


def cmd_check(args, root: Path) -> int:
    params = load_params(root)
    shapes = load_all(root, params, args.shapes or None)
    problems = 0
    for shape in shapes:
        print(_describe(shape))
        for warning in shape.warnings:
            problems += 1
            print(f"    warning: {warning}")
    known = set(find_shapes(root))
    for name, path in find_boards(root).items():
        layout = load_board(path)
        unknown = [n for n in layout.shape_names if n not in known]
        if unknown:
            problems += 1
            print(f"board {name}: unknown shape(s) {', '.join(unknown)}")
    print(f"\n{len(shapes)} shape(s), {problems} warning(s)")
    return 1 if (problems and args.strict) else 0


def _report(product: Product, files: list[Path], root: Path, bed_mm: float, density: float) -> bool:
    x, y, z = product.size
    fits = product.fits_bed(bed_mm)
    plastic_ml = product.mesh.volume / 1000.0
    line = (
        f"{product.name:<20} {x:6.1f} x {y:5.1f} x {z:4.1f} mm  "
        f"{len(product.mesh.faces):>7,} triangles  {plastic_ml:5.1f} mL solid"
    )
    if product.kind in ("coupon", "board"):
        line += f"  holds {product.dough_ml * density:.0f} g dough"
    if product.kind == "stamped":
        line += f"  about {product.dough_ml * density:.0f} g dough"
    if not fits:
        line += f"  DOES NOT FIT a {bed_mm:g} mm bed"
    print(line)
    for f in files:
        print(f"    {_rel(f, root)}")
    return fits


def cmd_build(args, root: Path) -> int:
    params = load_params(root)
    out = (root / args.out).resolve()
    kinds = [k.strip() for k in args.kinds.split(",") if k.strip()]
    bad = [k for k in kinds if k not in KINDS]
    if bad:
        print(f"unknown kind(s): {', '.join(bad)}. Choose from {', '.join(KINDS)}.", file=sys.stderr)
        return 2
    formats = tuple(f.strip() for f in args.formats.split(",") if f.strip())

    all_shapes = {s.name: s for s in load_all(root, params)}
    wanted = args.shapes or list(all_shapes)
    missing = [n for n in wanted if n not in all_shapes]
    if missing:
        raise ShapeError(f"no shape called {', '.join(missing)}. Available: {', '.join(all_shapes)}")

    makers = {
        "cutter": press.make_cutter,
        "stamp": press.make_stamp,
        "stamped": press.make_stamped_cookie,
        "assembly": press.make_assembly,
        "coupon": make_coupon,
        "master": make_master,
        "cookie": make_cookie,
    }
    ok = True
    if "stamp" in kinds:  # one handle fits every stamp
        product = press.make_handle(params)
        files = export(product.mesh, out / "stamp" / product.name, formats)
        ok &= _report(product, files, root, params.bed_mm, params.dough_g_per_ml)
    for name in wanted:
        shape = all_shapes[name]
        for warning in shape.warnings:
            print(f"warning ({name}): {warning}")
        for kind in kinds:
            product = makers[kind](shape, args.res)
            files = export(product.mesh, out / kind / product.name, formats)
            ok &= _report(product, files, root, params.bed_mm, params.dough_g_per_ml)

    boards = find_boards(root)
    board_names = [] if args.boards is None else (args.boards or list(boards))
    for name in board_names:
        if name not in boards:
            print(f"no board called {name!r}. Available: {', '.join(boards)}", file=sys.stderr)
            return 2
        layout = load_board(boards[name])
        product = make_board(layout, all_shapes, params, args.board_res or args.res)
        files = export(product.mesh, out / "board" / product.name, formats)
        ok &= _report(product, files, root, params.bed_mm, params.dough_g_per_ml)
    return 0 if ok else 1


def cmd_preview(args, root: Path) -> int:
    from . import preview

    params = load_params(root)
    shapes = load_all(root, params, args.shapes or None)
    out = (root / args.out).resolve()
    images = []
    for shape in shapes:
        image = preview.shade(cookie_tile(shape, args.res), args.pixels)
        path = preview.save(image, out / f"{shape.name}.png")
        images.append(image)
        print(_rel(path, root))
    if not args.shapes:
        sheet = preview.contact_sheet(images)
        print(_rel(preview.save(sheet, out / "all-shapes.png"), root))
    return 0


def find_blender() -> str | None:
    on_path = shutil.which("blender")
    if on_path:
        return on_path
    return next((p for p in BLENDER_PATHS if Path(p).is_file()), None)


def cmd_render(args, root: Path) -> int:
    blender = args.blender or find_blender()
    if not blender:
        print("Blender not found. Install it, or pass --blender /path/to/blender.", file=sys.stderr)
        return 2
    script = Path(__file__).with_name("blender_render.py")
    out = (root / args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    status = 0
    for model in args.models:
        model = Path(model).resolve()
        if not model.is_file():
            print(f"no such file: {model}. Run `mcjingles build` first.", file=sys.stderr)
            return 2
        target = out / f"{model.stem}.{args.format}"
        cmd = [
            blender, "--background", "--factory-startup", "--python", str(script), "--",
            str(model), str(target), str(args.width), str(args.samples),
        ]  # fmt: skip
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0 or not target.is_file():
            print(f"Blender failed on {model.name}:\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}", file=sys.stderr)
            status = 1
        else:
            print(_rel(target, root))
    return status


def cmd_site(args, root: Path) -> int:
    from . import site

    out = (root / args.out).resolve()
    if out == root or root.is_relative_to(out):
        print(f"refusing to build the site into {out}: it would replace the project", file=sys.stderr)
        return 2
    pages = site.build_site(root, out, downloads=args.downloads)
    print(f"{len(pages)} page(s) written to {_rel(out, root)}/")
    if args.serve:
        site.serve(out, args.port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mcjingles", description="Build cookie press molds from SVG drawings."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("check", help="read every shape and report sizes and warnings")
    p.add_argument("shapes", nargs="*", help="shape names (default: all)")
    p.add_argument("--strict", action="store_true", help="exit with an error if anything warns")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("build", help="write printable STL and 3MF files")
    p.add_argument("shapes", nargs="*", help="shape names (default: all)")
    p.add_argument("--kinds", default="cutter,stamp", help=f"comma list of {', '.join(KINDS)}")
    p.add_argument("--boards", nargs="*", help="also build press boards: name them, or none for all")
    p.add_argument("--formats", default="stl,3mf", help="comma list of mesh formats")
    p.add_argument("--res", type=float, help="grid spacing in mm (default: from mold.toml)")
    p.add_argument("--board-res", type=float, help="grid spacing for boards only")
    p.add_argument("--out", default="out", help="output folder")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("preview", help="write a shaded picture of each cookie")
    p.add_argument("shapes", nargs="*", help="shape names (default: all, plus a contact sheet)")
    p.add_argument("--out", default="docs/previews", help="output folder")
    p.add_argument("--res", type=float, default=0.08, help="grid spacing in mm")
    p.add_argument("--pixels", type=int, default=480, help="picture size")
    p.set_defaults(func=cmd_preview)

    p = sub.add_parser("render", help="render built models with Blender")
    p.add_argument("models", nargs="+", help="STL files to render")
    p.add_argument("--out", default="docs/renders", help="output folder")
    p.add_argument("--width", type=int, default=1400, help="picture width in pixels")
    p.add_argument("--samples", type=int, default=96, help="render quality")
    p.add_argument("--format", choices=("jpg", "png"), default="jpg", help="picture format")
    p.add_argument("--blender", help="path to the Blender program")
    p.set_defaults(func=cmd_render)

    p = sub.add_parser("site", help="build the website into _site/")
    p.add_argument("--out", default="_site", help="output folder (replaced on every build)")
    p.add_argument("--downloads", action="store_true", help="also build the printable 3MF files (slower)")
    p.add_argument("--serve", action="store_true", help="then serve it at http://127.0.0.1:8000/")
    p.add_argument("--port", type=int, default=8000, help="port for --serve")
    p.set_defaults(func=cmd_site)

    args = parser.parse_args(argv)
    try:
        root = find_root()
        return args.func(args, root)
    except (ShapeError, MeshError, ValueError, FileNotFoundError) as exc:  # SiteError is a ValueError
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
