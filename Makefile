.PHONY: dev dev-api dev-web install install-api install-web clean stop

# Run both backend and frontend in parallel
dev:
	@echo "Starting development servers..."
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:5173"
	@echo "Press Ctrl+C to stop both servers"
	@trap 'kill 0' INT TERM; \
		poetry run uvicorn api.main:app --reload --port 8000 & \
		cd web && VITE_API_BASE_URL=http://localhost:8000 npm run dev & \
		wait

# Run only the backend
dev-api:
	poetry run uvicorn api.main:app --reload --port 8000

# Run only the frontend
dev-web:
	cd web && VITE_API_BASE_URL=http://localhost:8000 npm run dev

# Install all dependencies
install: install-api install-web

install-api:
	poetry install

install-web:
	cd web && npm install

# Stop any running dev servers (by port)
stop:
	@echo "Stopping servers on ports 8000 and 5173..."
	@-lsof -ti:8000 | xargs kill -9 2>/dev/null || true
	@-lsof -ti:5173 | xargs kill -9 2>/dev/null || true
	@echo "Servers stopped"

# Clean build artifacts
clean:
	rm -rf web/dist web/node_modules/.vite
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
