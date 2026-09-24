from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app, get_db
from app.database import Base
from app.models import Item, Specification, WorkCenter, Operation

# Тестовая БД в памяти
# Для in-memory sqlite нужно использовать StaticPool, чтобы таблица сохранялась между коннектами
from sqlalchemy.pool import StaticPool
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def setup_test_data():
    db = TestingSessionLocal()

    # 1. Номенклатура
    wheel = Item(name="Колесо", is_assembly=False)
    frame = Item(name="Рама", is_assembly=False)
    bike = Item(name="Велосипед", is_assembly=True)
    db.add_all([wheel, frame, bike])
    db.commit()

    # 2. Спецификация: 1 велосипед = 2 колеса + 1 рама
    db.add(Specification(parent_id=bike.id, child_id=wheel.id, quantity=2))
    db.add(Specification(parent_id=bike.id, child_id=frame.id, quantity=1))
    db.commit()

    # 3. Рабочие центры
    assembly_line = WorkCenter(name="Линия сборки")
    welding = WorkCenter(name="Сварка")
    db.add_all([assembly_line, welding])
    db.commit()

    # 4. Техпроцессы (операции)
    # Сварка рамы: 30 минут
    db.add(Operation(item_id=frame.id, work_center_id=welding.id, time_minutes=30))
    # Сборка колеса: 10 минут
    db.add(Operation(item_id=wheel.id, work_center_id=assembly_line.id, time_minutes=10))
    # Финальная сборка велосипеда: 60 минут
    db.add(Operation(item_id=bike.id, work_center_id=assembly_line.id, time_minutes=60))
    db.commit()
    db.close()

def test_dashboard():
    response = client.get("/")
    assert response.status_code == 200
    assert "Обзор системы планирования (ЕСКД)" in response.text

def test_workload_calculation():
    # Инициализация тестовых данных
    setup_test_data()

    # Ищем ID велосипеда
    db = TestingSessionLocal()
    bike = db.query(Item).filter(Item.name == "Велосипед").first()
    db.close()

    # Запрашиваем расчет для 10 велосипедов
    response = client.get(f"/workload?plan_item_id={bike.id}&plan_quantity=10")
    assert response.status_code == 200

    # Ожидаемая нагрузка:
    # 10 велосипедов * 60 мин = 600 мин (Сборка)
    # 10 рам * 1 шт * 30 мин = 300 мин (Сварка)
    # 10 велосипедов * 2 колеса * 10 мин = 200 мин (Сборка)
    # Итого: Сборка = 800 мин, Сварка = 300 мин

    text = response.text
    # Проверяем, что в HTML есть наши рабочие центры и цифры
    assert "800.0" in text
    assert "300.0" in text
    assert "Линия сборки" in text
    assert "Сварка" in text
