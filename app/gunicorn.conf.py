"""
Gunicorn configuration with OpenTelemetry initialization.
Telemetry is initialized in each worker via post_fork hook.
"""

import os

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes
workers = int(os.getenv("GUNICORN_WORKERS", "2"))
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 5

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Process naming
proc_name = "polls"


def post_fork(server, worker):
    """
    Initialize OpenTelemetry in each worker process.
    This is called after each worker is forked by gunicorn.
    """
    from mysite.telemetry import init_telemetry
    init_telemetry()
