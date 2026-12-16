import os, datetime
###
proc_name="samd"
wsgi_app="app:app"
bind=f"0.0.0.0:{os.getenv('SAMD_PORT') or 5000}"
pidfile=f"gunicorn.{os.getenv('SAMD_PORT') or 5000}.pid"
timeout=6000
disable_redirect_access_to_syslog=True
tm_now = datetime.datetime.now(datetime.timezone.utc)
accesslog=f"{tm_now.strftime('%F')}.{os.getenv('SAMD_PORT') or 5000}.gunicorn.log.access.log"
errorlog=f"{tm_now.strftime('%F')}.{os.getenv('SAMD_PORT') or 5000}.guincorn.log.error.log"
daemon=True
