# import os
# from pathlib import Path

# from decouple import config, Csv

# # Base Directory
# BASE_DIR = Path(__file__).resolve().parent.parent

# # ==========================
# # SECURITY (values come from the .env file)
# # ==========================
# SECRET_KEY = config("SECRET_KEY")
# DEBUG = config("DEBUG", default=False, cast=bool)

# # Example in .env:  ALLOWED_HOSTS=codesync.example.com,127.0.0.1,localhost
# ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="127.0.0.1,localhost", cast=Csv())

# # Needed for login/signup forms when the site runs on https://
# # Example in .env:  CSRF_TRUSTED_ORIGINS=https://codesync.example.com
# CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", default="", cast=Csv())

# # Behind Nginx with HTTPS: trust the header Nginx sets so Django knows the request was secure
# SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
# if not DEBUG:
#     SESSION_COOKIE_SECURE = config("SECURE_COOKIES", default=True, cast=bool)
#     CSRF_COOKIE_SECURE = config("SECURE_COOKIES", default=True, cast=bool)

# AUTH_USER_MODEL = "editor.User"

# AUTHENTICATION_BACKENDS = [
#     "django.contrib.auth.backends.ModelBackend",
# ]


# # Application Definition
# INSTALLED_APPS = [
#     # Third Party
#     "daphne",
#     "channels",

#     # Django Apps
#     "django.contrib.admin",
#     "django.contrib.auth",
#     "django.contrib.contenttypes",
#     "django.contrib.sessions",
#     "django.contrib.messages",
#     "django.contrib.staticfiles",

#     # Local Apps
#     "editor",
# ]

# MIDDLEWARE = [
#     "django.middleware.security.SecurityMiddleware",
#     "django.contrib.sessions.middleware.SessionMiddleware",
#     "django.middleware.common.CommonMiddleware",
#     "django.middleware.csrf.CsrfViewMiddleware",
#     "django.contrib.auth.middleware.AuthenticationMiddleware",
#     "django.contrib.messages.middleware.MessageMiddleware",
#     "django.middleware.clickjacking.XFrameOptionsMiddleware",
# ]

# ROOT_URLCONF = "codesync.urls"


# # ==========================
# # EMAIL (values come from the .env file)
# # ==========================
# EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"

# EMAIL_HOST = config("EMAIL_HOST", default="smtp3.netcore.co.in")
# EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
# EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)

# EMAIL_HOST_USER = config("EMAIL_HOST_USER")
# EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD")
# EMAIL_TIMEOUT = 20  # seconds; don't let a slow mail server hang the page

# DEFAULT_FROM_EMAIL = f"CodeSync <{EMAIL_HOST_USER}>"


# # Templates
# TEMPLATES = [
#     {
#         "BACKEND": "django.template.backends.django.DjangoTemplates",
#         "DIRS": [BASE_DIR / "templates"],
#         "APP_DIRS": True,
#         "OPTIONS": {
#             "context_processors": [
#                 "django.template.context_processors.request",
#                 "django.template.context_processors.debug",
#                 "django.contrib.auth.context_processors.auth",
#                 "django.contrib.messages.context_processors.messages",
#             ],
#         },
#     },
# ]


# # WSGI / ASGI
# WSGI_APPLICATION = "codesync.wsgi.application"
# ASGI_APPLICATION = "codesync.asgi.application"


# # Database
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / "db.sqlite3",
#     }
# }


# # Password Validation
# AUTH_PASSWORD_VALIDATORS = [
#     {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
#     {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
#     {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
#     {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
# ]


# # Internationalization
# LANGUAGE_CODE = "en-us"
# TIME_ZONE = "Asia/Kolkata"
# USE_I18N = True
# USE_TZ = True


# # Static Files
# STATIC_URL = "/static/"
# STATIC_ROOT = BASE_DIR / "staticfiles"
# # Only add the "static" folder if it exists (removes the W004 warning)
# STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []

# # Uploaded files
# MEDIA_URL = "/media/"
# MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# # Upload limits
# FILE_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024   # bigger files are streamed to a temp file
# DATA_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024
# MAX_UPLOAD_SIZE = 250 * 1024 * 1024


# # Django Channels
# # In-memory is fine while the app runs as ONE process (as in the deploy guide).
# CHANNEL_LAYERS = {
#     "default": {
#         "BACKEND": "channels.layers.InMemoryChannelLayer",
#     }
# }

# # Default Primary Key
# DEFAULT_AUTO_FIELD = "django.db.models.AutoField"



import os
from pathlib import Path

from decouple import config, Csv
import dj_database_url

# Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# ==========================
# SECURITY (values come from the .env file)
# ==========================
SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)

# Example in .env:  ALLOWED_HOSTS=codesync.example.com,127.0.0.1,localhost
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="127.0.0.1,localhost", cast=Csv())
RENDER_HOST = os.environ.get("RENDER_EXTERNAL_HOSTNAME")  # set by Render, e.g. codesync.onrender.com
if RENDER_HOST:
    ALLOWED_HOSTS.append(RENDER_HOST)

# Needed for login/signup forms when the site runs on https://
# Example in .env:  CSRF_TRUSTED_ORIGINS=https://codesync.example.com
CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", default="", cast=Csv())
if RENDER_HOST:
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_HOST}")

# Behind Nginx with HTTPS: trust the header Nginx sets so Django knows the request was secure
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
if not DEBUG:
    SESSION_COOKIE_SECURE = config("SECURE_COOKIES", default=True, cast=bool)
    CSRF_COOKIE_SECURE = config("SECURE_COOKIES", default=True, cast=bool)

AUTH_USER_MODEL = "editor.User"

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
]


# Application Definition
INSTALLED_APPS = [
    # Third Party
    "daphne",
    "channels",

    # Django Apps
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Local Apps
    "editor",

    "anymail",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",   # serves CSS/JS on the server (no Nginx needed)
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "codesync.urls"


# ==========================
# EMAIL (values come from the .env file)
# ==========================
# On the free cloud host, SMTP ports are blocked, so email goes through Brevo's web API.
# On your laptop (no BREVO_API_KEY in .env) it keeps using normal SMTP.
BREVO_API_KEY = config("BREVO_API_KEY", default="")
if BREVO_API_KEY:
    EMAIL_BACKEND = "anymail.backends.brevo.EmailBackend"
    ANYMAIL = {"BREVO_API_KEY": BREVO_API_KEY}
else:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"

EMAIL_HOST = config("EMAIL_HOST", default="smtp3.netcore.co.in")
EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)

EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
EMAIL_TIMEOUT = 20  # seconds; don't let a slow mail server hang the page

# The address emails come from. With Brevo this must be a sender you verified in Brevo.
DEFAULT_FROM_EMAIL = f"CodeSync <{config('FROM_EMAIL', default=EMAIL_HOST_USER)}>"


# Templates
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.debug",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# WSGI / ASGI
WSGI_APPLICATION = "codesync.wsgi.application"
ASGI_APPLICATION = "codesync.asgi.application"


# Database
# Laptop: SQLite file. Server: set DATABASE_URL (free Postgres from Neon) in the host's settings.
DATABASES = {
    "default": dj_database_url.parse(
        config("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
        conn_max_age=600,
    )
}


# Password Validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True


# Static Files
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
# Only add the "static" folder if it exists (removes the W004 warning)
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []

# Uploaded files
MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# Laptop: files go to the media/ folder.
# Server: the free host deletes its disk on every restart, so files go to Backblaze B2 instead
# (turned on automatically when B2_BUCKET is set).
B2_BUCKET = config("B2_BUCKET", default="")
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
if B2_BUCKET:
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": B2_BUCKET,
            "endpoint_url": config("B2_ENDPOINT"),          # e.g. https://s3.us-east-005.backblazeb2.com
            "access_key": config("B2_KEY_ID"),
            "secret_key": config("B2_APPLICATION_KEY"),
            "region_name": config("B2_REGION", default=None),
            "querystring_auth": True,      # private bucket; links are signed...
            "querystring_expire": 3600,    # ...and work for 1 hour after the page is opened
            "file_overwrite": False,
            "default_acl": None,
            "signature_version": "s3v4",
        },
    }
# Upload limits
FILE_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024   # bigger files are streamed to a temp file
DATA_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024
MAX_UPLOAD_SIZE = 250 * 1024 * 1024


# Django Channels
# In-memory is fine while the app runs as ONE process (as in the deploy guide).
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer",
    }
}

# Default Primary Key
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"