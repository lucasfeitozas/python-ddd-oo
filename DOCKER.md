# 🐳 Guia Docker - Sistema de Gestão Imobiliária

Este guia explica como executar o projeto usando Docker e Docker Compose.

## 📋 Pré-requisitos

- Docker 20.0+
- Docker Compose 2.0+
- Make (opcional, para usar comandos simplificados)

## 🚀 Início Rápido

### 1. Setup Inicial Completo
```bash
# Clona o repositório
git clone <repo-url>
cd python-ddd-oo

# Setup automático (recomendado)
make setup
```

### 2. Desenvolvimento
```bash
# Inicia ambiente de desenvolvimento
make dev

# Ou manualmente:
docker-compose -f docker-compose.dev.yml up -d
```

### 3. Produção
```bash
# Inicia ambiente de produção
make prod

# Ou manualmente:
docker-compose up -d
```

## 🛠️ Comandos Úteis

### Gerenciamento de Containers
```bash
make build          # Constrói as imagens
make up             # Inicia serviços
make down           # Para e remove containers
make restart        # Reinicia todos os serviços
make status         # Mostra status dos containers
```

### Logs e Monitoramento
```bash
make logs           # Logs de todos os serviços
make logs-api       # Logs apenas da API
make logs-db        # Logs apenas do banco
make health         # Verifica saúde dos serviços
```

### Desenvolvimento
```bash
make shell          # Acessa shell do container da API
make shell-db       # Acessa shell do PostgreSQL
make test           # Executa todos os testes
make test-unit      # Executa testes unitários
```

### Banco de Dados
```bash
make migration              # Executa migrations
make migration-create name="nova_tabela"  # Cria nova migration
```

### Limpeza
```bash
make clean          # Remove tudo (containers, imagens, volumes)
make clean-volumes  # Remove apenas volumes
```

## 🏗️ Arquitetura dos Containers

### Desenvolvimento (`docker-compose.dev.yml`)
```
┌─────────────────┐    ┌─────────────────┐
│   FastAPI       │    │   PostgreSQL    │
│   (Port 8000)   │────│   (Port 5432)   │
│   + Hot Reload  │    │   + Dev Data    │
└─────────────────┘    └─────────────────┘
```

### Produção (`docker-compose.yml`)
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     Nginx       │    │    FastAPI      │    │   PostgreSQL    │
│   (Port 80)     │────│   (Port 8000)   │────│   (Port 5432)   │
│  Load Balancer  │    │   + Gunicorn    │    │  + Persistent   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                ┌─────────────────┐
                                │     Redis       │
                                │   (Port 6379)   │
                                │    Cache        │
                                └─────────────────┘
```

## 🔧 Configuração

### Variáveis de Ambiente

**Desenvolvimento (`.env`):**
```env
DATABASE_URL=postgresql://postgres:postgres123@db:5432/real_estate_db
SECRET_KEY=dev-secret-key-123456789
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=True
```

**Produção (docker-compose.yml):**
```env
DATABASE_URL=postgresql://postgres:postgres123@db:5432/real_estate_db
SECRET_KEY=your-super-secret-key-change-in-production-123456789
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
REDIS_URL=redis://redis:6379
```

### Volumes

**Desenvolvimento:**
- `./:/app` - Code hot reload
- `postgres_data_dev:/var/lib/postgresql/data` - Dados do banco

**Produção:**
- `postgres_data:/var/lib/postgresql/data` - Dados persistentes
- `redis_data:/data` - Cache Redis
- `./ssl:/etc/nginx/ssl` - Certificados SSL

## 🌐 Endpoints Disponíveis

### Desenvolvimento
- **API**: http://localhost:8000
- **Documentação**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **PostgreSQL**: localhost:5432

### Produção
- **API**: http://localhost:80
- **Documentação**: http://localhost:80/docs
- **Health Check**: http://localhost:80/health
- **PostgreSQL**: localhost:5432 (interno)
- **Redis**: localhost:6379 (interno)

## 📊 Monitoramento

### Health Checks
```bash
# Verifica saúde da API
curl http://localhost:8000/health

# Verifica PostgreSQL
docker-compose exec db pg_isready -U postgres

# Verifica Redis (produção)
docker-compose exec redis redis-cli ping
```

### Logs
```bash
# Logs em tempo real
docker-compose logs -f

# Logs de um serviço específico
docker-compose logs -f api
docker-compose logs -f db
docker-compose logs -f nginx
```

## 🔒 Segurança

### Desenvolvimento
- Senhas padrão (não usar em produção)
- Debug habilitado
- CORS liberado para todos os origins

### Produção
- **IMPORTANTE**: Alterar todas as senhas padrão
- Rate limiting configurado (10 req/s)
- Headers de segurança no Nginx
- SSL/TLS recomendado (configure certificados)

## 🐛 Troubleshooting

### Container não inicia
```bash
# Verifica logs
docker-compose logs api

# Reconstrói imagem
docker-compose build --no-cache api
```

### Banco não conecta
```bash
# Verifica se PostgreSQL está rodando
docker-compose ps db

# Testa conexão
docker-compose exec db pg_isready -U postgres
```

### Porta já em uso
```bash
# Verifica quem está usando a porta
lsof -i :8000
lsof -i :5432

# Muda a porta no docker-compose.yml
ports:
  - "8001:8000"  # Muda para porta 8001
```

### Reset completo
```bash
# Remove tudo e recomeça
make clean
make setup
```

## 📈 Performance

### Desenvolvimento
- Hot reload habilitado
- Volumes montados para development
- Single worker process

### Produção
- Multi-worker Gunicorn
- Nginx reverse proxy
- Redis caching
- Gzip compression
- Connection pooling

## 🔄 CI/CD

### Build da Imagem
```dockerfile
# Multi-stage build para otimização
FROM python:3.11-slim as builder
# ... dependências de build

FROM python:3.11-slim as runtime
# ... aplicação final
```

### Deploy
```bash
# Build para produção
docker build -t real-estate-api:latest .

# Push para registry
docker tag real-estate-api:latest registry.com/real-estate-api:latest
docker push registry.com/real-estate-api:latest
```

## 🆘 Comandos de Emergência

```bash
# Para tudo imediatamente
docker kill $(docker ps -q)

# Remove containers órfãos
docker container prune -f

# Limpa sistema completo
docker system prune -a --volumes -f

# Restart do Docker
sudo systemctl restart docker
```
