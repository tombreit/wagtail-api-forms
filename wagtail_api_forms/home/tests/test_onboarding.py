"""
Whom new users ask for access (FORMBUILDER_CONTACT_EMAIL): on the sign-in
page, which also has to explain a failed sign-in without access, and on the
dashboard of users without an area.
"""

import pytest

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ImproperlyConfigured
from django.utils import translation

from wagtail.models import GroupPagePermission, Page, PageViewRestriction

from wagtail_api_forms.contact import Contact, parse_contact
from wagtail_api_forms.users.forms import EmailOrUsernameLoginForm, FormBuilderLoginForm


User = get_user_model()

IT = Contact(name="IT-Service", email="it@example.org")


# ----- FORMBUILDER_CONTACT_EMAIL ---------------------------------------------


@pytest.mark.parametrize(
    "value, contact",
    [
        ("IT-Service <it@example.org>", IT),
        ("it@example.org", Contact(name="it@example.org", email="it@example.org")),
        ("  ", None),
        ("", None),
        (None, None),
    ],
)
def test_parse_contact(value, contact):
    assert parse_contact(value) == contact


@pytest.mark.parametrize("value", ["IT-Service", "it@", "IT <not an address>"])
def test_parse_contact_rejects_what_is_no_address(value):
    with pytest.raises(ImproperlyConfigured, match="FORMBUILDER_CONTACT_EMAIL"):
        parse_contact(value)


# ----- Sign-in page ----------------------------------------------------------


@pytest.mark.django_db
def test_sign_in_page_names_the_contact(client, settings):
    settings.FORMBUILDER_CONTACT = IT

    html = client.get("/admin/login/", HTTP_ACCEPT_LANGUAGE="en").content.decode()

    assert "No access yet?" in html
    assert '<a href="mailto:it@example.org">IT-Service</a>' in html


@pytest.mark.django_db
def test_sign_in_page_without_contact(client, settings):
    settings.FORMBUILDER_CONTACT = None

    html = client.get("/admin/login/", HTTP_ACCEPT_LANGUAGE="en").content.decode()

    assert "Please contact the administrators of the Form Builder." in html
    assert "mailto:" not in html


@pytest.mark.django_db
def test_sign_in_page_in_german(client, settings):
    settings.FORMBUILDER_CONTACT = IT

    html = client.get("/admin/login/", HTTP_ACCEPT_LANGUAGE="de").content.decode()

    assert "Im Form Builder anmelden" in html
    assert "Noch kein Zugang?" in html
    assert 'Kontakt: <a href="mailto:it@example.org">IT-Service</a>' in html


@pytest.mark.parametrize(
    "form, en, de",
    [
        # Without a user directory: Wagtail's wording, with the user name field
        (FormBuilderLoginForm, "Your username and password didn't match, or",
         "Ihr Benutzername und Passwort stimmen nicht überein, oder"),
        (EmailOrUsernameLoginForm, "Your email/username and password didn't match, or",
         "E-Mail/Benutzername und Passwort stimmen nicht überein, oder"),
    ],
)
def test_failed_sign_in_mentions_missing_access(form, en, de):
    """Wrong password and no access yet fail the same way (no account, or no
    directory group: AUTH_LDAP_REQUIRE_GROUP), and are deliberately not told
    apart."""
    with translation.override("en"):
        message = form().get_invalid_login_error().messages[0]
    assert en in message
    assert "or you have no access to the Form Builder yet" in message

    with translation.override("de"):
        message = form().get_invalid_login_error().messages[0]
    assert de in message
    assert "oder Sie haben noch keinen Zugang zum Form Builder" in message


@pytest.mark.parametrize(
    "login_form",
    ["wagtail_api_forms.users.forms.FormBuilderLoginForm",
     "wagtail_api_forms.users.forms.EmailOrUsernameLoginForm"],
)
@pytest.mark.django_db
def test_sign_in_form_in_german_with_and_without_directory(client, settings, login_form):
    settings.WAGTAILADMIN_USER_LOGIN_FORM = login_form

    html = client.get("/admin/login/", HTTP_ACCEPT_LANGUAGE="de").content.decode()

    assert ">Passwort<" in html.replace("\n", "").replace(" ", "")


@pytest.mark.parametrize("language", ["en", "de"])
@pytest.mark.django_db
def test_frontend_sign_in_leads_to_the_sign_in_page(client, language):
    response = client.get(f"/{language}/_util/login/")

    assert response.status_code == 302
    assert response.url == "/admin/login/"


@pytest.mark.django_db
def test_frontend_sign_in_keeps_the_page_to_return_to(client):
    response = client.get("/en/_util/login/?next=/en/it/workshop/")

    assert response.url == "/admin/login/?next=/en/it/workshop/"


@pytest.mark.django_db
def test_signing_in_happens_on_the_sign_in_page_only(client):
    User.objects.create_user(username="editor", password="pw")

    response = client.post("/en/_util/login/", {"username": "editor", "password": "pw"})

    assert response.status_code == 302
    assert response.url == "/admin/login/"
    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_restricted_page_leads_to_the_sign_in_page(client):
    PageViewRestriction.objects.create(
        page=Page.objects.get(depth=2), restriction_type=PageViewRestriction.LOGIN
    )

    # Not page.url: it depends on Wagtail's cached site root paths, which
    # outlast the tests before this one
    response = client.get("/en/")

    assert response.status_code == 302
    assert response.url == "/admin/login/?next=/en/"


# ----- Dashboard without an area ---------------------------------------------


def admin_user(username, *groups):
    """A user who may enter the admin, like a member of a mirrored directory group."""
    access = Group.objects.create(name=f"{username}-access")
    access.permissions.add(
        Permission.objects.get(content_type__app_label="wagtailadmin", codename="access_admin")
    )
    user = User.objects.create_user(username=username, password="pw")
    user.groups.add(access, *groups)
    return user


def dashboard(client, user):
    # Not through the LDAP backend, which would look up permissions in the directory
    client.force_login(user, backend="django.contrib.auth.backends.ModelBackend")
    return client.get("/admin/", HTTP_ACCEPT_LANGUAGE="en").content.decode()


@pytest.mark.django_db
def test_dashboard_without_area_names_the_contact(client, settings):
    settings.FORMBUILDER_CONTACT = IT

    html = dashboard(client, admin_user("newcomer"))

    assert 'id="formbuilder-no-area-section"' in html
    assert '<a href="mailto:it@example.org">IT-Service</a>' in html


@pytest.mark.django_db
def test_dashboard_with_an_area_has_no_hint(client):
    area = Group.objects.create(name="PublicLaw")
    GroupPagePermission.objects.create(
        group=area,
        page=Page.objects.get(depth=1),
        permission=Permission.objects.get(content_type__app_label="wagtailcore", codename="change_page"),
    )

    html = dashboard(client, admin_user("editor", area))

    assert "formbuilder-no-area" not in html


@pytest.mark.django_db
def test_dashboard_of_superuser_has_no_hint(client):
    user = User.objects.create_superuser(username="root", email="r@example.org", password="pw")

    assert "formbuilder-no-area" not in dashboard(client, user)
