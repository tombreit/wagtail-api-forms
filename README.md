# wagtail-api-forms

User friendly html form builder. A customized Django Wagtail app.

Wagtail as a standalone builder for form pages or simply forms.

## Features

*Building upon the feature set of [Wagtail form builder](https://docs.wagtail.org/en/latest/reference/contrib/forms/) and customized to provide the following additional features.*

* Branding with custom Logos, Favicon, colors etc.
* Expose API endpoint for forms, authentification via token (off by default, configurable per form)
* Custom form fields:
  * Document file field
  * Image file field
  * Typeahead-Multiselect field ("select2")
  * Datetime and time fields with time picker for Firefox
  * Page break: splits a form into steps, each step is validated before moving on
* The editor shows only the attributes of a form field that apply to its field type
* After submitting, visitors are redirected to a thank-you page; optionally with poll results
  (how often each choice of the choice questions was chosen)
* Embed page content - without header, footer etc. - via `url?embed=true`. Useful for embedding only the form on third party sites.
  * iFrame autoresizing
  * Handles Content Security Policy (CSP). See `.env`.
* Multilingual
* Captcha (optional, configurable per form)
* Protect uploaded files (images and documents) via
  * filenames prefixed with an UUID
  * files could only be fetched from an authenticated request, and/or a whitelisted IP address
* Validates incoming files for:
  * maximum file size
  * file extension
  * file mime type
  * virus scan (via clamav in docker, done async via task queue `huey`)

### iFrame

Embed a form on a third party page: see the documentation, *Creating forms → Embedding a form*
(`docs/forms/embedding.md`), for the embed code and troubleshooting. The embedding site has to
be listed in `FORMBUILDER_CSP_FRAME_ANCESTORS` (see `env.template`).

*Autoresizing is provided by [iframe-resizer](https://iframe-resizer.com) by
[davidjbradshaw](https://github.com/davidjbradshaw/iframe-resizer), used under the terms of its
GPLv3 open source license.*

## Usage

### Setup

See `docs/ops/installation.md` and `docs/ops/configuration.md`.

### Tests

The test suite uses `pytest` + `pytest-django`. Install the dev dependencies and run:

```bash
pip install -r requirements-dev.in
pytest
```

Config lives in `pytest.ini`; tests live next to the code they cover (e.g. `wagtail_api_forms/formpages/tests/`).

### Hints

* Docs are served at the URL `fqdn/docs/`, in English and German: build them with `python docs/build.py html`, see `docs/ops/development.md`.
* Attachment file objects could only be fetched with an authenticated request (from whitelisted ip address or basic auth)
* Attachment file objects could only be fetched if its status is ``av_passed=True`` for which the huey task queue must be running (or when virus checking facility is disabled via `FORMBUILDER_USE_ANTIVIR_SERVICE=false` in `.env`)
