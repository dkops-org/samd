import os
import datetime

proc_name = "storeatmydoor"
wsgi_app = "app:app"
port = os.getenv("STOREATMYDOOR_PORT") or "5000"
bind = f"127.0.0.1:{port}"
pidfile = f"gunicorn.{port}.pid"
timeout = 120
accesslog = "-"
errorlog = "-"
daemon = False
