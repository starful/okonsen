"""Rakuten Travel affiliate slug → region mapping."""

import importlib.util
import sys
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

APP = Path(__file__).resolve().parents[1] / "app"
spec = importlib.util.spec_from_file_location("rakuten_affiliate", APP / "rakuten_affiliate.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["rakuten_affiliate"] = mod
spec.loader.exec_module(mod)
rakuten_context = mod.rakuten_context
rakuten_url_for = mod.rakuten_url_for
resolve_region_from_slug = mod.resolve_region_from_slug
resolve_travel_intent = mod.resolve_travel_intent


def _search_keyword(url: str) -> str:
    dest = unquote(parse_qs(urlparse(url).query)["pc"][0])
    return unquote(parse_qs(urlparse(dest).query).get("f_key", [""])[0])


def test_resolve_region_kurokawa():
    assert resolve_region_from_slug("kurokawa_onsen_nanjoen_en") == "kurokawa"


def test_resolve_region_matsuzakaya_alias():
    assert resolve_region_from_slug("matsuzakaya_honten_ko") == "kinosaki"


def test_day_trip_intent():
    assert resolve_travel_intent("hakone_day_trip_guide_en") == "daybath"


def test_rakuten_context_has_travel_hgc():
    ctx = rakuten_context("kurokawa_onsen_nanjoen_en", lang="en")
    assert "hb.afl.rakuten.co.jp/hgc/" in ctx["rakuten_search_url"]
    assert "kw.travel.rakuten.co.jp" in ctx["rakuten_search_url"]
    assert ctx["rakuten_region"] == "kurokawa"
    assert "Kurokawa" in ctx["rakuten_button_label"]


def test_rakuten_context_korean_labels():
    ctx = rakuten_context("hakone_pax_yoshino_ko", lang="ko")
    assert ctx["region_label"]
    assert "하코네" in ctx["rakuten_button_label"]


def test_unmapped_famous_onsens_do_not_fall_back_to_kusatsu():
    cases = {
        "nyuto_onsen_kuroyu_en": ("nyuto", "乳頭"),
        "nyuto_onsen_seclusion_en": ("nyuto", "乳頭"),
        "ginzan_onsen_showakan_ko": ("ginzan", "銀山"),
        "jozankei_onsen_hatago_sakura_ko": ("jozankei", "定山渓"),
        "jozankei_sapporo_access_en": ("jozankei", "定山渓"),
        "takaragawa_onsen_ousenkaku_en": ("takaragawa", "宝川"),
        "amane_resort_seikai_en": ("beppu", "別府"),
    }
    for slug, (region, token) in cases.items():
        assert resolve_region_from_slug(slug) == region, slug
        keyword = _search_keyword(rakuten_url_for(slug))
        assert token in keyword, (slug, keyword)
        assert "草津" not in keyword, (slug, keyword)


def test_guides_without_a_region_search_all_of_japan():
    cases = {
        "onsen_etiquette_guide_en": "温泉旅館",
        "kashikiri-buro_ko": "貸切風呂 温泉旅館",
        "day-trip-family-onsen-reservations_en": "日帰り温泉",
    }
    for slug, keyword in cases.items():
        assert resolve_region_from_slug(slug) == "japan", slug
        assert _search_keyword(rakuten_url_for(slug)) == keyword, slug
    for lang, label in (("en", "Japan"), ("ko", "일본")):
        ctx = rakuten_context(f"kashikiri-buro_{lang}", lang=lang)
        assert label in ctx["rakuten_button_label"]
        assert "Kusatsu" not in str(ctx) and "쿠사츠" not in str(ctx)


def test_region_names_are_found_in_hyphenated_and_new_names():
    cases = {
        "the-prince-hakone-lake-ashinoko_en": "hakone",
        "tsurunoyu-nyuto-comparison_ko": "nyuto",
        "noboribetsu_hell_valley_en": "noboribetsu",
        "dogo_onsen_studio_ghibli_ko": "dogo",
        "gero_onsen_beauty_water_en": "gero",
    }
    for slug, region in cases.items():
        assert resolve_region_from_slug(slug) == region, slug


def test_measurement_id_per_page():
    cases = {
        "private_bath_kashikiri_en": "170760",
        "yufuin_onsen_yufuin-so_ko": "170761",
        "kashikiri-buro_en": "170762",
        "tattoo_friendly_onsen_list_en": "170763",
        "hakone_day_trip_guide_ko": "170764",
        "kurokawa_onsen_nanjoen_en": "170765",
    }
    for slug, mid in cases.items():
        url = rakuten_url_for(slug)
        assert urlparse(url).path.endswith(f"/_RTLink{mid}"), (slug, url)
        assert "kw.travel.rakuten.co.jp" in unquote(url)
