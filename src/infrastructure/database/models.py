from sqlalchemy import Column, String, DateTime, Text, Float, Integer, Enum, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from .connection import Base


class UserModel(Base):
    """Modelo SQLAlchemy para usuários"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    cpf = Column(String(11), unique=True, nullable=False, index=True)
    phone = Column(String(11), nullable=False)
    
    # Endereço
    street = Column(String(200), nullable=False)
    number = Column(String(20), nullable=False)
    complement = Column(String(100), nullable=True)
    neighborhood = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(2), nullable=False)
    zip_code = Column(String(8), nullable=False)
    
    password_hash = Column(String(255), nullable=False)
    status = Column(Enum('active', 'inactive', 'suspended', name='user_status'), 
                   default='active', nullable=False)
    last_login = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)


class PropertyModel(Base):
    """Modelo SQLAlchemy para imóveis"""
    __tablename__ = "properties"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    property_type = Column(Enum('apartment', 'house', 'commercial', 'land', 
                                name='property_type'), nullable=False)
    
    # Endereço
    street = Column(String(200), nullable=False)
    number = Column(String(20), nullable=False)
    complement = Column(String(100), nullable=True)
    neighborhood = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    state = Column(String(2), nullable=False)
    zip_code = Column(String(8), nullable=False)
    
    # Preço em centavos para evitar problemas de ponto flutuante
    rent_price_amount = Column(Integer, nullable=False)
    rent_price_currency = Column(String(3), default='BRL', nullable=False)
    
    area_m2 = Column(Float, nullable=False)
    bedrooms = Column(Integer, nullable=False)
    bathrooms = Column(Integer, nullable=False)
    parking_spaces = Column(Integer, nullable=False)
    amenities = Column(Text, nullable=True)  # JSON string
    images = Column(Text, nullable=True)     # JSON string
    
    owner_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    status = Column(Enum('available', 'rented', 'maintenance', 'unavailable', 
                        name='property_status'), default='available', nullable=False)
    
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)


class RentalModel(Base):
    """Modelo SQLAlchemy para aluguéis"""
    __tablename__ = "rentals"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    property_id = Column(String, ForeignKey('properties.id'), nullable=False, index=True)
    tenant_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    landlord_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    
    # Valores em centavos
    monthly_rent_amount = Column(Integer, nullable=False)
    monthly_rent_currency = Column(String(3), default='BRL', nullable=False)
    deposit_amount = Column(Integer, nullable=False)
    deposit_currency = Column(String(3), default='BRL', nullable=False)
    
    status = Column(Enum('pending', 'active', 'cancelled', 'completed', 
                        name='rental_status'), default='pending', nullable=False)
    
    contract_signed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    cancellation_reason = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)


class EventLogModel(Base):
    """Modelo SQLAlchemy para logs de eventos"""
    __tablename__ = "event_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    # Metadados principais
    source = Column(String(100), nullable=False, index=True)
    action = Column(String(50), nullable=False, index=True)
    entity_type = Column(String(100), nullable=True, index=True)
    entity_id = Column(String, nullable=True, index=True)
    actor_user_id = Column(String, ForeignKey('users.id'), nullable=True, index=True)
    description = Column(Text, nullable=True)
    changes = Column(Text, nullable=True)   # JSON string
    metadata_json = Column(Text, nullable=True)  # JSON string
    request_id = Column(String(100), nullable=True, index=True)

    # Datas
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
