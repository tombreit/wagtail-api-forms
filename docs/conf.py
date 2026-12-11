# Sphinx configuration of the Form Builder documentation.
#
# The documentation is bilingual. The Markdown sources are English; the German
# translation lives in locale/de/LC_MESSAGES/*.po (Sphinx gettext + sphinx-intl,
# https://www.sphinx-doc.org/en/master/usage/advanced/intl.html). Each language
# is built separately, with `-D language=de`, into its own directory below
# /docs/: see build.py, which also holds the list of languages.
import datetime
import os
import sys
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from wagtail_api_forms.contact import parse_contact  # noqa: E402


# -- Project information -----------------------------------------------------

project = "Form Builder"
author = "Thomas Breitner"
copyright = f"{datetime.date.today().year}, {author}"


# -- This instance -----------------------------------------------------------

# The documentation is built on each instance (scripts/deploy.sh), with its
# .env, like the settings (wagtail_api_forms/settings/base.py). From it: whom to
# ask for access and with questions, `{{ contact }}` in the pages (see setup()).
environ.Env.read_env(BASE_DIR / ".env")
CONTACT = parse_contact(os.environ.get("FORMBUILDER_CONTACT_EMAIL", ""))
# Without one, in the language being built; only used after a colon, so that
# the German case fits
CONTACT_FALLBACK = {
    "en": "the administrators of your Form Builder",
    "de": "die Administration Ihres Form Builders",
}


# -- General configuration ---------------------------------------------------

extensions = [
    "myst_parser",
    "sphinx_design",
]

templates_path = ["_templates"]

# The source language; build.py overrides it per build
language = "en"

exclude_patterns = ["_build", "_root", "locale", "Thumbs.db", ".DS_Store"]


# -- Internationalisation ----------------------------------------------------

locale_dirs = ["locale/"]
# One catalog per document (locale/de/LC_MESSAGES/forms/fields.po), not one per
# directory, so a translator sees which page a message belongs to
gettext_compact = False
# No source line numbers in the catalogs: they would change in every catalog
# after the edited line, burying the actual changes in the diff
gettext_location = False
# Screenshots per language: img/polls-results.de.png is used in the German
# build if it exists, otherwise img/polls-results.png (the Sphinx default)
figure_language_filename = "{root}.{language}{ext}"


# -- HTML output -------------------------------------------------------------

html_theme = "pydata_sphinx_theme"
html_title = "Form Builder"
html_logo = "_static/logo.svg"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_js_files = ["language-switcher.js"]

# Readers don't need the Markdown sources
html_show_sourcelink = False
html_copy_source = False

# The start page has no section navigation: it links to the sections itself
html_sidebars = {"index": []}

# The languages of the language switcher (_templates/language-switcher.html),
# in the order shown. Keep in step with LANGUAGES in build.py.
html_context = {
    "doc_languages": [("en", "English"), ("de", "Deutsch")],
}

html_theme_options = {
    "logo": {"text": "Form Builder"},
    # The three sections (Creating forms, Administration, Operations &
    # development) are the header links; never fold them into "More"
    "header_links_before_dropdown": 4,
    # One row from 960px on: the links follow the logo (the default "content"
    # gives the logo a fixed quarter of the width), and every control is one
    # of the theme's compact icon buttons (custom.css keeps the row unwrapped).
    # The search stays in the header on mobile; navbar_end moves to the drawer.
    "navbar_align": "left",
    "navbar_persistent": ["search-button"],
    "navbar_end": ["language-switcher", "theme-switcher", "tool-link"],
    "secondary_sidebar_items": ["page-toc"],
    "show_toc_level": 2,
    "footer_start": ["copyright"],
    "footer_end": [],
}

# Built for a place without a Form Builder, i.e. GitHub Pages
# (`python docs/build.py html --standalone`): no button to /admin/. `tags` is
# given to conf.py by Sphinx, with the tags of the command line (-t).
if tags.has("standalone"):  # noqa: F821
    html_theme_options["navbar_end"].remove("tool-link")


# -- MyST --------------------------------------------------------------------

# Anchors for headings up to h3, e.g. forms/structure.html#multi-step-forms.
# They are made from the English source headings, so a link to an anchor works
# in every language.
myst_heading_anchors = 3

myst_enable_extensions = [
    "attrs_inline",
    "colon_fence",
    "deflist",
    "fieldlist",
    "html_image",
    "linkify",
    "replacements",
    "smartquotes",
    "strikethrough",
    "substitution",
    "tasklist",
]

# Filled in by setup(), once the language of the build is known
myst_substitutions = {}


def _set_contact(app, config):
    """`{{ contact }}`: the contact of this instance as an email link, or the
    fallback in the language being built. `-D language=de` is applied after
    this file is read, so only config-inited knows the language. MyST keeps the
    placeholder in the extracted messages and fills it in translations, too."""
    if CONTACT:
        name = "".join(f"\\{c}" if c in "[]*_`\\<>" else c for c in CONTACT.name)
        value = f"[{name}]({CONTACT.mailto})"
    else:
        value = CONTACT_FALLBACK.get(config.language, CONTACT_FALLBACK["en"])
    config.myst_substitutions = {**config.myst_substitutions, "contact": value}


def setup(app):
    app.connect("config-inited", _set_contact)
