#!/usr/bin/env bash
set -euo pipefail
python manage.py migrate --noinput
python manage.py seed_progress
exec waitress-serve --listen="0.0.0.0:${PORT:-8000}" --threads=2 --url-scheme=https config.wsgi:application
