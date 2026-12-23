"""
Content Security Policy tests.

Form pages are embedded on third party sites via iframe. The browser only
renders the iframe if the form page's CSP `frame-ancestors` lists the
embedding site (FORMBUILDER_CSP_FRAME_ANCESTORS); without a CSP it falls back
to `X-Frame-Options: DENY`. Every other response, the admins included, must
only be frameable by ourselves.
"""

import pytest

from django.conf import settings
from django.utils.csp import CSP


def directive(resp, name):
    policy = resp.headers["Content-Security-Policy"]
    directives = [d.strip() for d in policy.split(";")]
    return next(d for d in directives if d.startswith(f"{name} "))


def frame_ancestors(resp):
    return directive(resp, "frame-ancestors")


@pytest.mark.django_db
@pytest.mark.parametrize(
    "path", ["/api/formsubmission/v2/", "/admin/", "/django-admin/"]
)
def test_non_form_responses_are_only_frameable_by_self(client, path):
    resp = client.get(path)

    assert "default-src 'self'" in resp.headers["Content-Security-Policy"]
    assert frame_ancestors(resp) == "frame-ancestors 'self'"


@pytest.mark.django_db
def test_form_page_is_frameable_by_third_party_sites(client, form_url, monkeypatch):
    # FormPage.serve's csp_override holds a reference to this dict, so pinning
    # a host here keeps the test independent of FORMBUILDER_CSP_FRAME_ANCESTORS.
    monkeypatch.setitem(
        settings.FORMBUILDER_FORMPAGE_CSP,
        "frame-ancestors",
        [CSP.SELF, "https://embedder.example.org"],
    )

    # Without ?embed=true: the policy applies to every FormPage response.
    resp = client.get(form_url)

    assert resp.status_code == 200
    assert frame_ancestors(resp) == (
        "frame-ancestors 'self' https://embedder.example.org"
    )


@pytest.mark.django_db
@pytest.mark.parametrize("query", ["", "?embed=true"])
def test_form_page_runs_only_script_files_of_the_site(client, form_url, query):
    resp = client.get(f"{form_url}{query}")

    assert resp.status_code == 200
    assert directive(resp, "script-src") == "script-src 'self'"
