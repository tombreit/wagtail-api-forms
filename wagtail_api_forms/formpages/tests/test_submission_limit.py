"""
A form accepts a limited number of submissions from one network in a while
(FORMBUILDER_SUBMISSION_LIMIT, FORMBUILDER_SUBMISSION_LIMIT_PERIOD). The next
one gets the form back, with a message and the answers.
"""

import pytest
from django.utils import timezone

from wagtail_api_forms.formpages.models import CustomFormSubmission, UserFormField

MESSAGE = "too many submissions from your network"


@pytest.fixture(autouse=True)
def limit(settings):
    settings.FORMBUILDER_SUBMISSION_LIMIT = 2


@pytest.fixture
def name_field(form_page):
    form_page.to_address = "inbox@example.org"
    form_page.save()
    return UserFormField.objects.create(
        page=form_page, sort_order=0, label="Name", field_type="singleline"
    )


def submit(client, url, ip="203.0.113.77", **kwargs):
    return client.post(url, {"name": "Ada Lovelace"}, REMOTE_ADDR=ip, **kwargs)


@pytest.mark.django_db
def test_submission_above_the_limit_gets_the_form_back(
    client, form_url, name_field, mailoutbox
):
    assert [submit(client, form_url).status_code for _ in range(3)] == [302, 302, 429]

    response = submit(client, form_url)
    html = response.content.decode()

    assert response.status_code == 429
    assert MESSAGE in html
    assert "The form was not submitted" in html
    assert "There is a problem with" not in html
    assert 'value="Ada Lovelace"' in html
    assert CustomFormSubmission.objects.count() == 2
    assert len(mailoutbox) == 2


@pytest.mark.django_db
def test_limit_counts_the_network(client, form_url, name_field):
    """Submissions store the network part of the address only."""
    for ip in ["203.0.113.1", "203.0.113.2"]:
        submit(client, form_url, ip)

    assert submit(client, form_url, "203.0.113.3").status_code == 429
    assert submit(client, form_url, "203.0.114.3").status_code == 302


@pytest.mark.parametrize("header", ["X-Forwarded-For", "X-Real-IP", "Forwarded-For"])
@pytest.mark.django_db
def test_network_is_the_one_of_the_connection(client, form_url, name_field, header):
    """The same network with any address in a header."""
    responses = [
        submit(client, form_url, headers={header: f"198.51.{number}.7"})
        for number in range(3)
    ]

    assert [response.status_code for response in responses] == [302, 302, 429]
    stored = CustomFormSubmission.objects.values_list("client_ip", flat=True)
    assert set(stored) == {"203.0.113.0"}


@pytest.mark.django_db
def test_limit_counts_each_form(client, form_url, name_field, other_form_page):
    for _ in range(2):
        CustomFormSubmission.objects.create(
            page=other_form_page, form_data={}, client_ip="203.0.113.0"
        )

    assert submit(client, form_url).status_code == 302


@pytest.mark.django_db
def test_limit_ends_after_the_period(client, form_url, name_field, settings):
    for _ in range(3):
        submit(client, form_url)
    CustomFormSubmission.objects.update(
        submit_time=timezone.now() - settings.FORMBUILDER_SUBMISSION_LIMIT_PERIOD
    )

    assert submit(client, form_url).status_code == 302


@pytest.mark.django_db
def test_incomplete_submission_is_told_what_to_correct(client, form_url, name_field):
    """The limit is about complete submissions: errors in fields come first."""
    for _ in range(2):
        submit(client, form_url)

    response = client.post(form_url, {"name": ""}, REMOTE_ADDR="203.0.113.77")

    assert response.status_code == 200
    assert "There is a problem with 1 field" in response.content.decode()
