#!/usr/bin/env python3

import os
import sys
from sqlalchemy import create_engine

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.infrastructure.database.models import Base

def create_tables():
    # Configuração do banco de dados
    database_url = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres123@localhost:5432/real_estate_db"
    )
    
    # Criar engine
    engine = create_engine(database_url)
    
    # Criar todas as tabelas
    print("Criando tabelas no banco de dados...")
    Base.metadata.create_all(bind=engine)
    print("Tabelas criadas com sucesso!")

if __name__ == "__main__":
    create_tables()
