# crud.py

from sqlalchemy.orm import Session
from models import Vendor, Product, PurchaseOrder, InventoryMovement
from sqlalchemy import func
from datetime import datetime, timedelta


def get_all_vendors(db: Session):
    return db.query(Vendor).all()


def get_vendor_by_id(db: Session, vendor_id: int):
    return db.query(Vendor).filter(Vendor.id == vendor_id).first()


def get_all_products(db: Session):
    return db.query(Product).all()


def get_product_by_id(db: Session, product_id: int):
    return db.query(Product).filter(Product.id == product_id).first()


def get_purchase_orders_by_vendor(db: Session, vendor_id: int):
    return db.query(PurchaseOrder).filter(
        PurchaseOrder.vendor_id == vendor_id
    ).all()


def get_purchase_orders_by_product(db: Session, product_id: int):
    return db.query(PurchaseOrder).filter(
        PurchaseOrder.product_id == product_id
    ).all()


def get_inventory_movements(db: Session, product_id: int):
    return db.query(InventoryMovement).filter(
        InventoryMovement.product_id == product_id
    ).all()


def get_current_stock(db: Session, product_id: int):
    movements = get_inventory_movements(db, product_id)

    stock = 0
    for m in movements:
        if m.movement_type == "IN":
            stock += m.quantity
        else:
            stock -= m.quantity

    return stock

def create_vendor(db: Session, vendor):
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


def create_product(db: Session, product):
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def create_purchase_order(db: Session, po):
    db.add(po)
    db.commit()
    db.refresh(po)
    return po


def create_inventory_movement(db: Session, movement):
    db.add(movement)
    db.commit()
    db.refresh(movement)
    return movement

def create_product(db: Session, product):
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
