# crossbin.org

The source of <https://crossbin.org>, the website of [Crossbin](https://github.com/eseifert/crossbin).

The site is made of static files, and loads nothing from other servers. The only script is for the button that switches between light and dark. Without it, the site follows the system.

## Preview locally

You need Python 3.12 or newer. The first line gets Crossbin's documentation, which is a submodule:

```sh
git submodule update --init
python3 -m venv .venv
.venv/bin/pip install --require-hashes --requirement requirements.txt
.venv/bin/python build.py
.venv/bin/python check.py
python3 -m http.server --directory public
```

Then open <http://localhost:8000>. `check.py` finds broken links, missing descriptions, and everything that would be loaded from elsewhere.

## Where to find what

| Path | Content |
|---|---|
| `build.py` | builds the site into `public/` |
| `markup.py` | turns the Markdown of Crossbin's documentation into HTML |
| `templates/` | the pages. The text of the home page is in `home.html` |
| `content/get-started.md` | the first steps |
| `content/rules.toml` | titles and descriptions of the rules for search engines |
| `examples/` | the comparison on the home page, and the script that made it |
| `static/` | files that are published as they are |
| `images/` | the sources of the pictures in `static/` |
| `identity/` | logo and colours, and how to use them |
| `crossbin/` | the released version of Crossbin, whose documentation the site shows |

To change the guide, the reference or the text of a rule, change it in Crossbin's repository. It appears here with the next release.

## After a release of Crossbin

```sh
git -C crossbin fetch --tags
git -C crossbin checkout vX.Y.Z
examples/compare.sh PATH/TO/crossbin > examples/compare.txt
```

`compare.sh` needs the published program of this version. Then build and check the site. This fails if a new rule has no title in `content/rules.toml` yet.

The documentation changes by itself, but the site has its own text, too. Read the changelog, and see whether `templates/home.html`, `content/get-started.md` and the descriptions in `content/rules.toml` still fit: messages that people see, kinds of packages, and what a rule finds.

## Pictures

[rsvg-convert](https://gitlab.gnome.org/GNOME/librsvg) draws them. For the first one, IBM Plex Sans has to be installed:

```sh
rsvg-convert images/preview.svg -o static/preview.png
rsvg-convert -w 180 images/touch-icon.svg -o static/apple-touch-icon.png
```

## Publishing

Every push to `main` builds and checks the site, and publishes it on GitHub Pages.

## Licence

The website is under the [Mozilla Public License 2.0](LICENSE), like Crossbin and its documentation.

The fonts in `static/fonts` are IBM Plex by IBM, under the [SIL Open Font License 1.1](static/fonts/LICENSE.txt). They are the unchanged files for Latin text from the npm packages `@ibm/plex-sans` 2.0.0 and `@ibm/plex-mono` 2.5.0.
