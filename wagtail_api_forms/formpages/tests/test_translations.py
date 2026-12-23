"""
Texts in the language of the visitor or the editor: the captcha of a form page,
and the labels of the admin, which the German documentation quotes.
"""

import pytest

from django.utils import translation

from wagtail_api_forms.formpages.forms import CustomFormBuilder
from wagtail_api_forms.formpages.models import (
    SUBMISSION_LIMIT_MESSAGE,
    FormPage,
    UserFormField,
)
from wagtail_api_forms.home.models import BrandingSettings, ContainerPage


def captcha_label(form_page, language):
    form_page.use_captcha = True
    with translation.override(language):
        form_class = form_page.get_form_class()
        return str(form_class.base_fields[CustomFormBuilder.CAPTCHA_FIELD_NAME].label)


@pytest.mark.parametrize(
    "language, label",
    [
        ("en", "Captcha. Add one to each digit. 9 becomes 0."),
        ("de", "Captcha: Zählen Sie zu jeder Ziffer eins dazu. Aus 9 wird 0."),
    ],
)
def test_captcha_label_in_the_language_of_the_form_page(form_page, language, label):
    assert captcha_label(form_page, language) == label


def test_captcha_label_follows_the_language_of_each_request(form_page):
    """The form class is built per request: a German request after an English
    one gets the German label."""
    assert captcha_label(form_page, "en").startswith("Captcha. Add one")
    assert captcha_label(form_page, "de").startswith("Captcha: Zählen Sie")


@pytest.mark.parametrize(
    "model, field, english, german",
    [
        (FormPage, "intro", "Intro text", "Einleitungstext"),
        (FormPage, "outro", "Outro text", "Schlusstext"),
        (FormPage, "thank_you_text", "Thank you text", "Danke-Text"),
        (FormPage, "show_results", "Show poll results after submitting", "Umfrage-Ergebnisse nach dem Absenden zeigen"),
        (FormPage, "use_captcha", "Use captcha", "Captcha verwenden"),
        (UserFormField, "field_type", "field type", "Feldtyp"),
        (UserFormField, "heading", "Heading", "Überschrift"),
        (UserFormField, "css_classes", "CSS class names", "CSS-Klassen"),
        (UserFormField, "placeholder", "Placeholder", "Platzhalter"),
    ],
)
def test_admin_labels_are_translated(model, field, english, german):
    verbose_name = model._meta.get_field(field).verbose_name
    with translation.override("en"):
        assert str(verbose_name) == english
    with translation.override("de"):
        assert str(verbose_name) == german


def test_page_types_are_translated():
    with translation.override("de"):
        assert str(FormPage._meta.verbose_name) == "Formularseite"
        assert str(ContainerPage._meta.verbose_name) == "Container-Seite"


def test_privacy_notice_help_text_says_where_the_notice_is():
    """The notice is rendered below the submit button (privacy_notice.html)."""
    help_text = BrandingSettings._meta.get_field("privacy_notice_en").help_text
    with translation.override("en"):
        assert "below the submit button" in str(help_text)
    with translation.override("de"):
        assert "unter dem Absende-Button" in str(help_text)


def test_branding_settings_keep_one_per_locale():
    """The Meta class for the verbose name keeps TranslatableMixin's constraint."""
    assert ("translation_key", "locale") in BrandingSettings._meta.unique_together


def test_submission_limit_message_is_translated():
    with translation.override("de"):
        assert "zu viele Einsendungen aus Ihrem Netz" in str(SUBMISSION_LIMIT_MESSAGE)
