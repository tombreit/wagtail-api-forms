"""
The catalogs of the documentation (docs/locale) must be valid gettext files.

Sphinx reads a broken one without a warning, even in a strict build, and shows
garbled text; the deploy leaves them to Sphinx (scripts/deploy.sh), so that a
broken one cannot stop it. This is where a broken one is caught: msgfmt, with
the check compilemessages runs on the Django catalogs.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

from django.conf import settings


CATALOGS = sorted((Path(settings.BASE_DIR) / "docs" / "locale").rglob("*.po"))


def test_there_are_catalogs():
    assert CATALOGS


@pytest.mark.skipif(shutil.which("msgfmt") is None, reason="gettext is not installed")
@pytest.mark.parametrize("po", CATALOGS, ids=lambda po: po.relative_to(settings.BASE_DIR).as_posix())
def test_docs_catalog_is_valid(po):
    result = subprocess.run(
        ["msgfmt", "--check-format", "--output-file=/dev/null", str(po)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
