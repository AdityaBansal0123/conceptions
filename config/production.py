"""Production settings: explicitly select with DJANGO_SETTINGS_MODULE."""
from .settings import *
from django.core.exceptions import ImproperlyConfigured

DEBUG = False
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5:
    raise ImproperlyConfigured('Set a unique DJANGO_SECRET_KEY of at least 50 characters.')
ALLOWED_HOSTS = [v.strip() for v in os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',') if v.strip()]
if not ALLOWED_HOSTS or '*' in ALLOWED_HOSTS:
    raise ImproperlyConfigured('Set explicit DJANGO_ALLOWED_HOSTS.')
if os.environ.get('DATABASE_URL'):
    import dj_database_url
    DATABASES = {'default': dj_database_url.parse(os.environ['DATABASE_URL'], conn_max_age=60)}
    if DATABASES['default']['ENGINE'] != 'django.db.backends.postgresql':
        raise ImproperlyConfigured('Production requires PostgreSQL.')
    DATABASES['default'].setdefault('OPTIONS', {})['sslmode'] = 'verify-full'
else:
    DATABASES = {'default': {'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ['PGDATABASE'], 'USER': os.environ['PGUSER'],
        'PASSWORD': os.environ['PGPASSWORD'], 'HOST': os.environ['PGHOST'],
        'PORT': os.environ.get('PGPORT', '5432'), 'CONN_MAX_AGE': 60,
        'OPTIONS': {'sslmode': os.environ.get('PGSSLMODE', 'verify-full')}}}
import certifi
DATABASES['default'].setdefault('OPTIONS', {})['sslrootcert'] = certifi.where()
STATIC_ROOT = BASE_DIR / 'staticfiles'
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
# Only enable behind a trusted proxy that strips client-supplied forwarded headers.
if os.environ.get('DJANGO_TRUST_PROXY') == '1':
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
