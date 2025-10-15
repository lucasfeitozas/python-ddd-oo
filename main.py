from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from src.infrastructure.database.connection import get_db, engine, Base
from src.infrastructure.repositories.sqlalchemy_user_repository import SQLAlchemyUserRepository
from src.infrastructure.repositories.sqlalchemy_property_repository import SQLAlchemyPropertyRepository
from src.infrastructure.repositories.sqlalchemy_rental_repository import SQLAlchemyRentalRepository
from src.presentation.api.user_routes import router as user_router
from src.presentation.api.property_routes import router as property_router
from src.presentation.api.rental_routes import router as rental_router
from src.presentation.api.eventlog_routes import router as eventlog_router

# Cria as tabelas (comentado para usar script manual)
# Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Real Estate API",
    description="API para sistema de gestão imobiliária usando DDD",
    version="1.0.0"
)

# Configuração CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency para repositórios
def get_user_repository(db: Session = Depends(get_db)) -> SQLAlchemyUserRepository:
    return SQLAlchemyUserRepository(db)

def get_property_repository(db: Session = Depends(get_db)) -> SQLAlchemyPropertyRepository:
    return SQLAlchemyPropertyRepository(db)

def get_rental_repository(db: Session = Depends(get_db)) -> SQLAlchemyRentalRepository:
    return SQLAlchemyRentalRepository(db)

# Rotas
app.include_router(user_router)
app.include_router(property_router)
app.include_router(rental_router)
app.include_router(eventlog_router)

@app.get("/")
async def root():
    return {"message": "Real Estate API - DDD Architecture"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
