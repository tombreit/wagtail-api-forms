"""
Security tests for AttachmentDownloadView.

The view layers three gates:

1. AV scan: when FORMBUILDER_USE_ANTIVIR_SERVICE is on, an attachment
   whose av_passed flag is still False MUST NOT be served — even to an
   editor of the form or a whitelisted IP.
2. Permission: who may see the submissions of a form may fetch its AV-passed
   files; files without a submission are for superusers.
3. IP whitelist: a request from a whitelisted IP may fetch an AV-passed
   file without authentication (used by an internal puller).

These tests exercise can_access_file directly (so we don't depend on the
private-storage URL plumbing) and add one end-to-end HTTP test for the
anonymous-deny case.
"""

import pytest

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory
from django.utils import timezone, translation

from wagtail_api_forms.formpages.models import Attachment
from wagtail_api_forms.formpages.views import AttachmentDownloadView


def _private_file(user=None, ip="9.9.9.9"):
    """Build the duck-typed object the view's can_access_file expects."""
    rf = RequestFactory()
    req = rf.get("/attachments/dummy")
    req.user = user if user is not None else AnonymousUser()
    req.META["REMOTE_ADDR"] = ip
    pf = type("PrivateFile", (), {"request": req})()
    return pf


def _view_for(attachment):
    view = AttachmentDownloadView()
    view.object = attachment
    return view


# ----- AV gate ---------------------------------------------------------------


@pytest.mark.django_db
def test_unscanned_attachment_denied_to_editor_of_the_form(
    form_editor, unscanned_attachment, settings
):
    """av_passed=False blocks even an editor of the form when AV is on."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    view = _view_for(unscanned_attachment)

    with pytest.raises(PermissionDenied, match="not been checked for viruses yet"):
        view.can_access_file(_private_file(user=form_editor))


@pytest.mark.django_db
def test_unscanned_attachment_denied_to_whitelisted_ip(
    unscanned_attachment, settings
):
    """An IP whitelist must not override the AV gate."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = ["10.0.0.7"]
    view = _view_for(unscanned_attachment)

    with pytest.raises(PermissionDenied, match="not been checked for viruses yet"):
        view.can_access_file(_private_file(ip="10.0.0.7"))


@pytest.mark.parametrize(
    "av_reason, message",
    [
        ("scan_error: Connection refused", "could not be completed"),
        ("{'stream': ('FOUND', 'Eicar-Signature')}", "did not pass the virus check"),
    ],
)
@pytest.mark.django_db
def test_denial_says_why_the_scan_did_not_pass(
    form_editor, unscanned_attachment, settings, av_reason, message
):
    """A failed scan (retried by huey) and a found virus get their own message,
    distinct from a scan that has not run yet."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    Attachment.objects.filter(pk=unscanned_attachment.pk).update(
        av_scanned_at=timezone.now(), av_passed=False, av_reason=av_reason
    )
    unscanned_attachment.refresh_from_db()
    view = _view_for(unscanned_attachment)

    with pytest.raises(PermissionDenied, match=message):
        view.can_access_file(_private_file(user=form_editor))


@pytest.mark.django_db
def test_av_disabled_bypasses_scan_gate(form_editor, unscanned_attachment, settings):
    """With AV disabled, av_passed is ignored — the permission is enough."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = False
    view = _view_for(unscanned_attachment)

    assert view.can_access_file(_private_file(user=form_editor)) is True


# ----- Permission / IP gates -------------------------------------------------


@pytest.mark.django_db
def test_anonymous_request_denied_when_not_whitelisted(
    clean_attachment, settings
):
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = []
    view = _view_for(clean_attachment)

    with pytest.raises(PermissionDenied):
        view.can_access_file(_private_file(ip="9.9.9.9"))


@pytest.mark.parametrize("av_reason", [None, "{'stream': ('FOUND', 'Eicar-Signature')}"])
@pytest.mark.django_db
def test_anonymous_request_learns_nothing_about_the_scan(
    unscanned_attachment, settings, av_reason
):
    """Who may not have the file gets the same answer for any scan status."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = []
    if av_reason:
        Attachment.objects.filter(pk=unscanned_attachment.pk).update(
            av_scanned_at=timezone.now(), av_passed=False, av_reason=av_reason
        )
        unscanned_attachment.refresh_from_db()
    view = _view_for(unscanned_attachment)

    with pytest.raises(PermissionDenied, match="^Permission denied.$"):
        view.can_access_file(_private_file(ip="9.9.9.9"))


@pytest.mark.django_db
def test_editor_of_the_form_can_access_clean_attachment(
    form_editor, clean_attachment, settings
):
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    view = _view_for(clean_attachment)

    assert view.can_access_file(_private_file(user=form_editor)) is True


@pytest.mark.parametrize("scanned", [True, False])
@pytest.mark.django_db
def test_editor_of_another_form_gets_the_answer_of_a_visitor(
    form_editor, clean_attachment, other_form_submission, settings, scanned
):
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    Attachment.objects.filter(pk=clean_attachment.pk).update(
        form_submission=other_form_submission, av_passed=scanned
    )
    clean_attachment.refresh_from_db()
    view = _view_for(clean_attachment)

    with pytest.raises(PermissionDenied, match="^Permission denied.$"):
        view.can_access_file(_private_file(user=form_editor))


@pytest.mark.django_db
def test_attachment_without_submission_is_for_superusers(
    form_editor, superuser, clean_attachment, form_submission, settings
):
    """The submission was deleted, its files stay."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    form_submission.delete()
    clean_attachment.refresh_from_db()
    view = _view_for(clean_attachment)

    assert view.can_access_file(_private_file(user=superuser)) is True
    with pytest.raises(PermissionDenied, match="^Permission denied.$"):
        view.can_access_file(_private_file(user=form_editor))


@pytest.mark.django_db
def test_whitelisted_ip_can_access_clean_attachment(clean_attachment, settings):
    """A puller from a whitelisted IP needs no session."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = ["10.0.0.7"]
    view = _view_for(clean_attachment)

    assert view.can_access_file(_private_file(ip="10.0.0.7")) is True


@pytest.mark.parametrize(
    "connection, status_code", [("10.0.0.7", 200), ("10.0.0.8", 403)]
)
@pytest.mark.parametrize("header", ["X-Forwarded-For", "X-Real-IP", "Forwarded-For"])
@pytest.mark.parametrize("address_in_header", ["10.0.0.7", "10.0.0.8"])
@pytest.mark.django_db
def test_allowed_address_is_the_address_of_the_connection(
    client, clean_attachment, settings, connection, status_code, header, address_in_header
):
    """The same answer with any address in a header."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = ["10.0.0.7"]

    response = client.get(
        f"/attachments/{clean_attachment.file.name}",
        headers={header: address_in_header},
        REMOTE_ADDR=connection,
    )

    assert response.status_code == status_code


# ----- HTTP-level smoke test -------------------------------------------------


@pytest.mark.django_db
def test_anonymous_http_get_returns_403(client, clean_attachment, settings):
    """End-to-end: hitting the attachment URL from a non-whitelisted IP
    without auth is rejected with 403 (PermissionDenied)."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = []

    resp = client.get(
        f"/attachments/{clean_attachment.file.name}", REMOTE_ADDR="9.9.9.9"
    )
    assert resp.status_code == 403


@pytest.mark.parametrize(
    "user, status_code", [("form_editor", 200), ("api_user", 403), ("superuser", 200)]
)
@pytest.mark.django_db
def test_http_get_of_signed_in_users(
    request, client, clean_attachment, settings, user, status_code
):
    """api_user has no permission for any page."""
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = []
    client.force_login(
        request.getfixturevalue(user),
        backend="django.contrib.auth.backends.ModelBackend",
    )

    resp = client.get(f"/attachments/{clean_attachment.file.name}")

    assert resp.status_code == status_code


@pytest.mark.django_db
def test_pending_scan_message_in_german(form_editor, unscanned_attachment, settings):
    settings.FORMBUILDER_USE_ANTIVIR_SERVICE = True
    view = _view_for(unscanned_attachment)

    with translation.override("de"), pytest.raises(
        PermissionDenied, match="noch nicht auf Viren geprüft"
    ):
        view.can_access_file(_private_file(user=form_editor))
