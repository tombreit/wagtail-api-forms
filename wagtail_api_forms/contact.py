"""
The contact for access and questions of this Form Builder instance:
FORMBUILDER_CONTACT_EMAIL, shown on the sign-in page, on the dashboard of users
without an area, and in the documentation (docs/conf.py).

Who may sign in is decided outside the Form Builder (a directory group, see
settings/ldap.py), so new users need to know whom to ask.

No models are imported here: the settings and the documentation build use it.
"""

from dataclasses import dataclass
from email.utils import parseaddr

from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.core.validators import validate_email


@dataclass(frozen=True)
class Contact:
    name: str
    email: str

    @property
    def mailto(self):
        return f"mailto:{self.email}"


def parse_contact(value):
    """`it@example.org` or `IT-Service <it@example.org>`, like Django's
    DEFAULT_FROM_EMAIL; empty for none. Without a name, the address is shown."""
    value = (value or "").strip()
    if not value:
        return None
    name, email = parseaddr(value)
    try:
        validate_email(email)
    except ValidationError:
        raise ImproperlyConfigured(
            f"FORMBUILDER_CONTACT_EMAIL={value!r} is not an email address, "
            "nor 'Name <address>'"
        ) from None
    return Contact(name=name.strip() or email, email=email)
