# seed.py

from database import SessionLocal, engine, Base
from models import Vendor, Product, PurchaseOrder, InventoryMovement
from datetime import datetime, timedelta
import random

Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Clear existing data
db.query(InventoryMovement).delete()
db.query(PurchaseOrder).delete()
db.query(Product).delete()
db.query(Vendor).delete()
db.commit()


# Create Vendors
vendors = [
    Vendor(name="Alpha Supplies", avg_lead_time=5, rating=4.5),
    Vendor(name="Beta Traders", avg_lead_time=8, rating=3.8),
    Vendor(name="Gamma Wholesale", avg_lead_time=12, rating=3.2),
]

db.add_all(vendors)
db.commit()


# Create Products
products = [
    Product(name="Steel Rod", reorder_threshold=100, default_vendor_id=1),
    Product(name="Copper Wire", reorder_threshold=200, default_vendor_id=2),
]

db.add_all(products)
db.commit()


# Generate Purchase Orders
for _ in range(40):
    vendor_id = random.randint(1, 3)
    product_id = random.randint(1, 2)

    order_date = datetime.utcnow() - timedelta(days=random.randint(10, 90))
    expected = order_date + timedelta(days=random.randint(5, 12))
    actual = expected + timedelta(days=random.randint(-2, 5))

    ordered_qty = random.randint(50, 200)
    received_qty = ordered_qty if random.random() > 0.2 else ordered_qty - random.randint(1, 20)

    price = random.uniform(10, 50)

    po = PurchaseOrder(
        vendor_id=vendor_id,
        product_id=product_id,
        order_date=order_date,
        expected_delivery=expected,
        actual_delivery=actual,
        ordered_qty=ordered_qty,
        received_qty=received_qty,
        price_per_unit=price,
    )

    db.add(po)

db.commit()


# Generate Inventory Movements
for product_id in [1, 2]:
    for _ in range(30):
        movement_type = random.choice(["IN", "OUT"])
        quantity = random.randint(20, 100)

        movement = InventoryMovement(
            product_id=product_id,
            movement_type=movement_type,
            quantity=quantity,
        )

        db.add(movement)

db.commit()
db.close()

print("Database seeded successfully.")
