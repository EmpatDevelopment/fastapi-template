.PHONY: isort isort-fix flake8 lint export-req migrate migration migration-downgrade black black-fix ruff ruff-fix lint-fix

PYTHON := $(shell which python)
RUN := $(PYTHON) -m

ifneq (,$(wildcard ./.env))
    include .env
    export
endif

isort:
	$(RUN) isort --check-only app --profile black

black:
	$(RUN) black --check app

black-fix:
	$(RUN) black app

isort-fix:
	$(RUN) isort app

ruff:
	$(RUN) ruff check app

ruff-fix:
	$(RUN) ruff check app --fix

flake8:
	$(RUN) flake8 app --max-line-length=88

lint: isort flake8 ruff

lint-fix: isort-fix ruff-fix

migrate:
	$(RUN) alembic upgrade head

migration:
	$(RUN) alembic revision --autogenerate -m "$(M)"

migration-downgrade:
	$(RUN) alembic downgrade -1

export-req: ## Export requirements.txt
	poetry export -f requirements.txt --with dev --without-hashes -o requirements.txt

DC := docker-compose -f docker/docker-compose.yml

.PHONY: docker-up docker-down docker-build docker-restart docker-logs docker-rebuild

docker-up:
	$(DC) up -d

docker-down:
	$(DC) down

docker-build:
	$(DC) build

docker-restart:
	$(DC) down && $(DC) up -d --build

docker-rebuild:
	$(DC) down && $(DC) build --no-cache && $(DC) up -d

docker-logs:
	$(DC) logs -f

.PHONY: celery-beat celery-worker

celery-worker:
	$(RUN) celery -A shared.celery_app:celery worker --loglevel=info

celery-beat:
	$(RUN) celery -A shared.celery_app:celery beat --loglevel=info