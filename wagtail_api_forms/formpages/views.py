from django.conf import settings
from django.shortcuts import get_object_or_404
from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext
from wagtail.contrib.forms.views import SubmissionsListView
from private_storage.views import PrivateStorageDetailView


from .tasks import SCAN_ERROR_PREFIX
from .validators import validate_ip_whitelisted
from .models import Attachment


class AttachmentDownloadView(PrivateStorageDetailView):
    model = Attachment
    model_file_field = 'file'

    def get_object(self):
        # see: https://github.com/edoburu/django-private-storage/issues/50
        return get_object_or_404(self.model, file=self.kwargs['path'])

    def can_access_file(self, private_file):
        can_access_file = False
        condition_authenticated_request = private_file.request.user.is_authenticated
        condition_viruschecked = self.object.av_passed if settings.FORMBUILDER_USE_ANTIVIR_SERVICE else True
        condition_whitelisted_ip = validate_ip_whitelisted(private_file.request, settings.FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST)

        # Filter out all requests which do not pass our tests/checks/conditions:
        if not condition_viruschecked:
            raise PermissionDenied(self.virus_check_message())
       
        if any([condition_whitelisted_ip, condition_authenticated_request]):
            can_access_file = True
        else:
            raise PermissionDenied("Permission denied.")

        return can_access_file

    def virus_check_message(self):
        """Why a file that has not passed the virus check is not delivered.

        The huey consumer scans a file seconds after its upload (tasks.py), so
        whoever follows the link of a new submission right away may be early.
        """
        if self.object.av_scanned_at is None:
            return gettext(
                "This file has not been checked for viruses yet. Please try "
                "again in a moment."
            )
        if (self.object.av_reason or "").startswith(SCAN_ERROR_PREFIX):
            return gettext(
                "The virus check of this file could not be completed. Please try "
                "again later; if this persists, contact the administrators."
            )
        return gettext("This file did not pass the virus check. Access denied.")


class CustomSubmissionsListView(SubmissionsListView):
    orderable_fields = ('id', 'submit_time', 'client_ip', 'referrer')
