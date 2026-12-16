all: help

PORT?=5000
PYTHON?=./.venv3/bin/python3
GUNICORN?=./.venv3/bin/gunicorn

help:
	@echo "Usage: make install | run | start [PORT=5000] | stop [PORT=5000] | status"

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) app.py

start:
	STOREATMYDOOR_PORT=$(PORT) $(GUNICORN) --config gunicorn.conf.py --daemon

stop:
	@if [ -e gunicorn.$(PORT).pid ]; then kill $$(cat gunicorn.$(PORT).pid); else echo "No PID file for port $(PORT)"; fi

status:
	@if [ -e gunicorn.$(PORT).pid ]; then ps -fp $$(cat gunicorn.$(PORT).pid); else echo "No PID file for port $(PORT)"; fi
