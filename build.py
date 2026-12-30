# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Builds the site into public/."""

import base64
import hashlib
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


@dataclass
class Page:
    path: str
    title: str
    description: str
    template: str
    # What the template needs besides.
    more: dict = field(default_factory=dict)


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
        for name in ("speculation.json",)
    }
    environment.globals.update(
        site=SITE,
        version=VERSION,
        repository=markup.REPOSITORY,
        inline=inline,
        policy=security_policy(list(inline.values())),
    )

    pages = []
    for page in pages:
        html = environment.get_template(page.template).render(page=page, **page.more)
        file = PUBLIC / page.path.strip("/") / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(html + "\n")
    missing = Page("/404.html", "Page not found", "", "404.html")
    html = environment.get_template(missing.template).render(page=missing)
    (PUBLIC / "404.html").write_text(html + "\n")

    print(f"{len(pages)} pages in {PUBLIC}")


if __name__ == "__main__":
    main()
