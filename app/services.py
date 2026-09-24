from sqlalchemy.orm import Session
from .models import Item, Specification, Operation, WorkCenter

def get_full_item_structure(db: Session, item_id: int, quantity: float = 1.0):
    """
    Рекурсивно получает состав изделия до деталей с нужным количеством.
    Возвращает список словарей: [{"item": Item, "quantity": total_qty}]
    """
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        return []

    result = []
    # Если это сборочная единица, разворачиваем её
    if item.is_assembly and item.parent_specs:
        for spec in item.parent_specs:
            child_qty = quantity * spec.quantity
            result.extend(get_full_item_structure(db, spec.child_id, child_qty))

    # Добавляем саму текущую деталь/сборку (чтобы учесть операции по сборке и по самой детали)
    result.append({"item": item, "quantity": quantity})

    return result

def calculate_workload(db: Session, plan_item_id: int, plan_quantity: float):
    """
    Рассчитывает нагрузку на рабочие центры для выпуска plan_quantity изделий plan_item_id.
    """
    # 1. Получаем полную структуру (каких деталей и сборок сколько нужно)
    structure = get_full_item_structure(db, plan_item_id, plan_quantity)

    # 2. Собираем время по рабочим центрам
    # Словарь: {work_center_id: {"name": work_center_name, "total_time": total_minutes}}
    workload = {}

    for entry in structure:
        current_item = entry["item"]
        current_qty = entry["quantity"]

        # Получаем операции для данной детали/сборки
        operations = db.query(Operation).filter(Operation.item_id == current_item.id).all()
        for op in operations:
            wc_id = op.work_center_id
            time_needed = op.time_minutes * current_qty

            if wc_id not in workload:
                wc = db.query(WorkCenter).filter(WorkCenter.id == wc_id).first()
                workload[wc_id] = {
                    "name": wc.name if wc else f"WorkCenter #{wc_id}",
                    "total_time": 0
                }

            workload[wc_id]["total_time"] += time_needed

    # Возвращаем в виде списка для удобства
    return list(workload.values())
