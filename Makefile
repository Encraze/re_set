.PHONY: dev test lint smoke migrate functional

# Start the whole stack on http://localhost/ (Mailpit on http://localhost:8025/).
dev:
	sh scripts/local-secrets.sh && docker compose up --build --wait

# Unit tests with coverage for the API and the web client.
test:
	uv run pytest tests/unit --cov=portal --cov-report=term --cov-report=xml:coverage.xml && npm --prefix web run test:coverage

# Ruff, mypy, ESLint and the TypeScript checker.
lint:
	uv run ruff check . && uv run ruff format --check . && uv run mypy src && npm --prefix web run lint && npm --prefix web run type-check

# Build the images, start the stack, probe it through the proxy, tear it down.
smoke:
	sh scripts/smoke.sh

# Apply the database migrations to the head revision.
migrate:
	sh scripts/migrate.sh upgrade head

# Functional tests in Chromium. Select criteria with: make functional AC="AC_0001_1 AC_0001_2"
functional:
	sh scripts/functional.sh $(AC)
