.PHONY: install test lint format typecheck api docker-up docker-down
install:
	pip install -e '.[dev]'
test:
	pytest --cov=cila --cov-report=term-missing
lint:
	ruff check .
format:
	ruff format .
typecheck:
	mypy src/cila
api:
	uvicorn cila.api:app --reload
docker-up:
	docker compose up --build -d
docker-down:
	docker compose down
