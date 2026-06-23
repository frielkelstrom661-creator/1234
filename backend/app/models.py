from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
import datetime
import enum
from backend.app.database import Base

class OperationType(str, enum.Enum):
    IN = "IN"    # Приемка
    OUT = "OUT"  # Списание
    INV = "INV"  # Инвентаризация

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    category = Column(String, index=True, default="Общее")
    unit = Column(String, default="шт")
    base_price = Column(Float, nullable=True)
    min_stock = Column(Float, default=1.0) # Порог для алерта

    inventory = relationship("Inventory", back_populates="item", uselist=False)
    transactions = relationship("Transaction", back_populates="item")

class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"), unique=True)
    quantity = Column(Float, default=0.0)

    item = relationship("Item", back_populates="inventory")

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"))
    operation_type = Column(Enum(OperationType), nullable=False)
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    item = relationship("Item", back_populates="transactions")
