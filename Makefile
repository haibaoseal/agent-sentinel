PYTHON ?= python

.PHONY: install dev api-dev web-dev dev-api dev-web test lint format eval check-memory demo-seed demo-reset docker-up docker-down docker-reset health final-check clean

install:
	$(PYTHON) -m pip install -e ".[dev]"
	cd apps/web && npm install

dev:
	$(PYTHON) scripts/dev.py

api-dev:
	$(PYTHON) -m uvicorn app.main:app --app-dir apps/api --reload --host 0.0.0.0 --port 8000

web-dev:
	cd apps/web && npm run dev -- --hostname 0.0.0.0 --port 3000

dev-api: api-dev

dev-web: web-dev

test:
	$(PYTHON) -m pytest apps/api/app/tests

lint:
	$(PYTHON) -m ruff check apps/api/app scripts

format:
	$(PYTHON) -m ruff format apps/api/app scripts

eval:
	$(PYTHON) -m app.evals.runner

check-memory:
	$(PYTHON) scripts/check_project_memory.py

demo-seed:
	$(PYTHON) -m app.demo.seed

demo-reset:
	$(PYTHON) -m app.demo.reset

docker-up:
	docker compose up --build

docker-down:
	docker compose down

docker-reset:
	docker compose down -v
	docker compose up --build

health:
	$(PYTHON) scripts/healthcheck.py

final-check:
	$(PYTHON) scripts/final_smoke_test.py
	$(MAKE) check-memory
	$(MAKE) test
	$(MAKE) eval

clean:
	$(PYTHON) -c "import shutil, pathlib; [shutil.rmtree(p, ignore_errors=True) for p in ['.pytest_cache','.ruff_cache','eval_reports']]; [p.unlink() for p in pathlib.Path('.').glob('*.db')]"
