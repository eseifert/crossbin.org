# crossbin.org

The source of <https://crossbin.org>, the website of [Crossbin](https://github.com/eseifert/crossbin).

The site is made of static files, and loads nothing from other servers.

## Preview locally

You need Python 3.12 or newer. The first line gets Crossbin, which is a submodule:

```sh
git submodule update --init
python3 -m venv .venv
.venv/bin/pip install --require-hashes --requirement requirements.txt
.venv/bin/python build.py
python3 -m http.server --directory public
```

Then open <http://localhost:8000>.

## Where to find what

| Path | Content |
|---|---|
| `build.py` | builds the site into `public/` |
| `markup.py` | turns texts of Crossbin into HTML |
| `templates/` | the pages. |
| `static/` | files that are published as they are |
| `identity/` | logo and colours, and how to use them |
| `crossbin/` | the released version of Crossbin, from which the site takes texts |

## After a release of Crossbin

```sh
git -C crossbin fetch --tags
git -C crossbin checkout vX.Y.Z
```

Then build the site and look at it.

## Licence

The website is under the [Mozilla Public License 2.0](LICENSE), like Crossbin and its documentation.

The fonts in `static/fonts` are IBM Plex by IBM, under the [SIL Open Font License 1.1](static/fonts/LICENSE.txt). They are the unchanged files for Latin text from the npm packages `@ibm/plex-sans` 2.0.0 and `@ibm/plex-mono` 2.5.0.
