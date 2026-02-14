# models.py

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    avg_lead_time = Column(Integer, nullable=False)
    rating = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    purchase_orders = relationship("PurchaseOrder", back_populates="vendor")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    reorder_threshold = Column(Integer, nullable=False)
    default_vendor_id = Column(Integer, ForeignKey("vendors.id"))

    purchase_orders = relationship("PurchaseOrder", back_populates="product")
    inventory_movements = relationship("InventoryMovement", back_populates="product")


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    product_id = Column(Integer, ForeignKey("products.id"))

    order_date = Column(DateTime, nullable=False)
    expected_delivery = Column(DateTime, nullable=False)
    actual_delivery = Column(DateTime, nullable=True)

    ordered_qty = Column(Integer, nullable=False)
    received_qty = Column(Integer, nullable=True)

    price_per_unit = Column(Float, nullable=False)

    vendor = relationship("Vendor", back_populates="purchase_orders")
    product = relationship("Product", back_populates="purchase_orders")


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))

    movement_type = Column(String, nullable=False)  # IN or OUT
    quantity = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="inventory_movements")


class RiskScore(Base):
    __tablename__ = "risk_scores"

    id = Column(Integer, primary_key=True, index=True)

    vendor_id = Column(Integer, ForeignKey("vendors.id"), index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)

    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)

    calculated_at = Column(DateTime, default=datetime.utcnow)

    vendor = relationship("Vendor")
    product = relationship("Product")
