PYTHON=python
PIP=pip
NPM=npm

.PHONY: backend-install frontend-install install backend-dev frontend-dev dev test

backend-install:
	cd backend && $(PIP) install -r requirements.txt

frontend-install:
	cd frontend && $(NPM) install

install: backend-install frontend-install

backend-dev:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend-dev:
	cd frontend && $(NPM) run dev

test:
	cd backend && pytest
