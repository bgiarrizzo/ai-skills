#!/usr/bin/env python3
"""Build the presentation website into dist, one folder per language.

site.json holds what does not depend on the language. Each file of locales is a
language: adding one is enough to publish it.
Usage: build.py [--base-url https://example.com] [--store-url URL]
"""

import argparse
import json
import re
import shutil
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE = json.loads((ROOT / "site.json").read_text("utf-8"))
DEFAULT = SITE["default_language"]


def load_locales() -> dict[str, dict[str, str]]:
    """Read every locale and check that it has the same keys as the default."""
    locales = {
        path.stem: json.loads(path.read_text("utf-8"))
        for path in sorted((ROOT / "locales").glob("*.json"))
    }
    expected = locales[DEFAULT].keys()
    for code, strings in locales.items():
        if difference := expected ^ strings.keys():
            keys = ", ".join(sorted(difference))
            raise SystemExit(f"{code}.json: missing or unknown keys: {keys}")
    return locales


def json_script(data: object) -> str:
    """Return JSON that is safe inside a script element."""
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def seo_links(codes: list[str], base_url: str, page: str) -> str:
    """Return canonical and hreflang links, which need the final address."""
    if not base_url:
        return ""
    links = [f'<link rel="canonical" href="{base_url}/{page}">']
    links += [
        f'<link rel="alternate" hreflang="{code}" href="{base_url}/{code}/">'
        for code in codes
    ]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{base_url}/">')
    return "\n".join(links)


def share_tags(strings: dict[str, str], base_url: str, page: str) -> str:
    """Return the link preview tags, which need the final address."""
    if not base_url:
        return ""
    tags = {
        "og:type": "website",
        "og:site_name": SITE["name"],
        "og:locale": strings["og_locale"],
        "og:title": strings["meta_title"],
        "og:description": strings["meta_description"],
        "og:url": f"{base_url}/{page}",
        "og:image": f"{base_url}/assets/share.jpg",
        "og:image:width": "1200",
        "og:image:height": "630",
        "og:image:alt": SITE["share_image_alt"],
    }
    lines = [
        f'<meta property="{name}" content="{escape(value)}">'
        for name, value in tags.items()
    ]
    lines.append('<meta name="twitter:card" content="summary_large_image">')
    return "\n".join(lines)


def structured_data(
    strings: dict[str, str], codes: list[str], base_url: str, page: str, store_url: str
) -> str:
    """Describe the product for search engines (schema.org)."""
    if not base_url:
        return ""
    app = {
        "@context": "https://schema.org",
        "name": SITE["name"],
        "description": strings["meta_description"],
        "url": f"{base_url}/{page}",
        "image": f"{base_url}/assets/icon-512.png",
        "inLanguage": codes,
        **SITE["structured_data"],
    }
    if store_url:
        app["installUrl"] = store_url
    return f'<script type="application/ld+json">{json_script(app)}</script>'


def write_crawler_files(codes: list[str], base_url: str) -> None:
    """Write robots.txt and the sitemap, which need the final address."""
    alternates = "".join(
        f'<xhtml:link rel="alternate" hreflang="{code}" href="{base_url}/{path}"/>'
        for code, path in [*((c, f"{c}/") for c in codes), ("x-default", "")]
    )
    urls = "".join(
        f"<url><loc>{base_url}/{path}</loc>{alternates}</url>\n"
        for path in ["", *(f"{code}/" for code in codes)]
    )
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
        ' xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{urls}</urlset>\n",
        "utf-8",
    )
    (DIST / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {base_url}/sitemap.xml\n", "utf-8"
    )


def language_items(
    locales: dict[str, dict[str, str]], prefix: str, index: str, current: str = ""
) -> str:
    """Return the list items linking to every language."""
    return "".join(
        f'<li><a href="{prefix}{code}/{index}" lang="{code}"'
        f' hreflang="{code}" data-language="{code}"'
        f"{' aria-current="page"' if code == current else ''}>"
        f"{escape(strings['language_name'])}</a></li>"
        for code, strings in locales.items()
    )


def screenshot(code: str, shot: str) -> str:
    """Return the screenshot path, in the default language when it has none."""
    device, state = shot.split("-", 1)
    name = f"assets/screenshots/{device}-{code}-{state}.webp"
    if not (ROOT / name).exists():
        print(f"{code}: no {shot} screenshot, using {DEFAULT}")
        name = f"assets/screenshots/{device}-{DEFAULT}-{state}.webp"
    return f"../{name}"


def main() -> None:
    """Build the site."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="", help="public address")
    parser.add_argument("--store-url", default="", help="App Store page")
    args = parser.parse_args()
    base_url = escape(args.base_url.rstrip("/"))
    # Published links match the canonical addresses; a local file needs its name.
    index = "" if base_url else "index.html"
    app_id = re.search(r"/id(\d+)", args.store_url)

    locales = load_locales()
    codes = list(locales)
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(
        ROOT / "assets", DIST / "assets", ignore=shutil.ignore_patterns(".*")
    )

    page = Template((ROOT / "template.html").read_text("utf-8"))
    for code, strings in locales.items():
        text = {key: escape(value) for key, value in strings.items()}
        store = f'<p class="store">{text["store_soon"]}</p>'
        if args.store_url:
            store = (
                f'<a class="store" href="{escape(args.store_url)}">'
                f"{text['store_link']}</a>"
            )
        script_strings = {
            key.removeprefix("js_"): value
            for key, value in strings.items()
            if key.startswith("js_")
        }
        shots = {
            f"shot_{shot.replace('-', '_')}": screenshot(code, shot)
            for shot in SITE["screenshots"]
        }
        html = page.substitute(
            text,
            **shots,
            lang=code,
            name=escape(SITE["name"]),
            store=store,
            home=index or "./",
            seo_links=seo_links(codes, base_url, f"{code}/"),
            share_tags=share_tags(strings, base_url, f"{code}/"),
            structured_data=structured_data(
                strings, codes, base_url, f"{code}/", args.store_url
            ),
            store_banner=(
                f'<meta name="apple-itunes-app" content="app-id={app_id[1]}">'
                if app_id
                else ""
            ),
            language_items=language_items(locales, "../", index, code),
            script_strings=json_script(script_strings),
        )
        (DIST / code).mkdir()
        (DIST / code / "index.html").write_text(html, "utf-8")

    redirect = Template((ROOT / "redirect.html").read_text("utf-8"))
    (DIST / "index.html").write_text(
        redirect.substitute(
            languages=json.dumps(codes),
            default=DEFAULT,
            name=escape(SITE["name"]),
            language_items=language_items(locales, "", index),
            index=index,
            meta_description=escape(locales[DEFAULT]["meta_description"]),
            meta_title=escape(locales[DEFAULT]["meta_title"]),
            seo_links=seo_links(codes, base_url, ""),
            share_tags=share_tags(locales[DEFAULT], base_url, ""),
        ),
        "utf-8",
    )
    if base_url:
        write_crawler_files(codes, base_url)
    else:
        print("No --base-url: canonical, sharing, sitemap and robots.txt left out")
    print(f"Built {', '.join(codes)} in {DIST}")


if __name__ == "__main__":
    main()
