"""
Django settings for wagtail-api-forms project.

See end of file for development specific settings, triggered by
`DEBUG = True`.
"""

import datetime
from pathlib import Path
import environ

from django.utils.csp import CSP
from django.utils.translation import gettext_lazy as _

from wagtail_api_forms.contact import parse_contact


# Build paths inside the project like this: BASE_DIR / 'subdir'.
PROJECT_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = PROJECT_DIR.parent
DATA_DIR = BASE_DIR / "_data"
DB_DIR = DATA_DIR / "db"
ASSETS_DIR = BASE_DIR / "_run" / "assets"


# https://django-environ.readthedocs.io/en/latest/quickstart.html
env = environ.Env(
    # set casting, default value
    DEBUG=(bool, False),
    AUTH_LDAP=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

# Make sure directory structure exists
Path(DB_DIR).mkdir(parents=True, exist_ok=True)
Path(ASSETS_DIR).mkdir(parents=True, exist_ok=True)

SECRET_KEY = env.str("SECRET_KEY")
DEBUG = env.bool("DEBUG")

# Application definition
INSTALLED_APPS = [
    # Local apps
    "wagtail_api_forms.users",
    "wagtail_api_forms.home",
    "wagtail_api_forms.formpages",
    # Wagtail apps
    "wagtail.contrib.settings",
    "wagtail.contrib.forms",
    "wagtail.contrib.redirects",
    "wagtail.contrib.routable_page",
    "wagtail.embeds",
    "wagtail.sites",
    "wagtail.users",
    "wagtail.snippets",
    "wagtail.documents",
    "wagtail.images",
    "wagtail.search",
    "wagtail.admin",
    "wagtail",
    # https://docs.wagtail.io/en/latest/reference/contrib/simple_translation.html
    "wagtail.locales",
    "wagtail.contrib.simple_translation",
    # https://github.com/wagtail/wagtail-localize
    # 'wagtail_localize',
    # 'wagtail_localize.locales',  # This replaces 'wagtail.locales'
    # Third party apps
    "whitenoise.runserver_nostatic",
    "private_storage",
    "rest_framework",
    "rest_framework.authtoken",
    "modelcluster",
    "taggit",
    "crispy_forms",
    "crispy_bootstrap5",
    "captcha",
    "huey.contrib.djhuey",
    "sqlite_snapshot.contrib.django",
    # Django apps
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

MIDDLEWARE = [
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "django.middleware.security.SecurityMiddleware",
    # Using our customized WhiteNoiseMiddleware to serve additional
    # static files (here: /docs/)
    # 'whitenoise.middleware.WhiteNoiseMiddleware',
    "wagtail_api_forms.home.middleware.MoreWhiteNoiseMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "wagtail.contrib.redirects.middleware.RedirectMiddleware",
]

ROOT_URLCONF = "wagtail_api_forms.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            PROJECT_DIR / "templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.i18n",
                "wagtail.contrib.settings.context_processors.settings",
                "wagtail_api_forms.home.context_processors.branding",
                "wagtail_api_forms.home.context_processors.contact",
            ],
        },
    },
]

WSGI_APPLICATION = "wagtail_api_forms.wsgi.application"


# Database
# https://docs.djangoproject.com/en/3.1/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DB_DIR / "db.sqlite3",
        # Tuned for the production topology: Apache mod_wsgi runs processes=2
        # threads=2 (docs/configs/apache.conf) and the huey consumer adds 2 more
        # threads, so up to 6 threads in 3 processes write this file. Requires
        # Django >= 5.1 for init_command / transaction_mode.
        "OPTIONS": {
            # WAL lets readers run while a writer holds the lock, instead of
            # writes and reads blocking each other. The mode is stored in the
            # file header, so this only actually flips it on the first connect.
            #
            # `check --deploy` warns (sqlite_snapshot.W001) if the server's
            # SQLite has the WAL-reset corruption bug (fixed in 3.51.3).
            #
            # synchronous=NORMAL is the safe pairing for WAL: a process crash
            # loses nothing; only an OS crash or power loss can lose the most
            # recently committed transactions.
            #
            # cache_size is negative, which means KiB rather than pages: 20 MB
            # per connection, so ~120 MB worst case across all 6 connections.
            "init_command": (
                "PRAGMA journal_mode=WAL;"
                "PRAGMA synchronous=NORMAL;"
                "PRAGMA temp_store=MEMORY;"
                "PRAGMA mmap_size=134217728;"  # 128 MB
                "PRAGMA journal_size_limit=27103364;"  # ~26 MB, caps WAL growth
                "PRAGMA cache_size=-20000;"  # 20 MB
            ),
            # Take the write lock at BEGIN rather than upgrading to it mid
            # transaction. A lock upgrade cannot wait for `timeout` -- it fails
            # immediately with "database is locked" -- so IMMEDIATE turns those
            # errors into a wait. Django's docs warn against combining this with
            # ATOMIC_REQUESTS; this project does not set it.
            "transaction_mode": "IMMEDIATE",
            # Busy timeout in seconds (Python's default is 5). Deploys run
            # `migrate` while the old Apache workers and huey are still serving,
            # so leave more room than the default.
            "timeout": 15,
        },
    }
}

# Consistent, rsync-able copy of the database, refreshed hourly by the huey
# consumer via the sqlite-snapshot package (see wagtail_api_forms/home/tasks.py).
# Under WAL, copying the live db.sqlite3 is not a safe backup; restore from
# this file instead.
SQLITE_SNAPSHOT_PATH = DB_DIR / "db.snapshot.sqlite3"

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

# Cache
# https://docs.djangoproject.com/en/4.0/topics/cache/#database-caching
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    },
}


# Password validation
# https://docs.djangoproject.com/en/3.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

AUTH_USER_MODEL = "users.CustomUser"

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
]


# Internationalization
# https://docs.djangoproject.com/en/3.1/topics/i18n/

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Europe/Berlin"
USE_I18N = True
USE_L10N = True
USE_TZ = True
FIRST_DAY_OF_WEEK = 1
WAGTAIL_I18N_ENABLED = True

WAGTAIL_CONTENT_LANGUAGES = LANGUAGES = [
    ("en", _("English")),
    ("de", _("German")),
]

LOCALE_PATHS = [
    "locale",
]


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/3.1/howto/static-files/

STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

STATICFILES_DIRS = [
    ASSETS_DIR,
    PROJECT_DIR / "static",
]

# ManifestStaticFilesStorage is recommended in production, to prevent outdated
# JavaScript / CSS assets being served from cache (e.g. after a Wagtail upgrade).
# See https://docs.djangoproject.com/en/3.1/ref/contrib/staticfiles/#manifeststaticfilesstorage
# Check bootstrap-icons bug: https://github.com/twbs/icons/issues/563

# https://whitenoise.readthedocs.io/en/latest/django.html#add-compression-and-caching-support
# STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",  # "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

STATIC_ROOT = BASE_DIR / "_run" / "staticfiles"
STATIC_URL = "/static/"

MEDIA_ROOT = DATA_DIR / "media"
MEDIA_URL = "/media/"


SITE_ID = 1

# https://docs.wagtail.io/en/stable/reference/settings.html?highlight=sendfile#documents
# SENDFILE_BACKEND = 'sendfile.backends.mod_wsgi'
# https://django-sendfile2.readthedocs.io/en/latest/backends.html#mod-wsgi-backend
# SENDFILE_ROOT = str(BASE_DIR / 'media' / 'images')
# SENDFILE_URL = '/private'

# X_FRAME_OPTIONS = 'SAMEORIGIN'

# https://docs.djangoproject.com/en/dev/ref/settings/#std:setting-CSRF_COOKIE_SAMESITE
# CSRF_COOKIE_SAMESITE='Lax'

# https://docs.djangoproject.com/en/dev/ref/settings/#std:setting-SESSION_COOKIE_SAMESITE
# SESSION_COOKIE_SAMESITE='Lax'


# Email these people full exception information
# https://docs.djangoproject.com/en/1.9/ref/settings/#admins
ADMINS = [x.split(":") for x in env.list("DJANGO_ADMINS")]
MANAGERS = ADMINS
DEFAULT_FROM_EMAIL = env.str("DEFAULT_FROM_EMAIL")
SERVER_EMAIL = env.str("SERVER_EMAIL")
EMAIL_SUBJECT_PREFIX = env.str("EMAIL_SUBJECT_PREFIX")


# Wagtail settings
# https://docs.wagtail.io/en/stable/reference/settings.html
WAGTAIL_SITE_NAME = "wagtail_api_forms"
WAGTAIL_ALLOW_UNICODE_SLUGS = False
WAGTAIL_MODERATION_ENABLED = False
WAGTAILDOCS_EXTENSIONS = ["pdf", "txt"]  # 'docx'
WAGTAILIMAGES_MAX_UPLOAD_SIZE = 5 * 1024 * 1024  # i.e. 5MB
WAGTAILIMAGES_IMAGE_MODEL = "home.CustomImage"
WAGTAILDOCS_DOCUMENT_MODEL = "home.CustomDocument"
WAGTAIL_WORKFLOW_ENABLED = False
WAGTAIL_GRAVATAR_PROVIDER_URL = None
WAGTAILFORMS_HELP_TEXT_ALLOW_HTML = True

# Base URL to use when referring to full URLs within the Wagtail admin backend -
# e.g. in notification emails. Don't include '/admin' or a trailing slash
WAGTAILADMIN_BASE_URL = env.str("WAGTAILADMIN_BASE_URL")

# Sign-in form, translated, which names missing access as a cause of a failed
# sign-in; with LDAP, settings/ldap.py replaces it by one for email or username
WAGTAILADMIN_USER_LOGIN_FORM = "wagtail_api_forms.users.forms.FormBuilderLoginForm"
# The same sign-in page for restricted pages and documents (see also urls.py)
WAGTAIL_FRONTEND_LOGIN_URL = "wagtailadmin_login"


CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"


# REST_FRAMEWORK = {
#     'DEFAULT_PERMISSION_CLASSES': [
#         # 'rest_framework.permissions.IsAuthenticated',
#         'rest_framework.permissions.IsAdminUser',
#     ],
#     'DEFAULT_AUTHENTICATION_CLASSES': (
#         # Admin API returning no pages in Wagtail 2.6 #5585
#         # https://github.com/wagtail/wagtail/issues/5585
#         'rest_framework.authentication.SessionAuthentication',
#         # 'rest_framework_simplejwt.authentication.JWTAuthentication',
#     )
# }


# django-cors-headers
# https://github.com/adamchainz/django-cors-headers#setup
CORS_URLS_REGEX = r"^/api/formsubmission/.*$"


# Content Security Policy
# https://docs.djangoproject.com/en/6.1/ref/csp/
SECURE_CSP = {
    "default-src": [CSP.SELF],
    # unsafe-inline needed for inline CSS, e.g. via <style>...</style> or style="":
    "style-src": [CSP.SELF, CSP.UNSAFE_INLINE],
    "script-src": [CSP.SELF, CSP.UNSAFE_INLINE, CSP.UNSAFE_EVAL],
    # blob: for the image previews in Wagtail's multiple image upload
    "img-src": [CSP.SELF, "data:", "blob:"],
    # Wagtail admin's upgrade check runs in the browser
    "connect-src": [CSP.SELF, "https://releases.wagtail.org"],
    "frame-ancestors": [CSP.SELF],
}

# Form pages may be embedded via iframe on these third party sites (docs/forms/embedding.md).
# Applied in FormPage.serve(); csp_override replaces the policy, it doesn't merge.
FORMBUILDER_FORMPAGE_CSP = {
    **SECURE_CSP,
    # Only script files; the inline scripts allowed above are for the admin
    "script-src": [CSP.SELF],
    "frame-ancestors": [CSP.SELF, *env.list("FORMBUILDER_CSP_FRAME_ANCESTORS")],
}


# https://github.com/mbi/django-simple-captcha
# https://starcross.dev/blog/6/customising-django-simple-captcha/
def captcha_challenge():
    # `secrets` is the right module for anti-automation tokens: it draws
    # from os.urandom and is not seedable, unlike `random.randint`.
    import secrets

    challenge = ""
    response = ""
    for _ in range(4):
        digit = secrets.randbelow(10)
        challenge += str(digit)
        response += str((digit + 1) % 10)
    return challenge, response


CAPTCHA_FONT_SIZE = 34
CAPTCHA_BACKGROUND_COLOR = "#006c66"
CAPTCHA_FOREGROUND_COLOR = "#ffffff"
CAPTCHA_LETTER_ROTATION = 0
CAPTCHA_NOISE_FUNCTIONS = []
CAPTCHA_CHALLENGE_FUNCT = captcha_challenge


# https://github.com/edoburu/django-private-storage
PRIVATE_STORAGE_ROOT = DATA_DIR / "attachments/"
# PRIVATE_STORAGE_AUTH_FUNCTION = 'private_storage.permissions.allow_authenticated'

SESSION_ENGINE = "django.contrib.sessions.backends.db"
# Sign in once a day: 12 hours with "Remember me", otherwise until the browser is
# closed, but not longer either
SESSION_COOKIE_AGE = 12 * 60 * 60

# Task queue huey
# https://huey.readthedocs.io/en/latest/
_HUEY_FILENAME = "wagtailapiforms_huey"
_HUEY_DB_FILEPATH = f"{DATA_DIR}/db/{_HUEY_FILENAME}.sqlite"

HUEY = {
    "huey_class": "huey.SqliteHuey",
    "filename": _HUEY_DB_FILEPATH,
    "name": _HUEY_FILENAME,
    "immediate": False,
    "results": True,
    "store_none": True,
    "consumer": {
        "workers": 2,  # use 2 threads
    },
}

# WhiteNoise
WHITENOISE_INDEX_FILE = True

# Add extra output directories that WhiteNoise can serve as static files
# *outside* of `staticfiles`.
MORE_WHITENOISE = [
    {"directory": BASE_DIR / "_run" / "docs" / "html", "prefix": "docs/"},
]

# Local settings
# Whom to ask for access and with questions: on the sign-in page, on the
# dashboard of users without an area, and in the docs (wagtail_api_forms/contact.py)
FORMBUILDER_CONTACT = parse_contact(env.str("FORMBUILDER_CONTACT_EMAIL", default=""))

FORMBUILDER_EMAIL_DATE_FORMAT = "l d.m.Y"
FORMBUILDER_EMAIL_DATETIME_FORMAT = "l d.m.Y H:i"

FORMBUILDER_DEFAULT_CSS_VARIABLES = {
    "primary_accent_color": "rgb(4, 55, 242)",
    "primary_accent_color_darken": "rgb(3, 36, 156)",
    "primary_accent_gray": "rgb(216, 216, 216)",
}

FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST = env.list(
    "FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST"
)

# How many submissions a form accepts from one network (IPv4 /24, IPv6 /48)
# within the period; the next one is asked to try again later
FORMBUILDER_SUBMISSION_LIMIT = 100
FORMBUILDER_SUBMISSION_LIMIT_PERIOD = datetime.timedelta(minutes=10)

# Local settings populated by .env
FORMBUILDER_USE_ANTIVIR_SERVICE = env.bool(
    "FORMBUILDER_USE_ANTIVIR_SERVICE", default=True
)
# ClamAV daemon endpoint used by formpages.validators.av_scan and the
# clamav_availability system check. Defaults match the current dev/prod
# topology (clamav exposed on the host loopback by docker-compose).
# Centralized here so a container-to-container deploy can swap the host
# without touching app code.
CLAMD_HOST = "127.0.0.1"
CLAMD_PORT = 3310
# Seconds to wait for the scanner to connect and to answer. pyclamd waits for an
# answer up to five times, so longer than clamd scans a file (MaxScanTime, 120 s)
CLAMD_TIMEOUT = 60
FORMBUILDER_MAX_UPLOAD_SIZE = (
    env.int("FORMBUILDER_MAX_UPLOAD_MB", default=3) * 1024 * 1024
)
FORMBUILDER_ALLOWED_DOCUMENT_FILE_TYPES = env.list(
    "FORMBUILDER_ALLOWED_DOCUMENT_FILE_TYPES", default=[".pdf", ".txt"]
)
FORMBUILDER_ALLOWED_IMAGE_FILE_TYPES = env.list(
    "FORMBUILDER_ALLOWED_IMAGE_FILE_TYPES", default=[".jpg", ".jpeg", ".png"]
)


# Setting variations between development and production (see end of this settings file)
# Security
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")

# Email
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env.str("EMAIL_HOST")
EMAIL_PORT = env.int("EMAIL_PORT")
# Seconds to wait for the mail server: submissions are emailed while the visitor
# waits for the thank-you page (formpages/model_mixins.py)
EMAIL_TIMEOUT = 10

# LDAP
AUTH_LDAP = env.bool("AUTH_LDAP")


if DEBUG:
    print(f"{AUTH_LDAP=}")
    print(
        f"FORMBUILDER_MAX_UPLOAD_SIZE in MegaBytes is {FORMBUILDER_MAX_UPLOAD_SIZE / (1024 * 1024)}"
    )
    print(f"{FORMBUILDER_ALLOWED_DOCUMENT_FILE_TYPES=}")
    print(f"{FORMBUILDER_ALLOWED_IMAGE_FILE_TYPES=}")
    print(f"{FORMBUILDER_USE_ANTIVIR_SERVICE=}")
    print(f"{FORMBUILDER_WHITELIST_IPS_ATTACHMENT_REQUEST=}")
    print(f"{FORMBUILDER_FORMPAGE_CSP['frame-ancestors']=}")
    print(f"{ALLOWED_HOSTS=}")

    SECURE_SSL_REDIRECT = False
    SESSION_COOKIE_SECURE = False
    CSRF_COOKIE_SECURE = False
    ALLOWED_HOSTS = ["*"]
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
    # SENDFILE_BACKEND = 'sendfile.backends.development'
