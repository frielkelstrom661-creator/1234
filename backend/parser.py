import pandas as pd
import math
from backend.app.database import SessionLocal
from backend.app.models import Item, Inventory, Transaction, OperationType
import re

def clean_price(val):
    if pd.isna(val):
        return None
    val_str = str(val).strip()
    # If it's a split price like 500/550, take the first one
    if "/" in val_str:
        val_str = val_str.split("/")[0]
    # Remove non-numeric chars except dot/comma
    val_str = re.sub(r'[^\d\.,]', '', val_str)
    val_str = val_str.replace(',', '.')
    try:
        return float(val_str)
    except ValueError:
        return None

def determine_category(name):
    name_lower = str(name).lower()
    if any(kw in name_lower for kw in ['пакеты', 'марля', 'ветошь', 'валики']):
        return "Расходники"
    if any(kw in name_lower for kw in ['авансепт', 'аксиат', 'дез']):
        return "Дезинфекция"
    if any(kw in name_lower for kw in ['файл', 'игл', 'бор']):
        return "Инструменты"
    if any(kw in name_lower for kw in ['эстелайт', 'цемент']):
        return "Материалы"
    return "Общее"

def parse_and_seed():
    db = SessionLocal()
    print("Loading sklad.xlsx...")
    df = pd.read_excel('sklad.xlsx')

    # We saw columns: 'Unnamed: 0', 'цена', 'май', datetime.datetime(2026, 6, 1, 0, 0)
    # The first column is the item name.
    # The last column seems to be the current stock (or 'май' might be stock).
    # Let's check which columns are present
    col_names = list(df.columns)
    name_col = col_names[0]
    price_col = 'цена' if 'цена' in df.columns else col_names[1]

    # We'll treat the last column in the df as the current stock quantity if it's numeric
    qty_col = col_names[-1]
    if pd.api.types.is_datetime64_any_dtype(df[qty_col]) or type(qty_col) is not str:
         # If the column header is a datetime object, pandas might read it strangely
         pass

    # But from our preview:
    # 0  Пакеты А, 90л, 800*900, 100 шт     637   1.0                  NaN
    # Here `май` is 1.0, and the datetime column is NaN.
    # Let's take the first column after price that has non-NaN numeric values for stock.
    possible_qty_cols = df.columns[2:]

    for index, row in df.iterrows():
        raw_name = row[name_col]
        if pd.isna(raw_name):
            continue

        name = str(raw_name).strip()
        # remove markers like "!!! В наличии" or similar
        clean_name = re.sub(r'(!|исп\.редко).*$', '', name, flags=re.IGNORECASE).strip()

        price = clean_price(row[price_col]) if price_col in df.columns else None

        # Find quantity
        qty = 0.0
        for c in possible_qty_cols:
            val = row[c]
            if not pd.isna(val):
                try:
                    qty = float(val)
                    break # Take the first non-NaN stock value we find
                except ValueError:
                    continue

        category = determine_category(clean_name)

        # Insert or update Item
        item = db.query(Item).filter(Item.name == clean_name).first()
        if not item:
            item = Item(
                name=clean_name,
                category=category,
                base_price=price,
                min_stock=1.0 # Default
            )
            db.add(item)
            db.commit()
            db.refresh(item)

            # Create inventory
            inv = Inventory(item_id=item.id, quantity=qty)
            db.add(inv)

            # Create transaction record for initial load
            if qty > 0:
                txn = Transaction(
                    item_id=item.id,
                    operation_type=OperationType.INV,
                    quantity=qty,
                    price=price
                )
                db.add(txn)
            db.commit()

    db.close()
    print("Parsing and seeding completed successfully!")

if __name__ == "__main__":
    parse_and_seed()
