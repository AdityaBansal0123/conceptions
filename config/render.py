"""Render-specific production entrypoint."""
import os
host = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if host:
    os.environ.setdefault('DJANGO_ALLOWED_HOSTS', host)
os.environ.setdefault('DJANGO_TRUST_PROXY', '1')
from .production import *
MIDDLEWARE = [MIDDLEWARE[0], 'whitenoise.middleware.WhiteNoiseMiddleware', *MIDDLEWARE[1:]]
STORAGES = {'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
           'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'}}
