.PHONY: install format lint test run migrate seed

install:
	pip install -e ".[dev]"
	# или: pip install -r requirements.txt

format:
	isort app tests
	black app tests

lint:
	flake8 app tests
	black --check app tests
	isort --check-only app tests

test:
	pytest -v

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port $${PORT:-8001}

migrate:
	alembic upgrade head

seed:
	python3 -m app.scripts.seed_tables
