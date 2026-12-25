#!/usr/bin/env python3
"""Build the presentation website into dist, one folder per language.

Each language has the pages of PAGES. site.json holds what does not depend on the language. Each file of locales is a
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
# Address of each page under its language folder, and its template.
PAGES = {"": "template.html", "privacy/": "privacy.html"}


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


def alternates(codes: list[str], base_url: str, page: str) -> dict[str, str]:
    """Return the address of a page in every language, and for any other one."""
    default = f"{DEFAULT}/{page}" if page else ""
    urls = {code: f"{base_url}/{code}/{page}" for code in codes}
    return {**urls, "x-default": f"{base_url}/{default}"}


def seo_links(codes: list[str], base_url: str, folder: str, page: str) -> str:
    """Return canonical and hreflang links, which need the final address."""
    if not base_url:
        return ""
    links = [f'<link rel="canonical" href="{base_url}/{folder}{page}">']
    links += [
        f'<link rel="alternate" hreflang="{code}" href="{url}">'
        for code, url in alternates(codes, base_url, page).items()
    ]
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
    urls = ""
    for page in PAGES:
        addresses = alternates(codes, base_url, page)
        links = "".join(
            f'<xhtml:link rel="alternate" hreflang="{code}" href="{url}"/>'
            for code, url in addresses.items()
        )
        # The default address of a page may also be the one of a language.
        urls += "".join(
            f"<url><loc>{url}</loc>{links}</url>\n"
            for url in dict.fromkeys(addresses.values())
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
    locales: dict[str, dict[str, str]], prefix: str, page: str, current: str = ""
) -> str:
    """Return the list items linking to every language."""
    return "".join(
        f'<li><a href="{prefix}{code}/{page}" lang="{code}"'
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
    return name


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

    templates = {
        page: Template((ROOT / name).read_text("utf-8")) for page, name in PAGES.items()
    }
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
            f"shot_{shot.replace('-', '_')}": f"../{screenshot(code, shot)}"
            for shot in SITE["screenshots"]
        }
        for page, template in templates.items():
            root = "../" * (page.count("/") + 1)
            prefix = page.replace("/", "_")
            meta = {
                **strings,
                "meta_title": strings[f"{prefix}meta_title"],
                "meta_description": strings[f"{prefix}meta_description"],
            }
            html = template.substitute(
                text | {k: escape(meta[k]) for k in ("meta_title", "meta_description")},
                **shots,
                lang=code,
                root=root,
                name=escape(SITE["name"]),
                contact=escape(SITE["contact_email"]),
                store=store,
                home=f"{root}{code}/{index}" if page else index or "./",
                privacy=f"{root}{code}/privacy/{index}",
                seo_links=seo_links(codes, base_url, f"{code}/", page),
                share_tags=share_tags(meta, base_url, f"{code}/{page}"),
                structured_data=structured_data(
                    strings, codes, base_url, f"{code}/", args.store_url
                ),
                store_banner=(
                    f'<meta name="apple-itunes-app" content="app-id={app_id[1]}">'
                    if app_id
                    else ""
                ),
                language_items=language_items(locales, root, f"{page}{index}", code),
                script_strings=json_script(script_strings),
            )
            folder = DIST / code / page
            folder.mkdir(parents=True)
            (folder / "index.html").write_text(html, "utf-8")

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
            seo_links=seo_links(codes, base_url, "", ""),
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
