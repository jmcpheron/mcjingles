"""The website builds, and every link inside it leads somewhere."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from mcjingles.config import find_root
from mcjingles.site import SiteError, build_site, read_page

ROOT = find_root(Path(__file__).parent)
LINK = re.compile(r'(?:href|src)="([^"#?]+)[^"]*"')


@pytest.fixture(scope="module")
def site(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("site")
    build_site(ROOT, out)
    return out


def test_every_menu_page_is_built(site):
    assert (site / "index.html").is_file()
    for slug in ("cookies", "mold", "recipe", "shapes", "lab", "ai"):
        assert (site / slug / "index.html").is_file(), slug


def test_no_template_code_leaks_into_pages(site):
    for page in site.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        assert "{{" not in text and "{%" not in text, page


def test_local_links_and_pictures_exist(site):
    missing = []
    for page in site.rglob("*.html"):
        for target in LINK.findall(page.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:", target) or target.startswith("//"):
                continue  # another website
            path = (page.parent / target).resolve()
            if path.is_dir():
                path = path / "index.html"
            if not path.is_file():
                missing.append(f"{page.relative_to(site)} -> {target}")
    assert not missing, missing


def test_links_are_relative_so_the_site_works_in_a_subfolder(site):
    for page in site.rglob("*.html"):
        for target in LINK.findall(page.read_text(encoding="utf-8")):
            assert not target.startswith("/") or target.startswith("//"), f"{page.name}: {target}"


def test_height_maps_match_their_listing(site):
    data = json.loads((site / "data" / "shapes.json").read_text(encoding="utf-8"))
    names = {s["name"] for s in data["shapes"]}
    assert {"ornament", "wreath", "bell", "tree", "star"} <= names
    for shape in data["shapes"]:
        raw = (site / shape["heights"]).read_bytes()
        assert len(raw) == shape["nx"] * shape["ny"] * 2, shape["name"]
        tallest = max(int.from_bytes(raw[i : i + 2], "little") for i in range(0, len(raw), 2))
        assert tallest / shape["units_per_mm"] == pytest.approx(shape["thickness_mm"], abs=0.06)


def test_a_page_with_a_broken_settings_block_is_reported(tmp_path):
    bad = tmp_path / "oops.md"
    bad.write_text("+++\ntitle = \n+++\nHello\n", encoding="utf-8")
    with pytest.raises(SiteError, match="oops.md"):
        read_page(bad)


def test_a_page_without_settings_is_fine(tmp_path):
    plain = tmp_path / "plain.md"
    plain.write_text("# Hello\n", encoding="utf-8")
    page = read_page(plain)
    assert page.slug == "plain" and page.meta == {} and page.body.startswith("# Hello")
