"""Every link, picture and script on the site's pages has to lead somewhere.

    uv run --python 3.12 --with pytest python -m pytest tests/test_pages.py
"""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import pages  # noqa: E402

SITE, PAGES = ROOT / "site", sorted((ROOT / "pages").glob("*.html"))
MADE = re.compile(r"(task|plate|insert|object|tool|card)-|(plates|inserts|objects|tools)$")        # the scripts make these


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.stem)
def test_links_lead_somewhere(page):
    text = pages.render(page)
    for link in re.findall(r'(?:href|src|poster|data-src)="([^"]+)"', text):
        if link.startswith("http"):
            continue
        name, _, anchor = link.partition("#")
        name = name.partition("?")[0]
        target = SITE / (name or f"{page.stem}.html")
        assert target.exists() or name.startswith("files/"), link
        assert not anchor or MADE.match(anchor) or f'id="{anchor}"' in target.read_text(), link


def test_a_changed_file_gets_a_new_address():
    assert pages.address("catalog.js", "a") != pages.address("catalog.js", "b")
    for p in PAGES:
        text = pages.render(p)
        assert not re.findall(r'(?:src|href)="[^"?]+\.(?:js|css)"', text), p.name


def test_every_page_has_one_heading_and_a_way_in():
    everything = "".join(pages.render(p) for p in PAGES)
    for p in PAGES:
        assert pages.render(p).count("<h1") == 1, p.name
        assert f'href="{p.name}"' in everything, f"nothing links to {p.name}"
