"""
Shared fixtures for the formpages test suite.

These fixtures intentionally keep the Wagtail page tree minimal: just enough
HomePage / ContainerPage / FormPage to exercise auth and scoping. Anything
that would otherwise reach into Huey or ClamAV is stubbed so tests stay
hermetic and fast.
"""

import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import translation

from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from wagtail.models import GroupPagePermission, Page, Site

from wagtail_api_forms.formpages.models import (
    ApiSettings,
    Attachment,
    CustomFormSubmission,
    FormPage,
    TokenForm,
    TokenUserProxy,
)
from wagtail_api_forms.home.models import ContainerPage, HomePage


User = get_user_model()


# ----- Hermetic boundaries ---------------------------------------------------


@pytest.fixture(autouse=True)
def _disable_av_task(monkeypatch):
    """Stop Attachment.save() from enqueueing a real virus scan.

    Attachment.save() does a local `from .tasks import schedule_virusscan`,
    so we patch the attribute on the tasks module — that's what the local
    import resolves to at call time.
    """
    monkeypatch.setattr(
        "wagtail_api_forms.formpages.tasks.schedule_virusscan",
        lambda *args, **kwargs: None,
    )


# ----- Users / tokens --------------------------------------------------------


@pytest.fixture
def api_user(db):
    return User.objects.create_user(username="api-user", password="pw")


@pytest.fixture
def api_token(api_user):
    return Token.objects.create(user=api_user)


@pytest.fixture
def other_api_user(db):
    return User.objects.create_user(username="other-api-user", password="pw")


@pytest.fixture
def other_api_token(other_api_user):
    return Token.objects.create(user=other_api_user)


@pytest.fixture
def superuser(db):
    return User.objects.create_superuser(
        username="root", email="r@example.org", password="pw"
    )


# ----- Page tree -------------------------------------------------------------


@pytest.fixture
def container_page(db):
    """A ContainerPage under a fresh HomePage, ready to host FormPage children."""
    root = Page.objects.get(depth=1)
    home = HomePage(title="Home", slug="home-test")
    root.add_child(instance=home)
    container = ContainerPage(title="Container", slug="container")
    home.add_child(instance=container)
    return container


@pytest.fixture
def form_page(container_page):
    fp = FormPage(title="Contact", slug="contact-test")
    container_page.add_child(instance=fp)
    return fp


@pytest.fixture
def form_editor(form_page):
    """May edit form_page, and so see its submissions, but no other form."""
    group = Group.objects.create(name="Contact editors")
    GroupPagePermission.objects.create(
        group=group,
        page=form_page,
        permission=Permission.objects.get(codename="change_page"),
    )
    user = User.objects.create_user(username="form-editor", password="pw")
    user.groups.add(group)
    return user


@pytest.fixture
def form_url(form_page):
    """The form page's URL, with the page served by the default site."""
    site = Site.objects.get(is_default_site=True)
    site.root_page = form_page.get_parent().get_parent()
    site.save()
    # LANGUAGE_CODE ("en-us") is not one of LANGUAGES, pages live under /en/.
    # Without the override the URL depends on whether an earlier request in
    # the test session has already switched the active language to "en".
    with translation.override("en"):
        return form_page.url


@pytest.fixture
def other_form_page(container_page):
    fp = FormPage(title="Other", slug="other-test")
    container_page.add_child(instance=fp)
    return fp


@pytest.fixture
def token_form(api_token, form_page):
    """Bind api_user's token to form_page so the API returns its submissions."""
    proxy = TokenUserProxy.objects.get(pk=api_token.pk)
    return TokenForm.objects.create(form=form_page, api_user=proxy)


# ----- Submissions -----------------------------------------------------------


@pytest.fixture
def form_submission(form_page):
    return CustomFormSubmission.objects.create(
        page=form_page,
        form_data={"email": "user@example.org"},
        form_data_api=(
            '[{"label": "Email", "name": "email", '
            '"type": "email", "value": "user@example.org"}]'
        ),
    )


@pytest.fixture
def other_form_submission(other_form_page):
    return CustomFormSubmission.objects.create(
        page=other_form_page,
        form_data={"email": "leak@example.org"},
        form_data_api=(
            '[{"label": "Email", "name": "email", '
            '"type": "email", "value": "leak@example.org"}]'
        ),
    )


# ----- Attachments -----------------------------------------------------------


@pytest.fixture
def unscanned_attachment(form_submission):
    """Attachment that has NOT been AV-scanned yet (av_passed=False)."""
    a = Attachment(
        file=SimpleUploadedFile("unscanned.txt", b"data", content_type="text/plain"),
        form_submission=form_submission,
    )
    a.save()
    return a


@pytest.fixture
def clean_attachment(form_submission):
    """Attachment whose AV scan came back clean (av_passed=True)."""
    a = Attachment(
        file=SimpleUploadedFile("clean.txt", b"data", content_type="text/plain"),
        form_submission=form_submission,
    )
    a.save()
    Attachment.objects.filter(pk=a.pk).update(av_passed=True)
    a.refresh_from_db()
    return a


@pytest.fixture(autouse=True)
def private_storage(tmp_path, monkeypatch):
    """Store the uploads of all tests in tmp_path. The storage resolved its
    location on import, so overriding PRIVATE_STORAGE_ROOT would not redirect it."""
    storage = Attachment._meta.get_field("file").storage
    monkeypatch.setitem(storage.__dict__, "base_location", str(tmp_path))
    monkeypatch.setitem(storage.__dict__, "location", str(tmp_path))
    return tmp_path


# ----- Clients ---------------------------------------------------------------


@pytest.fixture
def api_enabled(db):
    api_settings = ApiSettings.load()
    api_settings.enabled = True
    api_settings.save()


@pytest.fixture
def anonymous_api_client():
    return APIClient()


@pytest.fixture
def token_api_client(api_token):
    c = APIClient()
    c.credentials(HTTP_AUTHORIZATION=f"Token {api_token.key}")
    return c


@pytest.fixture
def other_token_api_client(other_api_token):
    c = APIClient()
    c.credentials(HTTP_AUTHORIZATION=f"Token {other_api_token.key}")
    return c
