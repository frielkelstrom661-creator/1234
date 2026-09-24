from typing import Optional
from fastapi import FastAPI, Request, Depends, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, joinedload

from .database import get_db
from .models import Item, WorkCenter, Specification
from .services import calculate_workload

app = FastAPI(title="Система планирования производства ЕСКД")

# Подключение статики и шаблонов
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.get("/items")
def get_items(request: Request, db: Session = Depends(get_db)):
    items = db.query(Item).all()
    context = {"request": request, "title": "Номенклатура", "items": items}
    return templates.TemplateResponse(request, "items.html", context)

@app.post("/items")
def create_item(
    name: str = Form(...),
    designation: str = Form(""),
    is_assembly: bool = Form(False),
    db: Session = Depends(get_db)
):
    new_item = Item(name=name, designation=designation, is_assembly=is_assembly)
    db.add(new_item)
    db.commit()
    return RedirectResponse(url="/items", status_code=303)

@app.get("/specifications")
def get_specifications(request: Request, db: Session = Depends(get_db)):
    all_items = db.query(Item).all()
    assemblies = db.query(Item).filter(Item.is_assembly == True).all()
    specifications = db.query(Specification).options(joinedload(Specification.parent), joinedload(Specification.child)).all()

    context = {
        "request": request,
        "title": "Спецификации",
        "all_items": all_items,
        "assemblies": assemblies,
        "specifications": specifications
    }
    return templates.TemplateResponse(request, "specifications.html", context)

@app.post("/specifications")
def create_specification(
    parent_id: int = Form(...),
    child_id: int = Form(...),
    quantity: float = Form(...),
    db: Session = Depends(get_db)
):
    spec = Specification(parent_id=parent_id, child_id=child_id, quantity=quantity)
    db.add(spec)
    db.commit()
    return RedirectResponse(url="/specifications", status_code=303)

@app.get("/workload")
def get_workload(
    request: Request,
    plan_item_id: Optional[int] = None,
    plan_quantity: Optional[float] = None,
    db: Session = Depends(get_db)
):
    assemblies = db.query(Item).filter(Item.is_assembly == True).all()
    workload_data = None

    if plan_item_id is not None and plan_quantity is not None:
        workload_data = calculate_workload(db, plan_item_id, plan_quantity)

    context = {
        "request": request,
        "title": "Расчет нагрузки",
        "assemblies": assemblies,
        "workload": workload_data
    }
    return templates.TemplateResponse(request, "workload.html", context)

@app.get("/")
def read_root(request: Request, db: Session = Depends(get_db)):
    items_count = db.query(Item).count()
    assemblies_count = db.query(Item).filter(Item.is_assembly == True).count()
    work_centers_count = db.query(WorkCenter).count()

    context = {
        "request": request,
        "title": "Дашборд",
        "items_count": items_count,
        "assemblies_count": assemblies_count,
        "work_centers_count": work_centers_count
    }
    return templates.TemplateResponse(request, "dashboard.html", context)
