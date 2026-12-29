"""
WSGI config for mysite project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/2.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")

# Initialize OpenTelemetry (also called in gunicorn.conf.py post_fork for worker processes)
from mysite.telemetry import init_telemetry
init_telemetry()

application = get_wsgi_application()
