from backend.app.database import engine, Base
from backend.app.models import Item, Inventory, Transaction

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("Database tables created successfully!")
