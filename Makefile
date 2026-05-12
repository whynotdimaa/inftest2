.PHONY: install run migrate worker beat test

install:
	pip install -e ".[dev]"

run:
	uvicorn app.main:app --reload

migrate:
	alembic upgrade head

migration:
	alembic revision --autogenerate -m "$(name)"

worker:
	celery -A app.worker.celery_app worker --loglevel=info

beat:
	celery -A app.worker.celery_app beat --loglevel=info

test:
	pytest -v

docker-up:
	docker compose up --build

docker-down:
	docker compose down
