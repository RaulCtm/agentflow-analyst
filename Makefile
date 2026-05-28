# =============================================
# AgentFlow Analyst — Makefile
# =============================================

.PHONY: help setup run dev docker-up docker-down docker-logs clean lint test

help: ## Muestra esta ayuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Configuración inicial del proyecto
	@echo "🔧 Configurando AgentFlow Analyst..."
	cp -n .env.example .env || true
	uv sync
	@echo "✅ Setup completo. Edita .env con tu OPENAI_API_KEY"

run: ## Ejecutar en modo desarrollo (sin Docker)
	uv run uvicorn agentflow.main:app --reload --host 0.0.0.0 --port 8000

dev: ## Alias de run
	$(MAKE) run

docker-up: ## Levantar stack completo con Docker
	docker-compose up --build -d
	@echo "🚀 Stack levantado en http://localhost:8000"

docker-down: ## Parar el stack
	docker-compose down

docker-logs: ## Ver logs del agente
	docker-compose logs -f agentflow

docker-rebuild: ## Reconstruir imagen desde cero
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d

clean: ## Limpiar archivos temporales
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	docker-compose down --volumes 2>/dev/null || true

lint: ## Ejecutar linter
	uv run ruff check src/

test: ## Ejecutar tests
	uv run pytest tests/ -v

demo-check: ## Checklist pre-demo
	@echo "🔍 Verificando setup para demo..."
	@docker info > /dev/null 2>&1 && echo "✅ Docker corriendo" || echo "❌ Docker no está corriendo"
	@curl -s http://localhost:8000/health > /dev/null && echo "✅ App respondiendo" || echo "❌ App no responde - ejecuta: make docker-up"
	@test -f .env && echo "✅ .env existe" || echo "❌ .env no existe - ejecuta: cp .env.example .env"
	@grep -q "sk-" .env 2>/dev/null && echo "✅ API key configurada" || echo "❌ Revisa OPENAI_API_KEY en .env"
