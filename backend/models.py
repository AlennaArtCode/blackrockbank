from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Table, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
import enum
import uuid
from .database import Base

# Tabla de asociación para RBAC (Many-to-Many)
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", String, ForeignKey("users.id")),
    Column("role_id", Integer, ForeignKey("roles.id"))
)

class TransactionType(enum.Enum):
    DEPOSITO = "DEPOSITO"
    RETIRO = "RETIRO"
    PRESTAMO = "PRESTAMO"
    PAGO_NOMINA = "PAGO_NOMINA"

class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    habbo_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    username: Mapped[str] = mapped_column(String)
    credit_score: Mapped[int] = mapped_column(Integer, default=500)
    balance: Mapped[float] = mapped_column(Float, default=0.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime, default=func.now())

    # Relaciones
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    transactions = relationship("Transaction", back_populates="user")
    shifts = relationship("Shift", back_populates="user")

class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True) # Cajero, Auditor, Admin
    
    users = relationship("User", secondary=user_roles, back_populates="roles")

class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"))
    type: Mapped[TransactionType] = mapped_column(Enum(TransactionType))
    amount: Mapped[float] = mapped_column(Float)
    description: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime, default=func.now())

    user = relationship("User", back_populates="transactions")

class Shift(Base):
    __tablename__ = "shifts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"))
    start_time: Mapped[DateTime] = mapped_column(DateTime, default=func.now())
    end_time: Mapped[DateTime] = mapped_column(DateTime, nullable=True)
    total_seconds: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String, default="ACTIVO") # ACTIVO, FINALIZADO

    user = relationship("User", back_populates="shifts")

class MarketState(Base):
    __tablename__ = "market_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    total_liquidity: Mapped[float] = mapped_column(Float, default=1000000.0) # Capital semilla
    total_borrowed: Mapped[float] = mapped_column(Float, default=0.0)
    current_borrow_rate: Mapped[float] = mapped_column(Float, default=0.02)
    current_supply_rate: Mapped[float] = mapped_column(Float, default=0.01)
    updated_at: Mapped[DateTime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
