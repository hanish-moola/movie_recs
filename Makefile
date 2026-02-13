SHELL := /bin/bash

.PHONY: help infra-up infra-down db-check redis-check backend frontend dev install

POSTGRES_HOST ?= localhost
POSTGRES_PORT ?= 5433
POSTGRES_USER ?= movie_recs
POSTGRES_DB ?= movie_recs
REDIS_HOST ?= localhost
REDIS_PORT ?= 6379

help:
	@echo "Common targets:"
	@echo "  make infra-up       # start Postgres + Redis via docker compose"
	@echo "  make db-check       # verify Postgres is accepting connections"
	@echo "  make redis-check    # verify Redis is responding"
	@echo "  make backend        # run FastAPI server"
	@echo "  make frontend       # run React dev server"
	@echo "  make dev            # run backend + frontend together"
	@echo "  make install        # install Python + web dependencies"

install:
	poetry install
	cd web && npm install

infra-up:
	docker compose up -d

infra-down:
	docker compose down

# Uses pg_isready when available; otherwise prints a hint.
db-check:
	@command -v pg_isready >/dev/null 2>&1 || { \
		echo "pg_isready not found. Install PostgreSQL client tools or use docker compose logs."; \
		exit 1; \
	}
	@pg_isready -h $(POSTGRES_HOST) -p $(POSTGRES_PORT) -U $(POSTGRES_USER) -d $(POSTGRES_DB)

redis-check:
	@command -v redis-cli >/dev/null 2>&1 || { \
		echo "redis-cli not found. Install Redis CLI tools or use docker compose logs."; \
		exit 1; \
	}
	@redis-cli -h $(REDIS_HOST) -p $(REDIS_PORT) ping

backend:
	poetry run uvicorn api.main:app --reload --port 8000

frontend:
	cd web && VITE_API_BASE_URL=http://localhost:8000 npm run dev

# Run both servers (Ctrl+C to stop)
# Uses parallel make jobs; both processes stay in the foreground.
dev:
	@$(MAKE) -j2 backend frontend
