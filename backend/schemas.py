# schemas.py

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class VendorCreate(BaseModel):
    name: str
    avg_lead_time: int = Field(gt=0)
    rating: float = Field(ge=0, le=5)


class VendorResponse(BaseModel):
    id: int
    name: str
    avg_lead_time: int
    rating: float

    class Config:
        orm_mode = True


class RiskSummaryResponse(BaseModel):
    vendor_id: int
    risk_score: float
    risk_level: str
    delay_rate: float
    price_variance: float
    accuracy_rate: float


class InventoryRiskResponse(BaseModel):
    product_id: int
    current_stock: int
    days_until_stockout: Optional[float] | None
    vendor_lead_time: int
    inventory_risk_level: str


class RecommendationResponse(BaseModel):
    product_id: int
    current_vendor: int
    risk_level: str
    suggested_alternatives: List[int]



class ProductCreate(BaseModel):
    name: str
    reorder_threshold: int = Field(gt=0)
    default_vendor_id: int


class PurchaseOrderCreate(BaseModel):
    vendor_id: int
    product_id: int
    order_date: datetime
    expected_delivery: datetime
    actual_delivery: datetime | None = None
    ordered_qty: int = Field(gt=0)
    received_qty: int | None = None
    price_per_unit: float = Field(gt=0)


class InventoryMovementCreate(BaseModel):
    product_id: int
    movement_type: str
    quantity: int = Field(gt=0)

    @classmethod
    def validate_movement_type(cls, value):
        if value not in ["IN", "OUT"]:
            raise ValueError("movement_type must be IN or OUT")
        return value
    
class VendorRiskDetailResponse(BaseModel):
    vendor_id: int
    vendor_name: str
    avg_lead_time: float
    rating: float

    risk_score: float
    risk_level: str
    delay_rate: float
    price_variance: float
    accuracy_rate: float

