from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from backend.app.models import OperationType

class ItemBase(BaseModel):
    name: str
    category: str = "Общее"
    unit: str = "шт"
    base_price: Optional[float] = None
    min_stock: float = 1.0

class ItemCreate(ItemBase):
    pass

class InventorySchema(BaseModel):
    quantity: float
    model_config = ConfigDict(from_attributes=True)

class ItemResponse(ItemBase):
    id: int
    inventory: Optional[InventorySchema] = None
    model_config = ConfigDict(from_attributes=True)

class TransactionCreate(BaseModel):
    item_id: int
    operation_type: OperationType
    quantity: float
    price: Optional[float] = None

class TransactionResponse(TransactionCreate):
    id: int
    timestamp: datetime
    model_config = ConfigDict(from_attributes=True)

class DashboardSummary(BaseModel):
    total_items: int
    low_stock_items: List[ItemResponse]
    out_of_stock_items: List[ItemResponse]
