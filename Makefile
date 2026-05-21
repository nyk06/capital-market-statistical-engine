install:
	pip install -e ".[dev]"

test:
	pytest -q

run:
	uvicorn app.main:app --reload

lint:
	ruff check app tests

format:
	ruff format app tests
