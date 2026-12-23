"""
Build the bilingual documentation, served by the site under /docs/.

    python docs/build.py html       all languages -> _run/docs/html/<lang>/
    python docs/build.py html --lenient   the same, but warnings do not fail
                                    the build (scripts/deploy.sh)
    python docs/build.py html --standalone   the same, for a place without a
                                    Form Builder: GitHub Pages
                                    (.github/workflows/docs.yml)
    python docs/build.py update-po  extract the English texts and update the
                                    catalog docs/locale/<lang>/LC_MESSAGES/sphinx.po
    python docs/build.py stat       translated / fuzzy / untranslated texts

The translation itself is the standard Sphinx tooling, used as it is
(https://www.sphinx-doc.org/en/master/usage/advanced/intl.html): Sphinx's
gettext builder extracts the English texts, sphinx-intl updates the catalog
and counts what is left, and `sphinx-build -D language=<lang>` builds one
language, compiling its catalog on the way. The sources are English;
untranslated texts appear in English.

Sphinx builds one language per run and leaves the rest to the project. This
script adds:

- a loop over LANGUAGES, each language into its own directory;
- small pages that send a visitor to the documentation in their language:
  /docs/ itself, and the pages of the former single-language documentation
  (LEGACY_PAGES), which may be bookmarked;
- a build into a new directory, swapped in at the end, so a failing build
  leaves the served documentation as it was;
- a catalog without the pages that stay English (ENGLISH_ONLY);
- strict builds, where warnings fail the build, unless --lenient: a deploy
  must not stop over a broken link in the docs;
- --standalone, which sets the Sphinx tag `standalone`: the documentation is
  not served by a Form Builder, so there is no /admin/ next to it. conf.py
  leaves out the button of the header, the pages leave out what points to it
  (`{only} not standalone`).

Python rather than make: the steps around the Sphinx calls are file operations,
and one command serves the deploy (scripts/deploy.sh), CI and development.
docs/Makefile has shortcuts to it.
"""

import shutil
import subprocess
import sys
from pathlib import Path

DOCS_DIR = Path(__file__).resolve().parent
BUILD_DIR = DOCS_DIR.parent / "_run" / "docs"
HTML_DIR = BUILD_DIR / "html"
LOCALE_DIR = DOCS_DIR / "locale"

# The source language first. Keep in step with html_context["doc_languages"]
# in conf.py, which labels them in the language switcher.
LANGUAGES = ["en", "de"]
TRANSLATIONS = LANGUAGES[1:]

# Pages for operators and developers stay English: update-po leaves them out of
# the catalog, so the other languages show the English text. Their start page is
# translated, it says so.
ENGLISH_ONLY = ["ops/*.pot"]
TRANSLATED_ANYWAY = ["ops/index.pot"]

# Pages of the former single-language documentation -> their page now
LEGACY_PAGES = {
    "index": "index",
    "getting-started": "forms/getting-started",
    "faq": "forms/faq",
    "fields": "forms/fields",
    "structure": "forms/structure",
    "polls": "forms/polls",
    "setup": "ops/installation",
}


def run(*args):
    print("+", " ".join(str(arg) for arg in args), flush=True)
    subprocess.run([str(arg) for arg in args], check=True)


def sphinx_build(builder, language, out_dir, strict=True, tags=(), options=()):
    # Strict: warnings, e.g. a broken link or an inconsistent translation,
    # fail the build; --keep-going reports all of them first
    warnings = ["-W", "--keep-going"] if strict else []
    run(
        sys.executable, "-m", "sphinx",
        "-b", builder,
        "-D", f"language={language}",
        *[arg for tag in tags for arg in ("-t", tag)],
        *[arg for option in options for arg in ("-D", option)],
        *warnings,
        "-d", BUILD_DIR / "doctrees" / builder / language,
        DOCS_DIR, out_dir,
    )


def build_html(strict=True, tags=()):
    new_dir = BUILD_DIR / "html.new"
    shutil.rmtree(new_dir, ignore_errors=True)

    for language in LANGUAGES:
        sphinx_build("html", language, new_dir / language, strict=strict, tags=tags)

    redirect = (DOCS_DIR / "_root" / "redirect.html").read_text(encoding="utf-8")
    redirect = redirect.replace("@LANGUAGES@", ",".join(LANGUAGES))
    for old_page, page in LEGACY_PAGES.items():
        (new_dir / f"{old_page}.html").write_text(
            redirect.replace("@PAGE@", page), encoding="utf-8"
        )

    # Swap in the new build; WhiteNoise (settings MORE_WHITENOISE) reads the
    # files when the site starts, which the deploy does afterwards
    old_dir = BUILD_DIR / "html.old"
    shutil.rmtree(old_dir, ignore_errors=True)
    if HTML_DIR.exists():
        HTML_DIR.rename(old_dir)
    new_dir.rename(HTML_DIR)
    shutil.rmtree(old_dir, ignore_errors=True)
    print(f"Built {', '.join(LANGUAGES)} into {HTML_DIR}")


def update_po():
    pot_dir = BUILD_DIR / "gettext"
    shutil.rmtree(pot_dir, ignore_errors=True)
    # One file per page first, to leave out the pages that stay English
    sphinx_build("gettext", LANGUAGES[0], pot_dir, options=["gettext_compact=0"])
    for pattern in ENGLISH_ONLY:
        for pot in pot_dir.glob(pattern):
            if pot.relative_to(pot_dir).as_posix() not in TRANSLATED_ANYWAY:
                pot.unlink()
    # Then all pages in one, the catalog of gettext_compact in conf.py
    catalog_dir = BUILD_DIR / "catalog"
    catalog_dir.mkdir(exist_ok=True)
    pots = sorted(pot_dir.rglob("*.pot"))
    run("msgcat", "--use-first", "-o", catalog_dir / "sphinx.pot", *pots)
    languages = [arg for language in TRANSLATIONS for arg in ("-l", language)]
    run(
        sys.executable, "-m", "sphinx_intl", "update", "--no-obsolete",
        "-p", catalog_dir, "-d", LOCALE_DIR, *languages,
    )


def stat():
    languages = [arg for language in TRANSLATIONS for arg in ("-l", language)]
    run(sys.executable, "-m", "sphinx_intl", "stat", "-d", LOCALE_DIR, *languages)


COMMANDS = {
    ("html",): build_html,
    ("html", "--lenient"): lambda: build_html(strict=False),
    ("html", "--standalone"): lambda: build_html(tags=["standalone"]),
    ("update-po",): update_po,
    ("stat",): stat,
}

if __name__ == "__main__":
    command = COMMANDS.get(tuple(sys.argv[1:]))
    if command is None:
        sys.exit(f"Usage: {sys.argv[0]} html [--lenient | --standalone] | update-po | stat")
    command()
