from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.app.database import get_db
from backend.app import models, schemas

app = FastAPI(title="Склад МедСнаб API")

@app.get("/items", response_model=List[schemas.ItemResponse])
def read_items(skip: int = 0, limit: int = 100, category: str = None, search: str = None, db: Session = Depends(get_db)):
    query = db.query(models.Item)
    if category:
        query = query.filter(models.Item.category == category)
    if search:
        query = query.filter(models.Item.name.ilike(f"%{search}%"))
    items = query.offset(skip).limit(limit).all()
    return items

@app.post("/items", response_model=schemas.ItemResponse)
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db)):
    db_item = models.Item(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)

    # Create empty inventory
    inv = models.Inventory(item_id=db_item.id, quantity=0.0)
    db.add(inv)
    db.commit()
    return db_item

@app.post("/transactions", response_model=schemas.TransactionResponse)
def create_transaction(txn: schemas.TransactionCreate, db: Session = Depends(get_db)):
    item = db.query(models.Item).filter(models.Item.id == txn.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    # Update inventory
    inv = db.query(models.Inventory).filter(models.Inventory.item_id == txn.item_id).first()
    if not inv:
        inv = models.Inventory(item_id=txn.item_id, quantity=0.0)
        db.add(inv)

    if txn.operation_type == models.OperationType.IN:
        inv.quantity += txn.quantity
    elif txn.operation_type == models.OperationType.OUT:
        if inv.quantity < txn.quantity:
            raise HTTPException(status_code=400, detail="Not enough stock")
        inv.quantity -= txn.quantity
    elif txn.operation_type == models.OperationType.INV:
        # INV means setting exact stock
        inv.quantity = txn.quantity

    db_txn = models.Transaction(**txn.model_dump())
    db.add(db_txn)
    db.commit()
    db.refresh(db_txn)
    return db_txn

@app.get("/dashboard", response_model=schemas.DashboardSummary)
def get_dashboard(db: Session = Depends(get_db)):
    items = db.query(models.Item).all()
    total_items = len(items)
    low_stock = []
    out_of_stock = []

    for item in items:
        qty = item.inventory.quantity if item.inventory else 0.0
        if qty == 0:
            out_of_stock.append(item)
        elif qty < item.min_stock:
            low_stock.append(item)

    return schemas.DashboardSummary(
        total_items=total_items,
        low_stock_items=low_stock,
        out_of_stock_items=out_of_stock
    )
