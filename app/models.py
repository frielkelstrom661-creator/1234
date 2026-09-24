from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .database import Base

class Item(Base):
    """Номенклатура: может быть деталью, сборочной единицей или материалом"""
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    designation = Column(String, index=True) # Обозначение по ЕСКД
    is_assembly = Column(Boolean, default=False) # Сборочная единица?

    # Связи для спецификации (состав изделия)
    # parent_specs - где эта номенклатура выступает как родитель (в какие спецификации она входит как сборка)
    parent_specs = relationship("Specification", foreign_keys="[Specification.parent_id]", back_populates="parent")
    # child_specs - где эта номенклатура выступает как компонент (куда она входит)
    child_specs = relationship("Specification", foreign_keys="[Specification.child_id]", back_populates="child")

    # Операции для детали/сборки
    operations = relationship("Operation", back_populates="item")

class Specification(Base):
    """Спецификация (Состав изделия)"""
    __tablename__ = "specifications"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    child_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    quantity = Column(Float, nullable=False, default=1.0) # Количество на 1 сборку

    parent = relationship("Item", foreign_keys=[parent_id], back_populates="parent_specs")
    child = relationship("Item", foreign_keys=[child_id], back_populates="child_specs")

class WorkCenter(Base):
    """Рабочий центр / Оборудование"""
    __tablename__ = "work_centers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)

    operations = relationship("Operation", back_populates="work_center")

class Operation(Base):
    """Технологическая операция (маршрутная карта)"""
    __tablename__ = "operations"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    work_center_id = Column(Integer, ForeignKey("work_centers.id"), nullable=False)
    order = Column(Integer, default=1) # Порядковый номер операции
    time_minutes = Column(Float, nullable=False) # Норма времени в минутах

    item = relationship("Item", back_populates="operations")
    work_center = relationship("WorkCenter", back_populates="operations")
