from django.conf import settings
from django.urls import reverse

from django.shortcuts import redirect
from django.utils.translation import gettext_lazy as _
from wagtail import hooks
from wagtail.admin import messages
from wagtail.admin.menu import DismissibleMenuItem
from wagtail.admin.ui.components import Component
from wagtail.models import GroupPagePermission
from wagtail.snippets.wagtail_hooks import SnippetsMenuItem

from .models import FooterLinks


@hooks.register('construct_main_menu')
def hide_orig_snippets_menu_item(request, menu_items):
    menu_items[:] = [item for item in menu_items if item.name != 'snippets']


@hooks.register('register_settings_menu_item')
def register_snippet_as_settings_menu_item():
    return SnippetsMenuItem(
        _('Snippets'),
        reverse('wagtailsnippets:index'),
        icon_name='snippet',
        order=500
    )


@hooks.register('before_create_snippet')
def block_snippet_creation(request, instance):
    if hasattr(instance, "footer_links") and FooterLinks.objects.exists():
        messages.error(request, _('There can only be one Footer Links object.'))
        return redirect('wagtailsnippets:index')


@hooks.register('register_help_menu_item')
def register_custom_help_item():
    return DismissibleMenuItem(
        _("Formbuilder Help"),
        "/docs/",
        icon_name="help",
        order=9999,
        attrs={"target": "_blank", "rel": "noreferrer"},
        name="formbuilder-help",
    )


class NoAreaPanel(Component):
    """For signed-in users who cannot see any area yet: whom to ask.

    Signing in and getting an area are separate steps (see the onboarding in
    docs/admin/areas-and-permissions.md); without an area, the dashboard and
    the page tree are empty.
    """

    name = "formbuilder_no_area"
    template_name = "wagtailadmin/home/no_area_panel.html"
    # Before Wagtail's own panels (110 and up)
    order = 10

    def get_context_data(self, parent_context=None):
        return {"contact": settings.FORMBUILDER_CONTACT}


@hooks.register("construct_homepage_panels")
def add_no_area_panel(request, panels):
    user = request.user
    if user.is_superuser or GroupPagePermission.objects.filter(group__user=user).exists():
        return
    panels.append(NoAreaPanel())
