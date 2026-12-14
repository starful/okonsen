"""SEO and X card regression tests."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from __init__ import app as flask_app  # noqa: E402
from seo import dedupe_longtail, is_thin_body  # noqa: E402


@pytest.fixture()
def client():
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c


def test_onsen_detail_has_social_meta(client):
    r = client.get("/onsen/kusatsu_onsen_ryokan_yoshinoya_en")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "share-bar" in html
    assert "share-btn-x" in html
    assert "/social/kusatsu_onsen_ryokan_yoshinoya.jpg" in html
    assert 'name="twitter:image"' in html
    assert "card/kusatsu_onsen_ryokan_yoshinoya_en" in html


def test_social_image_endpoint(client):
    r = client.get("/social/kusatsu_onsen_ryokan_yoshinoya.jpg")
    assert r.status_code == 200
    assert r.headers.get("Content-Type", "").startswith("image/jpeg")
    assert len(r.get_data()) > 1000


def test_social_card_page(client):
    r = client.get("/card/kusatsu_onsen_ryokan_yoshinoya_en")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert 'property="og:url" content="https://okonsen.net/card/kusatsu_onsen_ryokan_yoshinoya_en"' in html
    assert "/social/kusatsu_onsen_ryokan_yoshinoya.jpg" in html
    assert "View onsen guide" in html


def test_is_thin_body():
    assert is_thin_body(100, "onsen") is True
    assert is_thin_body(5000, "onsen") is False
    assert is_thin_body(3000, "guide") is True
    assert is_thin_body(4500, "guide") is False


def test_dedupe_longtail_drops_thin_and_duplicate_bodies():
    items = [
        {"id": "a", "body_chars": 5000, "body_hash": "h1"},
        {"id": "b", "body_chars": 5000, "body_hash": "h1"},  # duplicate of a
        {"id": "c", "body_chars": 100, "body_hash": "h2"},  # too thin
        {"id": "d", "body_chars": 5000, "body_hash": "h3"},
    ]
    kept = dedupe_longtail(items, kind="onsen")
    assert [i["id"] for i in kept] == ["a", "d"]


def test_removed_pages_return_410(client):
    from seo import CONTENT_GONE_410

    for path in (
        "/guide/guide_expand_008_ko",
        "/guide/onsen_water_types_ko",
        "/onsen/beppu_showaen_ko",
        "/onsen/hakone_gora_kadan_ko",
    ):
        assert path in CONTENT_GONE_410
        assert client.get(path).status_code == 410
        assert client.get(path + "?lang=ko").status_code == 410


def test_removed_pages_have_no_content_file():
    from seo import CONTENT_GONE_410

    for path in CONTENT_GONE_410:
        kind, slug = path.strip("/").split("/", 1)
        folder = ROOT / "app" / "content" / ("guides" if kind == "guide" else "")
        assert not (folder / f"{slug}.md").exists(), path


def test_removed_pages_not_in_sitemaps():
    from seo import CONTENT_GONE_410

    xml = "".join(
        (ROOT / "app" / "static" / name).read_text(encoding="utf-8")
        for name in ("sitemap-core.xml", "sitemap-longtail.xml")
    )
    for path in CONTENT_GONE_410:
        assert f"https://okonsen.net{path}<" not in xml, path


def test_remaining_pages_do_not_link_to_removed_pages():
    from seo import CONTENT_GONE_410

    text = "".join(
        p.read_text(encoding="utf-8") for p in (ROOT / "app" / "content").rglob("*.md")
    )
    for path in CONTENT_GONE_410:
        assert f"]({path})" not in text, path
