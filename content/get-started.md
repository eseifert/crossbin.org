Crossbin reads finished programs, libraries and packages, and says why they would not start on somebody else's computer. This page leads from the download to a check of every build.

## Install

{{ installing }}

## Check a release

Put everything that you want to publish into one directory, and check it as a whole:

```sh
crossbin check dist
```

Crossbin looks at all files for Windows, macOS and Linux in there, also inside packages such as `.zip`, `.whl`, `.rpm`, `.msi` and `.dmg`. It never runs them, so one computer can check the files for all three systems. An error means that a file will not start on at least one of the systems that you support. Below it are the reason, the file and a hint, and often the setting for your compiler.

You decide how old these systems may be:

```sh
crossbin check --min-windows 10.0.19045 --min-macos 11.0 --min-glibc 2.31 dist
```

`crossbin explain RULE` tells more about a problem. The same texts are on the pages of the [rules](/rules/).

## Compare it with the last release

A new compiler or a new image in the CI can raise what your files need, without any change in your project. `crossbin compare` notices that. Give it the files of the last release and the new ones:

```console
{{ comparison }}
```

The program needed glibc 2.28 before, and now it needs 2.34. It does not start any more on systems with an older one, such as Ubuntu 20.04 and Debian 11, which have 2.31. The page of the rule tells [which distribution has which glibc](/rules/linux-glibc-too-new/), and how to build for an older one.

If you only want to support newer systems from now on, say so with `--min-glibc 2.34`.

In November 2026, this happened to many projects at once: `ubuntu-latest` of GitHub became Ubuntu 26.04. Many programs that are built there do not only need a newer glibc, but also [a processor with AVX2](/rules/linux-cpu-too-new/).

## Check every build

`crossbin check` fails if there are errors, so it works in any CI. For GitHub Actions, add this job. `build` stands for the jobs that upload your files:

```yaml
  check-release:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v8
        with:
          path: dist
      - uses: eseifert/crossbin@v{{ version }}
        with:
          path: dist
```

The guide also has a job for [GitLab](/docs/guide/#let-github-or-gitlab-check-every-build), and shows how to use Crossbin with GoReleaser, dist, cibuildwheel and maturin.

## What to read next

- [Guide](/docs/guide/): how to do common tasks, and what to do when something goes wrong
- [Reference](/docs/reference/): all commands, options and settings, and the JSON output
- [Rules](/rules/): every problem that Crossbin finds, with the fix
- [How far to trust the results](/docs/accuracy/): what Crossbin cannot see
