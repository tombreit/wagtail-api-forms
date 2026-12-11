# users/forms.py
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.utils.translation import gettext_lazy as _
from wagtail.admin.forms.auth import LoginForm
from .models import CustomUser


class FormBuilderLoginForm(LoginForm):
    """Wagtail admin login form (setting WAGTAILADMIN_USER_LOGIN_FORM)."""

    # Without access, signing in fails the same way as with a wrong password:
    # without an account, or, with a user directory, without the required
    # directory group (AUTH_LDAP_REQUIRE_GROUP). Deliberately not told apart:
    # that would confirm credentials to whoever guesses them (OWASP
    # Authentication Cheat Sheet, "Authentication and Error Messages"). The
    # sign-in page says whom to ask for access (wagtailadmin/login.html).
    error_messages = {
        **LoginForm.error_messages,
        "invalid_login": _(
            "Your %(username_field)s and password didn't match, or you have no "
            "access to the Form Builder yet. Please try again."
        ),
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        # Wagtail's field has no label: Django would show the field name,
        # untranslated
        self.fields["password"].label = _("Password")


class EmailOrUsernameLoginForm(FormBuilderLoginForm):
    """Wagtail admin login form for LDAP: accepts email or username."""

    error_messages = {
        **FormBuilderLoginForm.error_messages,
        "invalid_login": _(
            "Your email/username and password didn't match, or you have no "
            "access to the Form Builder yet. Please try again."
        ),
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields["username"].label = _("Email or username")
        self.fields["username"].widget.attrs["placeholder"] = _(
            "Enter your email or username"
        )

class CustomUserCreationForm(UserCreationForm):

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email')
        # fields = UserCreationForm.Meta.fields + ('custom_field',)


class CustomUserChangeForm(UserChangeForm):

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email')
