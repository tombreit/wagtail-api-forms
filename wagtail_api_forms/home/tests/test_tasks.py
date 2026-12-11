from datetime import timedelta

import pytest

from django.contrib.sessions.backends.db import SessionStore
from django.contrib.sessions.models import Session
from django.utils import timezone

from wagtail.models import Page

from wagtail_api_forms.formpages.models import FormPage
from wagtail_api_forms.home.models import ContainerPage, HomePage
from wagtail_api_forms.home.tasks import (
    clear_expired_sessions_task,
    publish_scheduled_task,
)


def create_session(expire_date):
    session = SessionStore()
    session["formpage-1-submission"] = "id"
    session.save()
    Session.objects.filter(session_key=session.session_key).update(
        expire_date=expire_date
    )
    return session.session_key


@pytest.mark.django_db
def test_clear_expired_sessions_task():
    now = timezone.now()
    expired = create_session(now - timedelta(minutes=1))
    valid = create_session(now + timedelta(days=1))

    clear_expired_sessions_task.call_local()

    assert list(Session.objects.values_list("session_key", flat=True)) == [valid]
    assert expired != valid


@pytest.fixture
def container(db):
    home = HomePage(title="Home", slug="home-test")
    Page.objects.get(depth=1).add_child(instance=home)
    container = ContainerPage(title="Container", slug="container")
    home.add_child(instance=container)
    return container


@pytest.mark.django_db
def test_publish_scheduled_task_unpublishes_expired_forms(container):
    """A form with an expiry date in the past, e.g. a registration deadline,
    goes offline."""
    expired = FormPage(title="Expired", slug="expired")
    container.add_child(instance=expired)
    FormPage.objects.filter(pk=expired.pk).update(
        expire_at=timezone.now() - timedelta(minutes=1)
    )
    running = FormPage(title="Running", slug="running")
    container.add_child(instance=running)
    FormPage.objects.filter(pk=running.pk).update(
        expire_at=timezone.now() + timedelta(days=1)
    )

    publish_scheduled_task.call_local()

    expired.refresh_from_db()
    running.refresh_from_db()
    assert not expired.live
    assert expired.expired
    assert running.live


@pytest.mark.django_db
def test_publish_scheduled_task_publishes_forms_at_their_go_live_date(container):
    form = FormPage(title="Scheduled", slug="scheduled", live=False)
    container.add_child(instance=form)
    revision = form.save_revision()
    revision.approved_go_live_at = timezone.now() - timedelta(minutes=1)
    revision.save()

    publish_scheduled_task.call_local()

    form.refresh_from_db()
    assert form.live
