# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Builds the site into public/."""

import base64
import hashlib
import json
import re
import shutil
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

import markup

ROOT = Path(__file__).parent
CROSSBIN = ROOT / "crossbin"
PUBLIC = ROOT / "public"
SITE = "https://crossbin.org"

VERSION = tomllib.loads((CROSSBIN / "Cargo.toml").read_text())["workspace"]["package"][
    "version"
]
SYSTEMS = {"win": "Windows", "mac": "macOS", "linux": "Linux"}


@dataclass
class Page:
    path: str
    title: str
    description: str
    template: str
    # The pages above it, each with its name and path.
    above: list[tuple[str, str]] = field(default_factory=list)
    # What the template needs besides.
    more: dict = field(default_factory=dict)


# Path, title for search engines, title on the page, description, and the file in
# Crossbin's repository.
DOCUMENTS = [
    (
        "/docs/guide/",
        "Guide: check, compare and test releases",
        "Guide",
        "How to check a release before you publish it, compare it with the last one, let "
        "GitHub or GitLab do both, and run Windows and macOS programs on Linux.",
        "docs/guide.md",
    ),
    (
        "/docs/reference/",
        "Reference: commands, options and settings",
        "Reference",
        "All commands and options of Crossbin, what it reads, the settings in "
        "crossbin.toml, the JSON output, the GitHub action and the container image.",
        "docs/reference.md",
    ),
    (
        "/docs/accuracy/",
        "How far to trust the results",
        "How far to trust the results",
        "What Crossbin finds and what it cannot see, measured with releases that did not "
        "start for their users, and with the Windows tests of ten projects in Wine.",
        "docs/accuracy.md",
    ),
]
DOCS = [("Get started", "/docs/")] + [(d[2], d[0]) for d in DOCUMENTS]


def source(path: str) -> str:
    return (CROSSBIN / path).read_text()


def document(text: str, path: str) -> markup.Document:
    return markup.Document(text, path, VERSION)


def section(text: str, heading: str) -> str:
    """The part of a Markdown file below this heading."""
    return text.split(f"\n## {heading}\n")[1].split("\n## ")[0].strip()


def home() -> Page:
    installing = section(source("README.md"), "Installing")
    example = (ROOT / "examples/compare.txt").read_text()
    found, tried = re.search(
        r"in (\d+) of these (\d+) releases", source("docs/accuracy.md")
    ).groups()
    return Page(
        "/",
        "Crossbin: check releases for Windows, macOS and Linux",
        "Crossbin checks Windows, macOS and Linux release packages for compatibility "
        "problems before you ship: missing DLLs, a glibc that is too new, unsigned code.",
        "home.html",
        more={
            "example": Markup(markup.code(example, "console")),
            # The first command there is the one for Linux.
            "install": installing.split("```sh\n")[1].split("```")[0],
            "rules": {name: meaning for name, _, meaning in rule_table()},
            "found": found,
            "tried": tried,
        },
    )


def documentation() -> list[Page]:
    def page(path, title, name, description, content, file):
        more = {
            "name": name,
            "content": Markup(content.html),
            "headings": [(id, Markup(html)) for id, html in content.headings],
            "documents": DOCS,
            "source": file,
        }
        above = [("Docs", "/docs/")] if path != "/docs/" else []
        return Page(path, title, description, "document.html", above, more)

    text = (ROOT / "content/get-started.md").read_text()
    for name, value in {
        "version": VERSION,
        "installing": section(source("README.md"), "Installing"),
        "comparison": (ROOT / "examples/compare.txt").read_text().strip(),
    }.items():
        text = text.replace("{{ " + name + " }}", value)
    first = page(
        "/docs/",
        "Get started: install Crossbin and check a release",
        "Get started",
        "Install Crossbin on Linux, macOS or Windows, check your first release, compare "
        "it with the last one, and let GitHub or GitLab check every build.",
        document(text, "README.md"),
        None,
    )
    return [first] + [
        page(path, title, name, description, document(source(file), file), file)
        for path, title, name, description, file in DOCUMENTS
    ]


def rule_table() -> list[tuple[str, str, str]]:
    """Name, severities and meaning of each rule, from the table in the reference."""
    return re.findall(
        r"^\| \[`([\w-]+)`\]\(\S+\) \| ([^|]+) \| (.+) \|$",
        section(source("docs/reference.md"), "Rules"),
        re.MULTILINE,
    )


def rules() -> list[Page]:
    file = "crates/crossbin-check/RULES.md"
    text = source(file)
    texts = tomllib.loads((ROOT / "content/rules.toml").read_text())
    groups = {system: [] for system in SYSTEMS.values()}
    pages = []
    for name, severities, meaning in rule_table():
        system = SYSTEMS[name.split("-")[0]]
        # The reference says "any" for a rule that can have all of them.
        severities = severities.replace("any", "error, warning, info").split(", ")
        groups[system].append((name, severities, Markup(document(meaning, file).html)))
        more = {
            "name": name,
            "meaning": meaning.replace("`", ""),
            "system": system,
            "content": Markup(document(section(text, f"`{name}`"), file).html),
            "group": groups[system],
        }
        pages.append(
            Page(
                f"/rules/{name}/",
                texts[name]["title"],
                texts[name]["description"],
                "rule.html",
                [("Rules", "/rules/")],
                more,
            )
        )
    intro = text.split("\n## ")[0].split("\n\n", 2)[2]
    index = Page(
        "/rules/",
        f"The {len(pages)} compatibility problems that Crossbin finds",
        "Why programs do not start on other computers: missing DLLs and dylibs, a newer "
        "glibc or macOS than the user has, broken signatures. With the fix for each.",
        "rules.html",
        more={
            "intro": Markup(document(intro, file).html),
            "groups": groups,
            "count": len(pages),
        },
    )
    return [index] + pages


def structured_data(page: Page) -> str:
    """Tells search engines what a page is, as JSON-LD."""
    if page.path == "/":
        data = {
            "@type": "SoftwareApplication",
            "name": "Crossbin",
            "url": SITE + "/",
            "description": page.description,
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Linux, macOS, Windows",
            "softwareVersion": VERSION,
            "license": "https://www.mozilla.org/MPL/2.0/",
            "downloadUrl": f"{markup.REPOSITORY}/releases",
            "sameAs": markup.REPOSITORY,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        }
    else:
        trail = [("Crossbin", "/"), *page.above, (page.title, page.path)]
        data = {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": position,
                    "name": name,
                    "item": SITE + path,
                }
                for position, (name, path) in enumerate(trail, 1)
            ],
        }
    text = json.dumps({"@context": "https://schema.org", **data}, ensure_ascii=False)
    return text.replace("<", "\\u003c")


def security_policy(scripts: list[str]) -> str:
    """Browsers then refuse everything that does not come from this site."""
    hashes = [
        base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        for script in scripts
    ]
    allowed = " ".join(f"'sha256-{value}'" for value in hashes)
    return (
        "default-src 'none'; style-src 'self'; font-src 'self'; img-src 'self'; "
        f"script-src 'self' {allowed}; base-uri 'none'; form-action 'none'"
    )


def main():
    shutil.rmtree(PUBLIC, ignore_errors=True)
    shutil.copytree(ROOT / "static", PUBLIC)

    environment = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    inline = {
        name: Markup((ROOT / "templates" / name).read_text().strip())
        for name in ("scheme.js", "speculation.json")
    }
    environment.globals.update(
        site=SITE,
        version=VERSION,
        repository=markup.REPOSITORY,
        inline=inline,
        code=lambda text: Markup(markup.code(text)),
        policy=security_policy(list(inline.values())),
    )

    pages = [home(), *documentation(), *rules()]
    for page in pages:
        html = environment.get_template(page.template).render(
            page=page, data=Markup(structured_data(page)), **page.more
        )
        file = PUBLIC / page.path.strip("/") / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(html + "\n")
    missing = Page("/404.html", "Page not found", "", "404.html")
    html = environment.get_template(missing.template).render(page=missing, data=None)
    (PUBLIC / "404.html").write_text(html + "\n")

    addresses = "".join(f"<url><loc>{SITE}{p.path}</loc></url>\n" for p in pages)
    (PUBLIC / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{addresses}</urlset>\n"
    )
    print(f"{len(pages)} pages in {PUBLIC}")


if __name__ == "__main__":
    main()
