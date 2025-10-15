# Sistema de Gestão Imobiliária - DDD em Python

Este é um projeto backend completo usando Domain-Driven Design (DDD) em Python, implementando um sistema de gestão imobiliária com cadastro de usuários, autenticação, cadastro de imóveis e aluguel.

## 🏗️ Arquitetura

O projeto segue os princípios do Domain-Driven Design com Clean Architecture:

```
src/
├── domain/           # Regras de negócio e entidades
├── application/      # Casos de uso e DTOs
├── infrastructure/   # Acesso a dados e serviços externos
└── presentation/     # APIs e interfaces
```

## 🚀 Tecnologias

- **Python 3.11+** - Linguagem principal
- **FastAPI** - Framework web moderno e rápido
- **SQLAlchemy 2.0** - ORM para PostgreSQL
- **PostgreSQL** - Banco de dados relacional
- **Alembic** - Migrations de banco de dados
- **Pydantic** - Validação de dados e serialização
- **JWT** - Autenticação stateless
- **Pytest** - Framework de testes
- **Passlib** - Hash de senhas seguro

## 📋 Funcionalidades

### 👥 Gestão de Usuários
- Cadastro de usuários com validação de CPF brasileiro
- Autenticação JWT
- Ativação/suspensão de contas
- Atualização de perfil

### 🏠 Gestão de Imóveis
- Cadastro de propriedades
- Tipos de imóvel (casa, apartamento, comercial)
- Status de disponibilidade
- Endereços completos

### 💰 Gestão de Aluguéis
- Contratos de aluguel
- Cálculo de valores
- Status de contratos
- Histórico de pagamentos

## 🧱 Componentes da Arquitetura

### Domain Layer (Domínio)
**Value Objects:**
- `Email` - Validação de emails
- `CPF` - Validação com algoritmo brasileiro oficial
- `Phone` - Telefones brasileiros (10-11 dígitos)
- `Money` - Valores monetários com moeda
- `Address` - Endereços com CEP brasileiro

**Entities:**
- `User` - Usuário do sistema
- `Property` - Imóvel/propriedade
- `Rental` - Contrato de aluguel

**Repositories (Interfaces):**
- `UserRepository`
- `PropertyRepository`
- `RentalRepository`

### Application Layer (Aplicação)
**DTOs:**
- Request/Response objects para APIs
- Validação de entrada com Pydantic

**Use Cases:**
- `UserUseCases` - Operações de usuário
- `PropertyUseCases` - Gestão de imóveis
- `RentalUseCases` - Gestão de aluguéis

### Infrastructure Layer (Infraestrutura)
**Database:**
- Modelos SQLAlchemy
- Implementação dos repositórios
- Configuração de conexão

### Presentation Layer (Apresentação)
**API Routes:**
- Endpoints REST com FastAPI
- Autenticação JWT
- Documentação automática (Swagger)

## 🧪 Testes

### Testes Unitários (37 testes)
- ✅ Todas as entidades testadas
- ✅ Todos os value objects testados  
- ✅ Validações de negócio
- ✅ 100% de cobertura do domain layer

### Testes de Integração
- Setup para testes com PostgreSQL
- Mocks de repositórios
- Testes de API endpoints

## 🛠️ Setup do Projeto

### Pré-requisitos
- Python 3.11+
- PostgreSQL
- Poetry ou pip

### Instalação
```bash
# Clone o repositório
git clone <repo-url>
cd python-ddd-oo

# Crie o ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate     # Windows

# Instale as dependências
pip install -r requirements.txt

# Configure o banco de dados
cp .env.example .env
# Edite as variáveis de ambiente

# Execute as migrations
alembic upgrade head
```

### Executar a Aplicação
```bash
# Desenvolvimento
uvicorn src.main:app --reload

# Produção
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### Executar Testes
```bash
# Todos os testes
pytest

# Apenas testes unitários
pytest tests/unit/ -v

# Testes com cobertura
pytest --cov=src tests/
```

## 📚 Documentação da API

Após iniciar a aplicação, acesse:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔒 Autenticação

A API usa JWT (JSON Web Tokens) para autenticação:

1. **Login**: `POST /api/v1/users/login`
2. **Use o token**: Header `Authorization: Bearer <token>`

## 📊 Estrutura do Banco

```sql
-- Usuários
users (
    id UUID PRIMARY KEY,
    name VARCHAR NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    cpf VARCHAR UNIQUE NOT NULL,
    phone VARCHAR,
    password_hash VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    last_login TIMESTAMP
)

-- Imóveis  
properties (
    id UUID PRIMARY KEY,
    title VARCHAR NOT NULL,
    description TEXT,
    property_type VARCHAR NOT NULL,
    price DECIMAL NOT NULL,
    currency VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    owner_id UUID REFERENCES users(id),
    -- address fields
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

-- Aluguéis
rentals (
    id UUID PRIMARY KEY,
    property_id UUID REFERENCES properties(id),
    tenant_id UUID REFERENCES users(id),
    monthly_rent DECIMAL NOT NULL,
    currency VARCHAR NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status VARCHAR NOT NULL,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)
```

## 📝 EventLog Central

O projeto inclui um serviço central de EventLog para coletar todas as ocorrências relevantes do sistema. Isso permite:

- Filtrar e elaborar históricos para auditoria futura.
- Centralizar metadados recorrentes (datas, usuário responsável, ação, mudanças) e enxugar as classes de domínio.

### Entidade e Modelo

- `EventLog` (Domínio): `source`, `action`, `entity_type`, `entity_id`, `actor_user_id`, `description`, `changes`, `metadata`, `request_id`, `created_at`.
- `event_logs` (SQLAlchemy): tabela com índices em `source`, `action`, `entity_type`, `entity_id`, `actor_user_id`, `request_id`.

### API

- `GET /eventlogs` — Lista eventos com filtros:
  - Query params: `entity_type`, `entity_id`, `action`, `actor_user_id`, `source`, `from_datetime`, `to_datetime`, `limit`, `offset`.

Exemplo:

```http
GET /eventlogs?action=update&entity_type=User&limit=50
```

### Integração nos Casos de Uso

`UserUseCases` agora registra eventos automaticamente (criação, atualização, mudança de status, login e alteração de senha). A injeção é opcional e feita via `EventLogDomainService`, sem impactar testes existentes.

### Como criar a tabela

Se você não utiliza Alembic, rode:

```bash
python create_tables.py
```

Com Alembic, gere e aplique uma migration compatível com o `EventLogModel`.

## 🔧 Configuração

### Variáveis de Ambiente
```env
# Database
DATABASE_URL=postgresql://user:password@localhost/dbname

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# App
APP_NAME=Sistema Gestão Imobiliária
DEBUG=True
```

## 🏛️ Princípios DDD Aplicados

1. **Ubiquitous Language** - Linguagem comum entre negócio e código
2. **Bounded Contexts** - Contextos bem definidos (User, Property, Rental)
3. **Entities** - Objetos com identidade única
4. **Value Objects** - Objetos imutáveis sem identidade
5. **Repositories** - Abstração de persistência
6. **Domain Services** - Lógica que não pertence a entidades
7. **Application Services** - Orquestração de casos de uso

## 📈 Métricas de Qualidade

- ✅ **37/37 testes unitários** passando
- ✅ **Clean Architecture** implementada
- ✅ **SOLID principles** aplicados
- ✅ **Value Objects** com validações robustas
- ✅ **Repository Pattern** implementado
- ✅ **DTOs** para isolamento de camadas
- ✅ **Dependency Injection** configurado

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob licença MIT.

## 🏗️ Arquitetura

O projeto segue a arquitetura DDD com as seguintes camadas:

```
src/
├── domain/              # Camada de Domínio
│   ├── entities/        # Entidades do domínio
│   ├── value_objects/   # Objetos de valor
│   ├── repositories/    # Interfaces dos repositórios
│   └── services/        # Serviços de domínio
├── application/         # Camada de Aplicação
│   ├── use_cases/       # Casos de uso
│   └── dto/            # Data Transfer Objects
├── infrastructure/     # Camada de Infraestrutura
│   ├── database/       # Configuração do banco de dados
│   └── repositories/   # Implementações dos repositórios
└── presentation/       # Camada de Apresentação
    └── api/           # Controllers da API REST
```

## 🚀 Funcionalidades

### Gestão de Usuários
- ✅ Cadastro de usuários com validação de CPF e email
- ✅ Autenticação JWT
- ✅ Atualização de perfil
- ✅ Alteração de senha
- ✅ Ativação/desativação de usuários

### Gestão de Imóveis
- ✅ Cadastro de imóveis
- ✅ Busca por localização, tipo e faixa de preço
- ✅ Upload de imagens
- ✅ Gestão de comodidades
- ✅ Status de disponibilidade

### Gestão de Aluguéis
- ✅ Criação de contratos de aluguel
- ✅ Aprovação e cancelamento
- ✅ Extensão de contratos
- ✅ Processamento automático de aluguéis expirados

## 🛠️ Tecnologias Utilizadas

- **Python 3.8+**
- **FastAPI** - Framework web moderno e rápido
- **SQLAlchemy** - ORM para Python
- **PostgreSQL** - Banco de dados relacional
- **Alembic** - Migrations do banco de dados
- **Pydantic** - Validação de dados
- **Passlib** - Hash de senhas
- **JWT** - Autenticação baseada em tokens
- **Pytest** - Framework de testes
- **Docker** - Containerização

## 📋 Pré-requisitos

- Python 3.8 ou superior
- PostgreSQL 12 ou superior
- pip ou poetry para gerenciamento de dependências

## ⚙️ Instalação

1. **Clone o repositório:**
```bash
git clone <repository-url>
cd python-ddd-oo
```

2. **Crie um ambiente virtual:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Configure as variáveis de ambiente:**
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

5. **Execute as migrações do banco:**
```bash
alembic upgrade head
```

6. **Inicie o servidor:**
```bash
python main.py
```

A API estará disponível em `http://localhost:8000`

## 🗄️ Configuração do Banco de Dados

1. **Crie um banco PostgreSQL:**
```sql
CREATE DATABASE real_estate_db;
CREATE USER user WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE real_estate_db TO user;
```

2. **Configure a variável DATABASE_URL no .env:**
```
DATABASE_URL=postgresql://user:password@localhost:5432/real_estate_db
```

## 🧪 Testes

### Executar todos os testes:
```bash
pytest
```

### Executar apenas testes unitários:
```bash
pytest tests/unit/ -v
```

### Executar apenas testes de integração:
```bash
pytest tests/integration/ -v
```

### Executar com coverage:
```bash
pytest --cov=src --cov-report=html
```

## 📊 Estrutura dos Testes

- **Testes Unitários**: Testam componentes isolados (entidades, value objects, serviços)
- **Testes de Integração**: Testam a integração entre camadas (use cases, repositórios)
- **Mocks**: Implementações falsas para testes isolados

## 🔑 Autenticação

A API usa autenticação JWT. Para acessar endpoints protegidos:

1. **Registre um usuário:**
```bash
POST /users/register
```

2. **Faça login:**
```bash
POST /users/login
```

3. **Use o token retornado no header:**
```bash
Authorization: Bearer <your-token>
```

## 📖 Documentação da API

Com o servidor rodando, acesse:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🏛️ Padrões DDD Implementados

### Entidades
- **User**: Representa um usuário do sistema
- **Property**: Representa um imóvel
- **Rental**: Representa um contrato de aluguel

### Value Objects
- **Email**: Validação de email
- **CPF**: Validação de CPF brasileiro
- **Phone**: Formatação de telefone
- **Money**: Representação monetária
- **Address**: Endereço completo

### Repositórios
- Interfaces na camada de domínio
- Implementações na camada de infraestrutura
- Padrão Repository para abstração do acesso a dados

### Serviços de Domínio
- **UserDomainService**: Lógicas complexas de usuário
- **RentalDomainService**: Regras de negócio de aluguel

### Use Cases
- Orquestram as operações da aplicação
- Independentes de frameworks
- Testáveis isoladamente

## 🐳 Docker

Para executar com Docker:

```bash
# Build da imagem
docker build -t real-estate-api .

# Execute o container
docker run -p 8000:8000 --env-file .env real-estate-api
```

## 🔧 Migrações

### Criar uma nova migração:
```bash
alembic revision --autogenerate -m "descrição da migração"
```

### Aplicar migrações:
```bash
alembic upgrade head
```

### Reverter migração:
```bash
alembic downgrade -1
```

## 📝 Exemplos de Uso

### Criar um usuário:
```python
POST /users/register
{
    "name": "João Silva",
    "email": "joao@example.com",
    "cpf": "11144477735",
    "phone": "11987654321",
    "street": "Rua das Flores",
    "number": "123",
    "complement": "Apto 45",
    "neighborhood": "Centro",
    "city": "São Paulo",
    "state": "SP",
    "zip_code": "01234567",
    "password": "password123"
}
```

### Fazer login:
```python
POST /users/login
{
    "email": "joao@example.com",
    "password": "password123"
}
```

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 👥 Autores

- **Seu Nome** - *Desenvolvimento inicial* - [SeuGitHub](https://github.com/seugithub)

## 🙏 Agradecimentos

- Inspirado nos princípios de Domain-Driven Design de Eric Evans
- Arquitetura Clean Architecture de Robert C. Martin
- Padrões de desenvolvimento em Python
