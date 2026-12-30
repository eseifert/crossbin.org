# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Checks the built site in public/ for mistakes that nobody sees at a glance."""

import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from itertools import pairwise
from pathlib import Path
from urllib.parse import urljoin, urlsplit

PUBLIC = Path(__file__).parent / "public"
SITE = "https://crossbin.org"
# Attributes that make the browser load something. A link that people follow is not one.
LOADS = {"src", "srcset", "poster", "data"}


class Page(HTMLParser):
    def __init__(self, file: Path):
        super().__init__()
        path = "/" + file.relative_to(PUBLIC).as_posix()
        self.path = path.removesuffix("index.html")
        self.ids = []
        self.links = []
        self.loaded = []
        self.headings = []
        self.meta = {}
        self.canonical = None
        self.texts = {"title": "", "ld": ""}
        self.problems = []
        self._inside = None
        self.feed(file.read_text())

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if "id" in attributes:
            self.ids.append(attributes["id"])
        if tag == "a":
            self.links.append(attributes["href"])
        elif tag == "link" and attributes["rel"] == "canonical":
            self.canonical = attributes["href"]
        elif tag == "link":
            self.loaded.append(attributes["href"])
        elif tag == "meta":
            name = attributes.get("name") or attributes.get("property")
            self.meta[name] = attributes.get("content")
        elif tag == "img" and "alt" not in attributes:
            self.problems.append("an image without alt")
        elif tag == "title":
            self._inside = "title"
        elif tag == "script" and attributes.get("type") == "application/ld+json":
            self._inside = "ld"
        elif re.fullmatch("h[1-6]", tag):
            self.headings.append(int(tag[1]))
        self.loaded += [value for name, value in attributes.items() if name in LOADS]
        if "style" in attributes or any(name.startswith("on") for name in attributes):
            self.problems.append(f"the security policy forbids an attribute of <{tag}>")

    def handle_endtag(self, _tag):
        self._inside = None

    def handle_data(self, data):
        if self._inside:
            self.texts[self._inside] += data


def exists(path: str) -> bool:
    file = PUBLIC / path.lstrip("/")
    return (file / "index.html").is_file() if path.endswith("/") else file.is_file()


def check(page: Page, ids: dict[str, list[str]]):
    """Yields the problems of one page. `ids` has those of all pages."""
    yield from page.problems
    for name, count in Counter(page.ids).items():
        if count > 1:
            yield f"the id {name} exists {count} times"

    for link in page.links:
        target = urlsplit(urljoin(SITE + page.path, link))
        if f"{target.scheme}://{target.netloc}" != SITE:
            if target.scheme != "https":
                yield f"a link without encryption: {link}"
        elif not exists(target.path):
            yield f"a link to a missing page: {link}"
        elif target.fragment and target.fragment not in ids[target.path]:
            yield f"a link to a missing place: {link}"
    for address in page.loaded:
        if not address.startswith("/") or address.startswith("//"):
            yield f"loads something from elsewhere: {address}"
        elif not exists(address):
            yield f"loads something that is missing: {address}"

    if page.headings.count(1) != 1:
        yield f"{page.headings.count(1)} headings of the first level"
    for above, below in pairwise(page.headings):
        if below > above + 1:
            yield f"a heading of level {below} follows one of level {above}"

    if page.path == "/404.html":
        return
    if page.canonical != SITE + page.path:
        yield f"the canonical address is {page.canonical}"
    # Search engines cut off what is longer.
    title = page.texts["title"].removesuffix(" | Crossbin")
    if not 15 <= len(title) <= 60:
        yield f"the title has {len(title)} characters"
    if not 70 <= len(page.meta["description"]) <= 160:
        yield f"the description has {len(page.meta['description'])} characters"
    if not exists(page.meta["og:image"].removeprefix(SITE)):
        yield "the preview image is missing"
    json.loads(page.texts["ld"])


def main():
    pages = [Page(file) for file in sorted(PUBLIC.rglob("*.html"))]
    ids = {page.path: page.ids for page in pages}
    problems = [f"{page.path}: {text}" for page in pages for text in check(page, ids)]

    for what in ("title", "description"):
        texts = Counter(page.texts.get(what) or page.meta.get(what) for page in pages)
        problems += [
            f"same {what}: {text}" for text, count in texts.items() if count > 1
        ]

    listed = re.findall(r"<loc>(.*?)</loc>", (PUBLIC / "sitemap.xml").read_text())
    expected = [SITE + page.path for page in pages if page.path != "/404.html"]
    if sorted(listed) != sorted(expected):
        problems.append("sitemap.xml does not have the same pages")

    for file in PUBLIC.rglob("*.css"):
        for address in re.findall(r"url\(\"?(.*?)\"?\)", file.read_text()):
            if not address.startswith("/") or not exists(address):
                problems.append(f"{file.name}: {address} is not on this site")

    print(*problems or [f"{len(pages)} pages without problems"], sep="\n")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
