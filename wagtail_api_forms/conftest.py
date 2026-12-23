"""
Session fixtures for the tests of all apps: the static files and translations
as a deploy prepares them (scripts/deploy.sh). The admin pages and the error
pages need the static files manifest; some tests check German texts.
"""

import socket

import pytest


@pytest.fixture
def silent_server():
    """The port of a local server that takes connections but never answers."""
    with socket.create_server(("127.0.0.1", 0)) as server:
        yield server.getsockname()[1]


@pytest.fixture(scope="session", autouse=True)
def _collected_staticfiles(tmp_path_factory):
    """Run collectstatic once per session so tests use the same
    WhiteNoise CompressedManifestStaticFilesStorage as production.

    Our error templates (403.html / 404.html) extend _base.html, which
    pulls in {% static 'frontend/app.css' %} and friends. With the
    manifest backend, those files must be present in staticfiles.json,
    which means collectstatic must have run — and that means the npm
    bundle must have been built first. We replicate the production
    pipeline (`npm run build && python manage.py collectstatic`) instead
    of bypassing it.

    WHITENOISE_AUTOREFRESH is set to True per the WhiteNoise docs to skip
    the startup file scan and keep the session fixture fast.
    """
    from pathlib import Path

    from django.conf import settings
    from django.core.management import call_command
    from django.test import override_settings

    # Embed mode (?embed=true) additionally pulls in the iframe-resizer bundle.
    assets = Path(settings.STATICFILES_DIRS[0])
    for bundle in (
        assets / "frontend" / "app.css",
        assets / "iframeresizer" / "iframe-resizer.child.js",
    ):
        if not bundle.is_file():
            pytest.exit(
                "Test setup failed: the frontend bundle is missing.\n"
                f"  Expected file: {bundle}\n"
                "  Run `npm install && npm run build` before pytest.",
                returncode=1,
            )

    static_root = tmp_path_factory.mktemp("staticroot")
    with override_settings(
        STATIC_ROOT=str(static_root),
        WHITENOISE_AUTOREFRESH=True,
    ):
        call_command("collectstatic", "--noinput", "--clear", verbosity=0)
        yield


@pytest.fixture(scope="session", autouse=True)
def _compiled_translations():
    """Compile the translations, as scripts/deploy.sh does: the .mo files are
    not in the repository, and some tests check German texts."""
    from pathlib import Path

    from django.core.management import call_command
    from django.utils.translation.reloader import translation_file_changed

    call_command(
        "compilemessages",
        ignore_patterns=[".venv/*", "node_modules/*", "assets/*", "_run/*", "staticfiles/*", "docs/*"],
        verbosity=0,
    )
    # Catalogs loaded before compiling would stay cached
    translation_file_changed(sender=None, file_path=Path("django.mo"))
