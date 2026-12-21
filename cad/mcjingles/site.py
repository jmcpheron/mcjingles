"""Build the McJingles website: a folder of plain files for GitHub Pages.

Pages are Markdown files in ``site/content``. Each starts with a small block of
settings between ``+++`` lines (title, summary, and so on), then the text.
The text may use ``{{ root }}`` for links to other pages, so the site works
from any folder (GitHub serves it from ``/mcjingles/``).

Alongside the pages, the build writes each cookie's height map as a small
binary file, which the in-browser 3D viewer turns into the cookie or its mold.
"""

from __future__ import annotations

import dataclasses
import json
import shutil
import tomllib
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import numpy as np

from .config import MoldParams, load_params
from .shapes import Shape, load_all

FRONT_MATTER = "+++"
WEB_RES_MM = 0.2  # grid spacing of the height maps sent to the browser
HEIGHT_UNITS_PER_MM = 1000  # heights are stored as whole thousandths of a millimetre


class SiteError(ValueError):
    """The site cannot be built as written."""


@dataclass
class Page:
    source: Path
    slug: str  # "" for the home page, otherwise the folder name
    meta: dict
    body: str  # Markdown, before templating
    html: str = ""
    headings: list[dict] = field(default_factory=list)

    @property
    def title(self) -> str:
        return str(self.meta.get("title", self.slug or "Home"))

    @property
    def url(self) -> str:
        """Address relative to the site root."""
        return f"{self.slug}/" if self.slug else ""

    @property
    def out_path(self) -> Path:
        return Path(self.slug) / "index.html" if self.slug else Path("index.html")

    @property
    def root(self) -> str:
        """Prefix that leads from this page back to the site root."""
        return "../" if self.slug else "./"


def read_page(path: Path) -> Page:
    text = path.read_text(encoding="utf-8")
    meta: dict = {}
    body = text
    if text.startswith(FRONT_MATTER):
        try:
            _, raw, body = text.split(FRONT_MATTER, 2)
        except ValueError:
            raise SiteError(f"{path.name}: the settings block needs a closing {FRONT_MATTER} line") from None
        try:
            meta = tomllib.loads(raw)
        except tomllib.TOMLDecodeError as exc:
            raise SiteError(f"{path.name}: settings block is not valid TOML ({exc})") from None
    slug = "" if path.stem == "index" else path.stem
    return Page(path, slug, meta, body.lstrip("\n"))


def shape_record(shape: Shape, heights_file: str, tile) -> dict:
    params = shape.params
    return {
        "name": shape.name,
        "title": shape.title or shape.name.title(),
        "category": shape.category,
        "notes": shape.notes,
        "credit": shape.credit,
        "detail": shape.detail_mode if (not shape.drawn.is_empty or shape.border_mm > 0) else "plain",
        "width_mm": round(shape.width, 1),
        "height_mm": round(shape.height, 1),
        "thickness_mm": round(tile.max_height, 1),
        "dough_g": round(tile.volume_ml * params.dough_g_per_ml, 1),
        "depth_mm": params.cookie_mm,  # the flat top; anything above it is pattern
        "base_mm": params.base_mm,
        "margin_mm": params.margin_mm,
        "heights": heights_file,
        "nx": int(tile.height.shape[1]),
        "ny": int(tile.height.shape[0]),
        "res_mm": tile.res,
        "units_per_mm": HEIGHT_UNITS_PER_MM,
        "drawing": f"shapes/{shape.category}/{shape.path.name}",
    }


def write_shape_data(shapes: list[Shape], params: MoldParams, out: Path) -> list[dict]:
    """Write one height-map file per shape plus ``shapes.json``. Returns the records."""
    folder = out / "data" / "heights"
    folder.mkdir(parents=True, exist_ok=True)
    from . import press

    def write(tile, name: str) -> str:
        # Row 0 of a tile is the bottom of the drawing; that is also what the viewer expects.
        packed = np.round(tile.height.astype(np.float64) * HEIGHT_UNITS_PER_MM)
        (folder / name).write_bytes(np.clip(packed, 0, 65535).astype("<u2").tobytes())
        return f"data/heights/{name}"

    records = []
    for shape in shapes:
        tile = press.stamped_tile(shape, WEB_RES_MM)
        record = shape_record(shape, write(tile, f"{shape.name}.u16"), tile)
        stamp = press.stamp_tile(shape, WEB_RES_MM)
        record["stamp"] = {
            "heights": write(stamp, f"{shape.name}-stamp.u16"),
            "nx": int(stamp.height.shape[1]),
            "ny": int(stamp.height.shape[0]),
        }
        records.append(record)
    payload = {
        "params": {k: v for k, v in dataclasses.asdict(params).items()},
        "derived": {"flat_inset_mm": round(params.flat_inset_mm, 3), "wall_slope": round(params.wall_slope, 4)},
        "shapes": records,
    }
    (out / "data" / "shapes.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")
    return records


def _markdown():
    import markdown

    return markdown.Markdown(
        extensions=["tables", "fenced_code", "attr_list", "md_in_html", "footnotes", "toc", "sane_lists", "smarty"],
        extension_configs={"toc": {"permalink": False}, "smarty": {"smart_dashes": False}},
        output_format="html5",
    )


def render_pages(pages: list[Page], env, context: dict) -> None:
    md = _markdown()
    for page in pages:
        text = env.from_string(page.body).render(page=page, root=page.root, **context)
        md.reset()
        page.html = md.convert(text)
        page.headings = [
            {"id": t["id"], "name": t["name"]} for t in getattr(md, "toc_tokens", []) if t.get("level") == 2
        ]


def copy_tree(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".DS_Store"))


def build_downloads(root: Path, out: Path, shapes: list[Shape], params: MoldParams) -> list[dict]:
    """Build the printable files and list them for the downloads table."""
    from . import press
    from .mesh import export

    folder = out / "downloads"
    files = []

    def add(product, title: str, what: str) -> None:
        (path,) = export(product.mesh, folder / product.name, ("3mf",))
        files.append(_download_row(path, out, title, what, *product.size))

    add(press.make_handle(params), "Handle", "One fits every stamp")
    for shape in shapes:
        title = shape.title or shape.name
        add(press.make_cutter(shape), f"{title} cutter", "Cuts the outline")
        add(press.make_stamp(shape), f"{title} stamp", "Presses the pattern")
    return files


def press_records(shapes: list[Shape], params: MoldParams) -> list[dict]:
    """What the cutter-and-stamp set for each shape comes to, for the mold page."""
    from . import press

    return [
        {
            "name": shape.name,
            "title": shape.title or shape.name.title(),
            "dough_g": round(press.stamped_volume_ml(shape) * params.dough_g_per_ml, 1),
            "thickness_mm": shape.params.cookie_mm,
        }
        for shape in shapes
    ]


def _download_row(path: Path, out: Path, title: str, what: str, x: float, y: float, z: float) -> dict:
    return {
        "title": title,
        "what": what,
        "href": path.relative_to(out).as_posix(),
        "file": path.name,
        "size": f"{x:.0f} x {y:.0f} x {z:.1f} mm",
        "megabytes": round(path.stat().st_size / 1e6, 1),
    }


def build_site(root: Path, out: Path, downloads: bool = False, today: date | None = None) -> list[Path]:
    """Build the whole site into ``out`` and return the pages written."""
    from jinja2 import Environment, FileSystemLoader, StrictUndefined

    site_dir = root / "site"
    config_path = site_dir / "site.toml"
    if not config_path.is_file():
        raise SiteError(f"no {config_path.relative_to(root)}; is this the McJingles folder?")
    with open(config_path, "rb") as fh:
        config = tomllib.load(fh)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    params = load_params(root)
    shapes = load_all(root, params)
    records = write_shape_data(shapes, params, out)
    download_files = build_downloads(root, out, shapes, params) if downloads else []

    copy_tree(site_dir / "static", out)
    copy_tree(root / "docs" / "previews", out / "img" / "previews")
    copy_tree(root / "docs" / "renders", out / "img" / "renders")
    (out / ".nojekyll").write_text("", encoding="utf-8")

    pages = sorted((read_page(p) for p in (site_dir / "content").glob("*.md")), key=lambda p: p.slug)
    by_slug = {p.slug: p for p in pages}
    nav = []
    for slug in config.get("nav", []):
        if slug not in by_slug:
            raise SiteError(f'site.toml: nav lists "{slug}" but there is no site/content/{slug or "index"}.md')
        nav.append(by_slug[slug])

    env = Environment(
        loader=FileSystemLoader(site_dir / "templates"),
        autoescape=False,  # pages are our own Markdown and HTML
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    context = {
        "site": config,
        "nav": nav,
        "pages": by_slug,
        "shapes": records,
        "params": params,
        "downloads": download_files,
        "press": press_records(shapes, params),
        "built": (today or date.today()).isoformat(),
    }
    render_pages(pages, env, context)

    written = []
    for page in pages:
        template = env.get_template(str(page.meta.get("template", "page.html")))
        html = template.render(page=page, root=page.root, content=page.html, **context)
        target = out / page.out_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        written.append(target)
    return written


def serve(out: Path, port: int = 8000) -> None:
    """Serve the built site on this computer until interrupted."""
    import functools
    import http.server

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Serving on http://127.0.0.1:{port}/ (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print()
