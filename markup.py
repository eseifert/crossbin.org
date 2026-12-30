# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""Turns code and the output of Crossbin into HTML for the site."""

import re
from html import escape

REPOSITORY = "https://github.com/eseifert/crossbin"
RULE = r"(?:win|mac|linux)-[a-z0-9-]+"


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
