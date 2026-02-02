from pathlib import Path

from dynaconf import Dynaconf
import dj_database_url
from import_export.formats.base_formats import CSV, XLSX

from server.apps import users

BASE_DIR = Path(__file__).resolve().parent.parent

settings = Dynaconf(
    envvar_prefix="SPORTBOX",
    settings_files=[BASE_DIR / "pyproject.toml"],
    environments=True,
    load_dotenv=True,
    dotenv_path=BASE_DIR / ".env",
)

SECRET_KEY = settings.get("SECRET_KEY", "dev-secret-key")
DEBUG = settings.get("DEBUG", True)

if not DEBUG:
    ACCOUNT_DEFAULT_HTTP_PROTOCOL = "https"

ALLOWED_HOSTS = settings.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
CSRF_TRUSTED_ORIGINS = settings.get("CSRF_TRUSTED_ORIGINS", "http://localhost,http://127.0.0.1").split(",")
CORS_ORIGIN_ALLOW_ALL = settings.get("CORS_ORIGIN_ALLOW_ALL", True)

ROOT_URLCONF = "server.urls"
WSGI_APPLICATION = "server.wsgi.application"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LANGUAGE_CODE = "ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_L10N = False
USE_TZ = True
LOCALE_PATHS = [BASE_DIR / "server/locale"]
DEFAULT_CHARSET = 'utf-8'
FILE_CHARSET = 'utf-8'

TIME_FORMAT = "H:i"
TIME_INPUT_FORMATS = ["%H:%M"]
DATE_INPUT_FORMATS = ["%d.%m.%Y"]

AUTH_USER_MODEL = "users.User"
SITE_ID = 1

PHONENUMBER_DEFAULT_REGION = "RU"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

ACCOUNT_LOGIN_METHODS = {"username", "email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*", "role*"]
ACCOUNT_EMAIL_VERIFICATION = settings.get("ACCOUNT_EMAIL_VERIFICATION", "optional")
ACCOUNT_EMAIL_SUBJECT_PREFIX = settings.get("ACCOUNT_EMAIL_SUBJECT_PREFIX", "")
ACCOUNT_LOGOUT_ON_GET = True
ACCOUNT_USER_MODEL_USERNAME_FIELD = "username"
ACCOUNT_FORMS = {
    "signup": "server.apps.users.forms.CustomSignupForm",
}

ACCOUNT_PREVENT_ENUMERATION = True
ACCOUNT_EMAIL_UNKNOWN_ACCOUNTS = False

LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "account_login"

DATABASES = {
    "default": dj_database_url.config(
        default=settings.get("DATABASE_URL", "sqlite://:memory:"),
        conn_max_age=60,
        ssl_require=False,
    ),
    "OPTIONS": {
        "pool": True,
        "connect_timeout": 10,
        "options": "-c statement_timeout=15000ms",
    },
}

SIMPLE_HISTORY_HISTORY_ID_USE_UUID = True

EMAIL_BACKEND = settings.get("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = settings.get("EMAIL_HOST", "")
EMAIL_PORT = settings.get("EMAIL_PORT", 587)
EMAIL_USE_TLS = settings.get("EMAIL_USE_TLS", True)
EMAIL_HOST_USER = settings.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = settings.get("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = settings.get("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER)
SERVER_EMAIL = settings.get("SERVER_EMAIL", EMAIL_HOST_USER)

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "server/templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "debug": DEBUG,
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "server/staticfiles"
STATICFILES_DIRS = [BASE_DIR / "server/static"]

STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
    "sass_processor.finders.CssFinder",
    "compressor.finders.CompressorFinder",
]

STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

SASS_PROCESSOR_ROOT = BASE_DIR / "staticfiles"
SASS_OUTPUT_STYLE = "compact"
SASS_PROCESSOR_AUTO_INCLUDE = False
SASS_PROCESSOR_ENABLED = DEBUG

WHITENOISE_AUTOREFRESH = DEBUG
WHITENOISE_USE_FINDERS = DEBUG

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django_structlog.middlewares.RequestMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "simple_history.middleware.HistoryRequestMiddleware",
]

INSTALLED_APPS = [

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    'django_select2',
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "django_structlog",
    "safedelete",
    "phonenumber_field",
    "import_export",
    "sass_processor",
    "compressor",
    "widget_tweaks",
    "sequences",
    "django_extensions",
    "storages",
    "rangefilter",
    "server.apps.users",
    "server.apps.news",
    "server.apps.organizations",
    "server.apps.payments",
    "simple_history",
    "server.apps.sections",
    "server.apps.schedule",
    "server.apps.proxy",
    "server.apps.core",
]

IMPORT_EXPORT_USE_TRANSACTIONS = True
IMPORT_EXPORT_FORMATS = [CSV, XLSX]

VK_TOKEN = "979d9b8a979d9b8a979d9b8ab494a424139979d979d9b8aff2738c96da6fb568d1b9da9"
DADATA_TOKEN = "91faed58f1efd1446bf48163ca957d3075cbfb90"

AWS_ACCESS_KEY_ID = settings.get("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = settings.get("AWS_SECRET_ACCESS_KEY", "")
AWS_STORAGE_BUCKET_NAME = settings.get("AWS_STORAGE_BUCKET_NAME", "")
AWS_S3_REGION_NAME = settings.get("AWS_S3_REGION_NAME", "")
AWS_S3_ENDPOINT_URL = settings.get("AWS_S3_ENDPOINT_URL", "")

AWS_S3_FILE_OVERWRITE = False
AWS_DEFAULT_ACL = None
AWS_QUERYSTRING_AUTH = True

DEFAULT_FILE_STORAGE = "storages.backends.s3boto3.S3Boto3Storage"
