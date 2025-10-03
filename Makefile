# Makefile para gerenciar o projeto Docker

.PHONY: help build up down logs shell test clean dev prod

# Cores para output
GREEN=\033[0;32m
YELLOW=\033[1;33m
RED=\033[0;31m
NC=\033[0m # No Color

help: ## Mostra esta ajuda
	@echo "$(GREEN)Real Estate API - Comandos Docker$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'

build: ## Constrói as imagens Docker
	@echo "$(GREEN)Construindo imagens Docker...$(NC)"
	docker-compose build

dev: ## Inicia o ambiente de desenvolvimento
	@echo "$(GREEN)Iniciando ambiente de desenvolvimento...$(NC)"
	docker-compose -f docker-compose.dev.yml up -d
	@echo "$(GREEN)API disponível em: http://localhost:8000$(NC)"
	@echo "$(GREEN)Documentação: http://localhost:8000/docs$(NC)"
	@echo "$(GREEN)PostgreSQL: localhost:5432$(NC)"

prod: ## Inicia o ambiente de produção
	@echo "$(GREEN)Iniciando ambiente de produção...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)API disponível em: http://localhost:80$(NC)"
	@echo "$(GREEN)Documentação: http://localhost:80/docs$(NC)"

up: ## Inicia todos os serviços
	@echo "$(GREEN)Iniciando serviços...$(NC)"
	docker-compose up -d

down: ## Para todos os serviços
	@echo "$(RED)Parando serviços...$(NC)"
	docker-compose down
	docker-compose -f docker-compose.dev.yml down

stop: ## Para todos os serviços sem remover volumes
	@echo "$(YELLOW)Parando serviços...$(NC)"
	docker-compose stop
	docker-compose -f docker-compose.dev.yml stop

restart: ## Reinicia todos os serviços
	@echo "$(YELLOW)Reiniciando serviços...$(NC)"
	make down
	make up

logs: ## Mostra logs dos serviços
	docker-compose logs -f

logs-api: ## Mostra logs apenas da API
	docker-compose logs -f api

logs-db: ## Mostra logs apenas do banco
	docker-compose logs -f db

shell: ## Acessa shell do container da API
	docker-compose exec api /bin/bash

shell-db: ## Acessa shell do PostgreSQL
	docker-compose exec db psql -U postgres -d real_estate_db

test: ## Executa testes dentro do container
	docker-compose exec api pytest tests/ -v

test-unit: ## Executa apenas testes unitários
	docker-compose exec api pytest tests/unit/ -v

test-integration: ## Executa apenas testes de integração
	docker-compose exec api pytest tests/integration/ -v

migration: ## Executa migrations do Alembic
	docker-compose exec api alembic upgrade head

migration-create: ## Cria nova migration (usar: make migration-create name="description")
	docker-compose exec api alembic revision --autogenerate -m "$(name)"

clean: ## Remove containers, imagens e volumes
	@echo "$(RED)Removendo containers, imagens e volumes...$(NC)"
	docker-compose down -v --rmi all --remove-orphans
	docker-compose -f docker-compose.dev.yml down -v --rmi all --remove-orphans
	docker system prune -f

clean-volumes: ## Remove apenas os volumes
	@echo "$(RED)Removendo volumes...$(NC)"
	docker-compose down -v
	docker-compose -f docker-compose.dev.yml down -v

status: ## Mostra status dos containers
	@echo "$(GREEN)Status dos containers:$(NC)"
	docker-compose ps

health: ## Verifica saúde dos serviços
	@echo "$(GREEN)Verificando saúde dos serviços...$(NC)"
	@curl -f http://localhost:8000/health || echo "$(RED)API não está respondendo$(NC)"
	@docker-compose exec db pg_isready -U postgres || echo "$(RED)PostgreSQL não está pronto$(NC)"

install: ## Instala dependências localmente (para desenvolvimento)
	python -m venv .venv
	.venv/bin/pip install -r requirements.txt

setup: ## Setup inicial completo
	@echo "$(GREEN)Setup inicial do projeto...$(NC)"
	make build
	make dev
	sleep 10
	make migration
	@echo "$(GREEN)Setup concluído! API disponível em http://localhost:8000/docs$(NC)"
