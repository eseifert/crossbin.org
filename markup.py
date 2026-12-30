# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Turns the Markdown of Crossbin's documentation into HTML for the site."""

import posixpath
import re
from html import escape
from itertools import pairwise

from markdown_it import MarkdownIt

REPOSITORY = "https://github.com/eseifert/crossbin"
RULE = r"(?:win|mac|linux)-[a-z0-9-]+"


class Document:
    """The HTML of a text, with the headings for its table of contents."""

    def __init__(self, text: str, source: str, version: str):
        """`source` is the path of the file in Crossbin's repository."""
        self.headings: list[tuple[str, str]] = []
        self._source = source
        self._version = version
        self._parser = MarkdownIt("commonmark").enable("table")
        self._parser.add_render_rule("fence", self._fence)
        self._parser.add_render_rule("code_inline", self._code_inline)
        tokens = self._parser.parse(text)
        self._title_and_contents(tokens)
        self._adapt(tokens)
        self.html = self._parser.renderer.render(tokens, self._parser.options, {})

    def _title_and_contents(self, tokens):
        """The page prints the title itself, and makes its own table of contents."""
        if tokens and tokens[0].tag == "h1":
            del tokens[:3]
        for start, token in enumerate(tokens):
            if token.type == "heading_open":
                return
            if token.type == "bullet_list_open":
                end = next(
                    i
                    for i, other in enumerate(tokens)
                    if other.type == "bullet_list_close" and other.level == token.level
                )
                links = [
                    child.attrGet("href")
                    for item in tokens[start:end]
                    for child in item.children or []
                    if child.type == "link_open"
                ]
                if links and all(link.startswith("#") for link in links):
                    del tokens[start : end + 1]
                return

    def _adapt(self, tokens):
        used = set()
        header = []
        column = 0
        for index, token in enumerate(tokens):
            for child in token.children or []:
                if child.type == "link_open":
                    child.attrSet("href", self.address(child.attrGet("href")))
            match token.type:
                case "heading_open":
                    inline = tokens[index + 1]
                    name = anchor("".join(c.content for c in inline.children), used)
                    token.attrSet("id", name)
                    if token.tag == "h2":
                        self.headings.append((name, self._inline(inline)))
                case "table_open":
                    header = []
                case "tr_open":
                    column = 0
                case "th_open":
                    token.attrSet("scope", "col")
                    header.append(tokens[index + 1].content.replace("`", ""))
                case "td_open":
                    # Small screens show each row as a block, with these in front.
                    if header[column] and tokens[index + 1].content:
                        token.attrSet("data-label", header[column])
                    column += 1
                case "inline":
                    severities(token.children)

    def _inline(self, token) -> str:
        return self._parser.renderer.renderInline(
            token.children, self._parser.options, {}
        )

    def address(self, link: str) -> str:
        """Where the target of a link in Crossbin's repository is on this site."""
        link = link.removeprefix(f"{REPOSITORY}/blob/main/")
        if link.startswith(("https:", "http:", "/")):
            return link
        path, _, fragment = link.partition("#")
        path = (
            posixpath.normpath(posixpath.join(posixpath.dirname(self._source), path))
            if path
            else self._source
        )
        if path.endswith("RULES.md"):
            return f"/rules/{fragment}/" if fragment else "/rules/"
        fragment = f"#{fragment}" if fragment else ""
        if path == self._source:
            return fragment
        if path == "README.md":
            return f"/docs/{fragment.replace('#installing', '#install')}"
        if match := re.fullmatch(r"docs/(\w+)\.md", path):
            return f"/docs/{match[1]}/{fragment}"
        return f"{REPOSITORY}/blob/v{self._version}/{path}{fragment}"

    def _fence(self, tokens, index, _options, _env):
        return code(tokens[index].content, tokens[index].info.strip())

    def _code_inline(self, tokens, index, _options, _env):
        return f"<code>{plain(tokens[index].content)}</code>"


def anchor(heading: str, used: set[str]) -> str:
    """The same name as on GitHub, so that links work in both places."""
    name = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
    if name in used:
        count = 1
        while f"{name}-{count}" in used:
            count += 1
        name = f"{name}-{count}"
    used.add(name)
    return name


def severities(children):
    """Shows `*error*` and `**error**` with a shape, like everywhere on the site."""
    for before, token in pairwise(children):
        name = token.content.rstrip(".")
        if before.type in ("em_open", "strong_open") and name in (
            "error",
            "warning",
            "info",
        ):
            before.attrSet("class", f"severity {name}")


def plain(text: str) -> str:
    """Escapes code. Browsers would break lines within options, after a hyphen."""
    return re.sub(
        r"(?<!\S)-[^\s&]{2,24}(?!\S)",
        r'<span class="option">\g<0></span>',
        escape(text, quote=False),
    )


def code(text: str, kind: str = "") -> str:
    """A block of code. One with a prompt looks like a terminal."""
    text = text.rstrip()
    if kind == "console":
        html = "\n".join(terminal(line) for line in text.split("\n"))
        return f'<pre class="terminal"><code>{html}</code></pre>\n'
    return f"<pre><code>{plain(text)}</code></pre>\n"


def terminal(line: str) -> str:
    """Marks commands and findings, and links the rules."""
    line = plain(line)
    if line.startswith("$ "):
        return f'<span class="command">{line}</span>'
    line = re.sub(rf"\(({RULE})\)$", r'(<a href="/rules/\1/">\1</a>)', line)
    return re.sub(
        r"^( +)(error|warning): (.*?)(?= \(<a|$)",
        r'\1<span class="\2">\2:</span> <span class="what">\3</span>',
        line,
    )
