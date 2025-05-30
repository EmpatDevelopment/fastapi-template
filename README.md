🛠 Local Development Guide

This project uses Poetry for dependency management, FastAPI for the backend, and Alembic for database migrations.

📦 Requirements
	•	Python 3.13
	•	Poetry installed with export plugin - https://github.com/python-poetry/poetry-plugin-export
	•	PostgreSQL (or your preferred DB, configured in .env)

⸻

🚀 Setup

# Clone the repo and navigate into the project directory
git clone <your-repo-url>
cd fastapi_template

# Install dependencies using Poetry
poetry install

# Activate the virtual environment
poetry shell

# Copy and edit environment variables
cp .env.example .env

⸻

🧹 Linting & Code Formatting

Run linters:

make lint

Auto-fix code formatting:

make lint-fix

This includes tools like black, isort, flake8, and optionally ruff.

⸻

📦 Export requirements.txt

To export all current dependencies (including dev) to requirements.txt:

make export-req

This uses poetry export -f requirements.txt --with dev --without-hashes -o requirements.txt

⸻

🗃 Database Migrations (Alembic)

Run latest migrations:

make migrate

Create new migration file:

make migration

Rollback last migration:

make migration-downgrade


⸻

🧼 Pre-commit Hooks

To install Git hooks:

pre-commit install

Then they’ll run automatically before each commit (e.g., make lint, make export-req).

You can also run all hooks manually:

pre-commit run --all-files
