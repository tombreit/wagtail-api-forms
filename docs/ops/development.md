# Development

## Tests

The test suite uses `pytest` and `pytest-django`:

```bash
pip install -r requirements-dev.txt
pytest
```

The configuration is in `pytest.ini`; the tests live next to the code they cover (e.g. `wagtail_api_forms/formpages/tests/`).

## Static assets

```bash
npm install && npm run build
```

## Translations of the app

```bash
./manage.py makemessages --locale de --no-location --no-obsolete --ignore=assets/* --ignore=node_modules/* --ignore=staticfiles/* --ignore=.venv/* --ignore=docs/*
./manage.py compilemessages --ignore=assets/* --ignore=node_modules/* --ignore=staticfiles/* --ignore=.venv/* --ignore=docs/*
```

## Documentation

The documentation is built with [Sphinx](https://www.sphinx-doc.org/), [MyST](https://myst-parser.readthedocs.io/) (Markdown) and the [PyData theme](https://pydata-sphinx-theme.readthedocs.io/). It is bilingual, the standard way of Sphinx ([Internationalization](https://www.sphinx-doc.org/en/master/usage/advanced/intl.html)):

- The Markdown sources in `docs/` are **English**.
- The German translation is one gettext catalog for all pages: `docs/locale/de/LC_MESSAGES/sphinx.po`. It also holds the texts of the header (`docs/_templates/`).
- Each language is built on its own into `_run/docs/html/<language>/`. Untranslated texts appear in English: the pages of this section are not translated, and `update-po` leaves them out of the catalog, except for its start page (`ENGLISH_ONLY` in `docs/build.py`).
- `/docs/` sends visitors to the language of their browser, or to the one they chose in the language switcher.

`docs/build.py` only runs these standard tools: Sphinx's gettext builder, `sphinx-intl`, and one Sphinx build per language. It adds the steps around them that Sphinx leaves to a project: a directory per language, the redirects, and swapping in a new build only when it has succeeded. See its docstring.

### Build

```bash
python docs/build.py html      # or: make --directory docs html
```

Warnings fail the build, e.g. a broken link or a translation whose links differ from the original.

`python docs/build.py html --standalone` builds the documentation for a place without a Form Builder next to it: the public documentation of the project on GitHub Pages (`.github/workflows/docs.yml`, on every push to `main` that changes it). It leaves out the button **Open the Form Builder** and the texts about it, with the Sphinx tag `standalone`: in the pages, `:::{only} not standalone`. Without a `.env`, the contact for access is "the administrators of your Form Builder".

### Translate

1. Change the English Markdown.
2. Update the catalog: `python docs/build.py update-po`. New texts get an empty translation; changed texts are marked *fuzzy*, with the old translation as a suggestion.
3. Translate in `docs/locale/de/LC_MESSAGES/sphinx.po`, with a PO editor such as [Poedit](https://poedit.net/) or a text editor. Check every *fuzzy* entry and remove its `#, fuzzy` mark: fuzzy entries are not used.
4. `python docs/build.py stat` shows what is left, then build.

Good to know:

- A translation (`msgstr`) is Markdown, like the original: keep links, `**bold**` and `` `code` `` in it.
- Raw HTML is not translated: use MyST syntax, e.g. `{dropdown}` from [sphinx-design](https://sphinx-design.readthedocs.io/) instead of `<details>`.
- Code blocks are not translated.
- The anchors of headings are made from the English headings, so links to anchors work in every language.
- Screenshots: `docs/img/<name>.png`; a German version `docs/img/<name>.de.png` is used in the German build if it exists.
- A text has the same translation on every page.
- Another language: add it to `LANGUAGES` in `docs/build.py` and to `html_context["doc_languages"]` in `docs/conf.py`.
