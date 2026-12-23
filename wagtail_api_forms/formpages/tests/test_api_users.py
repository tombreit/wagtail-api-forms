"""
API users in the admin (Token Forms): shown with their name and the last 4
characters of their token, and selected by the ID of the user.
"""

import pytest

from django.urls import reverse

from wagtail.models import ModelLogEntry

from wagtail_api_forms.formpages.models import TokenForm, TokenUserProxy


@pytest.fixture
def admin_client(client, superuser):
    client.force_login(superuser, backend="django.contrib.auth.backends.ModelBackend")
    return client


def display_name(token):
    return f"{token.user} (…{token.key[-4:]})"


@pytest.mark.django_db
def test_name_of_an_api_user(api_token):
    api_user = TokenUserProxy.objects.get(user=api_token.user)

    assert str(api_user) == display_name(api_token)
    assert api_token.key not in str(api_user)


@pytest.mark.django_db
@pytest.mark.parametrize("page", ["index", "add", "edit", "delete", "history", "usage"])
def test_admin_pages_contain_the_short_form_only(
    admin_client, api_token, token_form, page
):
    args = [] if page in ("index", "add") else [token_form.pk]

    response = admin_client.get(reverse(f"tokenform:{page}", args=args))

    content = response.content.decode()
    assert response.status_code == 200
    assert api_token.key not in content
    if page in ("index", "add", "edit"):
        assert display_name(api_token) in content


@pytest.mark.django_db
def test_list_is_filtered_by_the_id_of_the_user(
    admin_client, api_token, other_api_token, token_form, other_form_page
):
    other_api_user = TokenUserProxy.objects.get(user=other_api_token.user)
    TokenForm.objects.create(form=other_form_page, api_user=other_api_user)

    response = admin_client.get(
        reverse("tokenform:index"), {"api_user": api_token.user.pk}
    )

    assert list(response.context["object_list"]) == [token_form]
    assert api_token.key not in response.content.decode()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "search_term, form_titles",
    [("contact", ["Contact"]), ("other-api", ["Other"]), ("unknown", [])],
)
def test_list_is_searched_by_form_title_and_user_name(
    admin_client, other_api_token, token_form, other_form_page, search_term, form_titles
):
    other_api_user = TokenUserProxy.objects.get(user=other_api_token.user)
    TokenForm.objects.create(form=other_form_page, api_user=other_api_user)

    response = admin_client.get(reverse("tokenform:index"), {"q": search_term})

    found = [entry.form.title for entry in response.context["object_list"]]
    assert found == form_titles


@pytest.mark.django_db
def test_token_is_allowed_for_a_form_in_the_admin(
    admin_client, api_enabled, api_token, token_api_client, form_page, form_submission
):
    admin_client.post(
        reverse("tokenform:add"), {"form": form_page.pk, "api_user": api_token.user.pk}
    )

    token_form = TokenForm.objects.get()
    assert (token_form.form, token_form.api_user_id) == (form_page, api_token.key)
    assert token_api_client.get("/api/formsubmission/v2/").json()["count"] == 1
    log_entry = ModelLogEntry.objects.get(content_type__model="tokenform")
    assert api_token.key not in log_entry.label


@pytest.mark.django_db
def test_edit_form_has_the_api_user_selected(admin_client, api_token, token_form):
    response = admin_client.get(reverse("tokenform:edit", args=[token_form.pk]))

    selected = f'<option value="{api_token.user.pk}" selected>{display_name(api_token)}</option>'
    assert selected in response.content.decode()


@pytest.mark.django_db
def test_other_form_keeps_the_api_user(
    admin_client, api_token, token_form, other_form_page
):
    admin_client.post(
        reverse("tokenform:edit", args=[token_form.pk]),
        {"form": other_form_page.pk, "api_user": api_token.user.pk},
    )

    token_form.refresh_from_db()
    assert token_form.form == other_form_page
    assert token_form.api_user_id == api_token.key
