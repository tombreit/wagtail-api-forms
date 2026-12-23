"""
Signing in lasts for SESSION_COOKIE_AGE at most: with "Remember me" also if the
browser is closed in between, otherwise only until then.
"""

from datetime import timedelta

import pytest

from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.utils import timezone

HOURS = 12


@pytest.fixture
def sign_in(client, db, settings):
    # Local accounts only: tests don't ask the directory
    settings.AUTHENTICATION_BACKENDS = ["django.contrib.auth.backends.ModelBackend"]
    get_user_model().objects.create_superuser(
        username="ada", email="ada@example.org", password="pw"
    )

    def _sign_in(**data):
        response = client.post(
            "/admin/login/", {"username": "ada", "password": "pw", **data}
        )
        assert response.status_code == 302
        return response.cookies["sessionid"]

    return _sign_in


@pytest.mark.parametrize(
    "data, max_age", [({"remember": "on"}, HOURS * 3600), ({}, "")]
)
def test_sign_in_lasts_12_hours_at_most(sign_in, data, max_age):
    cookie = sign_in(**data)

    assert cookie["max-age"] == max_age
    left = Session.objects.get(pk=cookie.value).expire_date - timezone.now()
    assert timedelta(hours=HOURS, minutes=-1) < left <= timedelta(hours=HOURS)
