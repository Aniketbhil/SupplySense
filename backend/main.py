# main.py

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from models import Vendor, Product, PurchaseOrder, InventoryMovement
import crud
import risk_engine
from schemas import (
    RiskSummaryResponse,
    InventoryRiskResponse,
    RecommendationResponse,
    VendorCreate,
    ProductCreate,
    PurchaseOrderCreate,
    InventoryMovementCreate,
    VendorRiskDetailResponse,
)

import os
from dotenv import load_dotenv
from typing import List


Base.metadata.create_all(bind=engine)

app = FastAPI()

load_dotenv()

origins = [os.getenv("CORS_ORIGINS")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/vendors/risk-summary", response_model=List[RiskSummaryResponse])
def vendor_risk_summary(db: Session = Depends(get_db)):
    vendors = crud.get_all_vendors(db)
    results = []

    for vendor in vendors:
        orders = crud.get_purchase_orders_by_vendor(db, vendor.id)

        delay = risk_engine.calculate_delay_rate(orders)
        accuracy = risk_engine.calculate_accuracy_rate(orders)
        variance = risk_engine.calculate_price_variance(orders)

        score, level = risk_engine.compute_vendor_risk_score(
            delay, variance, accuracy
        )

        results.append(
            RiskSummaryResponse(
                vendor_id=vendor.id,
                risk_score=score,
                risk_level=level,
                delay_rate=delay,
                price_variance=variance,
                accuracy_rate=accuracy,
            )
        )

    return results


@app.get("/inventory/risk-dashboard", response_model=List[InventoryRiskResponse])
def inventory_risk_dashboard(db: Session = Depends(get_db)):
    products = crud.get_all_products(db)
    results = []

    for product in products:
        stock = crud.get_current_stock(db, product.id)

        movements = crud.get_inventory_movements(db, product.id)
        out_movements = [m.quantity for m in movements if m.movement_type == "OUT"]

        avg_daily_usage = sum(out_movements) / 30 if out_movements else 0

        vendor = crud.get_vendor_by_id(db, product.default_vendor_id)

        days, level = risk_engine.compute_inventory_risk(
            stock,
            avg_daily_usage,
            vendor.avg_lead_time if vendor else 1,
        )

        results.append(
            InventoryRiskResponse(
                product_id=product.id,
                current_stock=stock,
                days_until_stockout=days,
                vendor_lead_time=vendor.avg_lead_time if vendor else 1,
                inventory_risk_level=level,
            )
        )

    return results


@app.get("/recommendations/{product_id}", response_model=RecommendationResponse)
def recommend_vendor(product_id: int, db: Session = Depends(get_db)):
    product = crud.get_product_by_id(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    vendors = crud.get_all_vendors(db)

    vendor_metrics = []

    for vendor in vendors:
        orders = crud.get_purchase_orders_by_vendor(db, vendor.id)

        delay = risk_engine.calculate_delay_rate(orders)
        accuracy = risk_engine.calculate_accuracy_rate(orders)
        variance = risk_engine.calculate_price_variance(orders)

        score, level = risk_engine.compute_vendor_risk_score(
            delay, variance, accuracy
        )

        vendor_metrics.append((vendor.id, score))

    ranked_vendors = risk_engine.rank_vendors_by_risk(vendor_metrics)

    current_vendor = product.default_vendor_id
    alternatives = [v for v in ranked_vendors if v != current_vendor]

    return RecommendationResponse(
        product_id=product.id,
        current_vendor=current_vendor,
        risk_level="Based on Vendor Risk",
        suggested_alternatives=alternatives[:3],
    )


@app.post("/vendors")
def create_vendor(vendor: VendorCreate, db: Session = Depends(get_db)):
    new_vendor = Vendor(**vendor.dict())
    return crud.create_vendor(db, new_vendor)


@app.post("/products")
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(**product.dict())
    return crud.create_product(db, new_product)


@app.post("/purchase-orders")
def create_purchase_order(po: PurchaseOrderCreate, db: Session = Depends(get_db)):
    new_po = PurchaseOrder(**po.dict())
    return crud.create_purchase_order(db, new_po)


@app.post("/inventory-movements")
def create_inventory_movement(movement: InventoryMovementCreate, db: Session = Depends(get_db)):
    new_movement = InventoryMovement(**movement.dict())
    return crud.create_inventory_movement(db, new_movement)

@app.post("/products")
def create_product(product: ProductCreate, db: Session = Depends(get_db)):

    vendor = crud.get_vendor_by_id(db, product.default_vendor_id)
    if not vendor:
        raise HTTPException(
            status_code=400,
            detail="Default vendor does not exist",
        )

    new_product = Product(**product.dict())
    return crud.create_product(db, new_product)

@app.post("/purchase-orders")
def create_purchase_order(
    po: PurchaseOrderCreate,
    db: Session = Depends(get_db),
):

    vendor = crud.get_vendor_by_id(db, po.vendor_id)
    if not vendor:
        raise HTTPException(status_code=400, detail="Vendor not found")

    product = crud.get_product_by_id(db, po.product_id)
    if not product:
        raise HTTPException(status_code=400, detail="Product not found")

    new_po = PurchaseOrder(**po.dict())
    saved_po = crud.create_purchase_order(db, new_po)

    # Auto Recalculate Risk
    risk_engine.recalculate_vendor_risk(
        db,
        vendor_id=po.vendor_id,
        product_id=po.product_id,
    )

    return saved_po

@app.get("/vendors/{vendor_id}/risk-summary", response_model=VendorRiskDetailResponse)
def get_vendor_risk_detail(vendor_id: int, db: Session = Depends(get_db)):

    vendor = crud.get_vendor_by_id(db, vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    orders = crud.get_purchase_orders_by_vendor(db, vendor.id)

    delay = risk_engine.calculate_delay_rate(orders)
    accuracy = risk_engine.calculate_accuracy_rate(orders)
    variance = risk_engine.calculate_price_variance(orders)

    score, level = risk_engine.compute_vendor_risk_score(
        delay, variance, accuracy
    )

    return VendorRiskDetailResponse(
        vendor_id=vendor.id,
        vendor_name=vendor.name,
        avg_lead_time=vendor.avg_lead_time,
        rating=vendor.rating,
        risk_score=score,
        risk_level=level,
        delay_rate=delay,
        price_variance=variance,
        accuracy_rate=accuracy,
    )
