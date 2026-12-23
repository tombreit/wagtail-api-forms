"""
The API for submissions is switched on and off in the admin (Settings → API
settings), for all forms and tokens. Tokens and token forms are kept.

The site redirects unknown addresses to the visitor's language (/en/...), where
they are not found. The API does the same while it is switched off, so the
requests here follow redirects.
"""

import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.urls import reverse

from wagtail_api_forms.formpages.models import ApiSettings, TokenForm


API_URL = "/api/formsubmission/v2/"
MODEL_BACKEND = "django.contrib.auth.backends.ModelBackend"


def edit_url():
    return reverse(
        "wagtailsettings:edit", args=["formpages", "apisettings", ApiSettings.load().pk]
    )


# ----- The API ---------------------------------------------------------------


@pytest.mark.django_db
@pytest.mark.parametrize("method", ["get", "head", "options", "post", "put", "delete"])
def test_api_is_off_by_default(token_api_client, token_form, form_submission, method):
    response = getattr(token_api_client, method)(API_URL, follow=True)

    assert response.status_code == 404
    assert "user@example.org" not in response.content.decode()


@pytest.mark.django_db
def test_switched_on_api_lists_submissions(
    api_enabled, token_api_client, token_form, form_submission
):
    response = token_api_client.get(API_URL)

    assert response.status_code == 200
    assert response.json()["count"] == 1


@pytest.mark.django_db
def test_switched_off_api_is_not_found_for_a_signed_in_superuser(
    client, superuser, token_form, form_submission
):
    client.force_login(superuser, backend=MODEL_BACKEND)

    assert client.get(API_URL, follow=True).status_code == 404


@pytest.mark.django_db
def test_switched_off_api_answers_like_an_unknown_address(client, anonymous_api_client):
    # Also without a token, or with a wrong one
    unknown = client.get("/api/unknown/", follow=True)
    anonymous_api_client.credentials(HTTP_AUTHORIZATION="Token unknown")

    for api_client in (client, anonymous_api_client):
        response = api_client.get(API_URL, follow=True)
        assert response.status_code == unknown.status_code == 404
        assert response.redirect_chain == [(f"/en{API_URL}", 302)]
        assert unknown.redirect_chain == [("/en/api/unknown/", 302)]
        assert response.content == unknown.content


# ----- The setting in the admin ----------------------------------------------


@pytest.mark.django_db
def test_superuser_switches_the_api_on_and_off(
    client, superuser, token_api_client, token_form, form_submission
):
    client.force_login(superuser, backend=MODEL_BACKEND)

    client.post(edit_url(), {"enabled": "on"})
    assert token_api_client.get(API_URL).json()["count"] == 1

    # An unchecked checkbox is not submitted
    client.post(edit_url(), {})
    assert token_api_client.get(API_URL, follow=True).status_code == 404
    assert TokenForm.objects.filter(pk=token_form.pk).exists()


@pytest.mark.django_db
def test_setting_is_in_the_settings_menu_in_german(client, superuser):
    client.force_login(superuser, backend=MODEL_BACKEND)

    dashboard = client.get("/admin/", HTTP_ACCEPT_LANGUAGE="de").content.decode()
    form = client.get(edit_url(), HTTP_ACCEPT_LANGUAGE="de").content.decode()

    assert "API-Einstellungen" in dashboard
    assert "API einschalten" in form


@pytest.mark.django_db
def test_setting_needs_its_permission(client):
    """Editors enter the admin, but neither see nor change the setting."""
    group = Group.objects.create(name="Forms of an area")
    group.permissions.add(
        Permission.objects.get(content_type__app_label="wagtailadmin", codename="access_admin")
    )
    editor = get_user_model().objects.create_user(username="editor", password="pw")
    editor.groups.add(group)
    client.force_login(editor, backend=MODEL_BACKEND)

    dashboard = client.get("/admin/", HTTP_ACCEPT_LANGUAGE="en")
    response = client.post(edit_url(), {"enabled": "on"})

    assert dashboard.status_code == 200
    assert "API settings" not in dashboard.content.decode()
    assert response.status_code == 302
    assert not ApiSettings.load().enabled
