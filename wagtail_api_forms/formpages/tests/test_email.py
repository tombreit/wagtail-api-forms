"""
The email of a submission: the submission is stored first, and the visitor gets
the thank-you page whether or not the email can be sent.
"""

import smtplib
import socket
import time

import pytest
from django.conf import settings as django_settings
from django.core import mail
from django.core.mail.backends.locmem import EmailBackend as LocmemBackend

from wagtail_api_forms.formpages.models import CustomFormSubmission, UserFormField


SMTP_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
ANSWER = "Ada Lovelace"


class InboxRefusedBackend(LocmemBackend):
    """A mail server that knows all addresses but inbox@example.org."""

    def send_messages(self, messages):
        for message in messages:
            if "inbox@example.org" in message.to:
                raise smtplib.SMTPRecipientsRefused(
                    {"inbox@example.org": (550, b"User unknown")}
                )
        return super().send_messages(messages)


@pytest.fixture
def emailed_form(form_page):
    form_page.to_address = "inbox@example.org"
    form_page.save()
    UserFormField.objects.create(
        page=form_page, sort_order=0, label="Name", field_type="singleline"
    )
    return form_page


@pytest.fixture
def admins(settings):
    settings.ADMINS = ["admin@example.org"]


def assert_stored_with_thank_you_page(response, form_url):
    assert response.redirect_chain == [(f"{form_url}thank-you/", 302)]
    assert response.status_code == 200
    assert CustomFormSubmission.objects.get().form_data == {"name": ANSWER}


def test_waiting_time_for_the_mail_server_is_limited():
    assert django_settings.EMAIL_TIMEOUT == 10


@pytest.mark.django_db
def test_submission_without_a_mail_server(
    client, emailed_form, form_url, admins, settings, caplog
):
    with socket.create_server(("127.0.0.1", 0)) as server:
        closed_port = server.getsockname()[1]
    settings.EMAIL_BACKEND = SMTP_BACKEND
    settings.EMAIL_HOST, settings.EMAIL_PORT = "127.0.0.1", closed_port

    response = client.post(form_url, {"name": ANSWER}, follow=True)

    assert_stored_with_thank_you_page(response, form_url)
    submission = CustomFormSubmission.objects.get()
    assert f"The email for submission {submission.pk}" in caplog.text
    assert ANSWER not in caplog.text


@pytest.mark.django_db
def test_submission_without_an_answer_of_the_mail_server(
    client, emailed_form, form_url, admins, settings, caplog, silent_server
):
    settings.EMAIL_BACKEND = SMTP_BACKEND
    settings.EMAIL_HOST, settings.EMAIL_PORT = "127.0.0.1", silent_server
    settings.EMAIL_TIMEOUT = 0.5

    start = time.monotonic()
    response = client.post(form_url, {"name": ANSWER}, follow=True)

    # Once, not again for an email to the admins
    assert time.monotonic() - start < 5
    assert_stored_with_thank_you_page(response, form_url)
    assert "could not be sent" in caplog.text


@pytest.mark.django_db
def test_admins_are_told_about_a_refused_address(
    client, emailed_form, form_url, admins, settings, mailoutbox
):
    settings.EMAIL_BACKEND = f"{__name__}.InboxRefusedBackend"

    response = client.post(form_url, {"name": ANSWER}, follow=True)

    assert_stored_with_thank_you_page(response, form_url)
    (message,) = mail.outbox
    assert message.to == ["admin@example.org"]
    assert "inbox@example.org" in message.body
    assert emailed_form.title in message.body
    assert ANSWER not in message.body


@pytest.mark.django_db
def test_invalid_address_is_reported_like_a_refused_one(
    client, emailed_form, form_url, admins, monkeypatch, mailoutbox
):
    def send_mail(self, form):
        raise ValueError("Invalid address 'inbox'")

    monkeypatch.setattr(type(emailed_form), "send_mail", send_mail)

    response = client.post(form_url, {"name": ANSWER}, follow=True)

    assert_stored_with_thank_you_page(response, form_url)
    assert [message.to for message in mail.outbox] == [["admin@example.org"]]
