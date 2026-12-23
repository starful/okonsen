# OK Onsen

Map of onsen and ryokan in Japan, with guides. English and Korean. Live at [okonsen.net](https://okonsen.net).

This README is the only development document for the site.

## Stack

Python 3.13 (package versions are pinned in `requirements.txt`; the list of packages is `requirements.in`), Flask, Jinja, vanilla JavaScript, Google Maps. No database for content: Markdown is compiled to JSON. Runs on Cloud Run.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python script/build_data.py
flask --app app run --port 8080
```

Open http://localhost:8080. The map needs `GOOGLE_MAPS_API_KEY`; other pages work without it.

## Test

```bash
python script/build_data.py && pytest -q
```

## Layout

```text
app/
  __init__.py            app factory
  config.py              constants, core pages, categories
  routes/                pages, onsen, guides, static files
  content/               <id>_en.md, <id>_ko.md
  content/guides/        guide articles
  data_cache.py          loads the built JSON
  content_loader.py      reads Markdown
  seo.py                 canonical, redirects, 410 list
  rakuten_affiliate.py   Rakuten Travel links with measurement IDs
  agoda_partners.py  agoda_cta.py  amazon_affiliate.py
  reactions.py           like button
  family_sites.py        links between the OK sites
  static/  templates/
script/                  build, writing, images, index checks
visitkit/                anonymous visit log
tests/
```

## Pages

| Path | Content |
|---|---|
| `/` | Map, filters, list |
| `/onsen/<id>` | Onsen page. The id ends in `_en` or `_ko` |
| `/guides`, `/guide/<id>` | Guides |
| `/compare` | Compare saved places |
| `/api/onsens` | Map data |
| `/api/reactions/<slug>` | Like counts |
| `/social/<slug>.jpg`, `/card/<id>` | Share images and cards |
| `/sitemap.xml`, `/robots.txt`, `/ads.txt` | Crawlers |

## Content format

```yaml
---
lang: en
title: ...
date: '2026-04-12'
summary: ...
lat: 33.3088
lng: 131.5033
address: Beppu, Oita
categories: [Luxury, Great View, Private Bath]
thumbnail: ...
seo_title: ...          # optional
seo_description: ...    # optional
---
```

Categories: Private Bath, Tattoo OK, Great View, Luxury, Local. Quality checks are in `script/content_quality.py` and `script/content_guards.py`.

## Editing rules

- Markdown in `app/content` is the source. Run `python script/build_data.py` after editing it.
- Do not change `date`. Change `updated` only when the body really changed.
- Do not change URLs, canonical, robots or hreflang without a redirect plan.
- Keep language versions of a page in step.
- Do not invent prices, opening hours, visits or authors. Link to the official source instead.
- Never commit `.env`, key files, databases or logs. Check `git status` before every commit.

## Settings

Put local values in `.env`.

| Name | Use |
|---|---|
| `GOOGLE_MAPS_API_KEY` | Browser map |
| `GOOGLE_PLACES_API_KEY` | Photo script |
| `AFFILIATE_OKONSEN_ENABLED`, `AMAZON_OKONSEN_ENABLED` | Affiliate boxes on or off |
| `AGODA_PARTNERS_CID`, `AMAZON_JP_TAG` | Affiliate accounts |
| `STORE_BACKEND`, `FIRESTORE_COLLECTION`, `FIRESTORE_PROJECT` | Visit log storage (SQLite locally, Firestore in production) |
| `VISITLOG_SECRET` or `SESSION_SECRET` | Signs visit-log requests |
| `REACTIONS_COLLECTION` | Firestore collection for the like button |
| `SITE_URL`, `PORT` | Canonical base URL, server port (8080) |

## Scripts

| Script | Use |
|---|---|
| `build_data.py` | Markdown to JSON and sitemaps |
| `onsen_generator.py`, `guide_generator.py` | Write new pages |
| `fetch_images.py`, `optimize_images.py` | Photos |
| `check_index_health.py`, `index_status_report.py`, `gsc_reindex_audit.py` | Search index checks |
| `fix_mixed_language.py`, `fix_markdown_frontmatter.py` | Content repairs |

The writing scripts import `site_llm` from a shared folder next to the repository. It is not part of this repository, so a plain clone can run, build and test the site but cannot generate articles.

## Deploy

Merging to `main` does not deploy. A deploy uploads the local folder with Cloud Build:

```bash
./deploy.sh --deploy-only
```

The build runs the tests, builds the image and updates Cloud Run. Secrets come from Secret Manager. `Dockerfile` and `cloudbuild.yaml` are kept out of this repository by `.gitignore`, so deploy from the maintainer's folder, on an up-to-date `main` with no unfinished files. Do not use `--with-git`: it adds every file in the folder.

## After a deploy

1. Open `/`, one onsen page, one guide, `/sitemap.xml` and `/robots.txt`.
2. Resubmit the sitemap in Search Console.
3. If needed, inspect the core pages by hand. They are listed in `CORE_GUIDE_BASES` and `CORE_ONSEN_IDS` in `app/config.py`.
4. Check that an old URL still returns 301 or 410 as listed in `app/seo.py`.

Do not request indexing for `/card/*`, redirected URLs or removed URLs. Do not use the Indexing API; it is not for this type of page.

## License

All rights reserved.
