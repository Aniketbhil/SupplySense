# risk_engine.py

import statistics
from datetime import datetime
from models import RiskScore


def calculate_delay_rate(purchase_orders):
    if not purchase_orders:
        return 0

    delayed = 0
    total = 0

    for po in purchase_orders:
        if po.actual_delivery:
            total += 1
            if po.actual_delivery > po.expected_delivery:
                delayed += 1

    return round(delayed / total, 2) if total > 0 else 0



def calculate_accuracy_rate(purchase_orders):
    if not purchase_orders:
        return 1

    accurate = 0
    total = 0

    for po in purchase_orders:
        if po.received_qty is not None:
            total += 1
            if po.received_qty == po.ordered_qty:
                accurate += 1

    return round(accurate / total, 2) if total > 0 else 1



def calculate_price_variance(purchase_orders):
    prices = [po.price_per_unit for po in purchase_orders]

    if len(prices) < 2:
        return 0

    variance = statistics.stdev(prices) / statistics.mean(prices)
    return round(variance, 2)



def compute_vendor_risk_score(delay, variance, accuracy):
    score = (delay * 0.4) + (variance * 0.3) + ((1 - accuracy) * 0.3)
    normalized = min(score * 100, 100)

    if normalized < 40:
        level = "Low"
    elif normalized < 70:
        level = "Medium"
    else:
        level = "High"

    return round(normalized, 2), level



def compute_inventory_risk(current_stock, avg_daily_usage, lead_time):
    if avg_daily_usage == 0:
        return None, "Low"

    days_until_stockout = current_stock / avg_daily_usage

    if days_until_stockout < lead_time:
        level = "High"
    elif days_until_stockout < lead_time * 1.5:
        level = "Medium"
    else:
        level = "Low"

    return round(days_until_stockout, 2), level



def recalculate_vendor_risk(db, vendor_id, product_id=None):
    """
    Recalculate risk for vendor and optionally product.
    Stores result in RiskScore table.
    """
    from crud import get_purchase_orders_by_vendor

    purchase_orders = get_purchase_orders_by_vendor(db, vendor_id)

    delay = calculate_delay_rate(purchase_orders)
    accuracy = calculate_accuracy_rate(purchase_orders)
    variance = calculate_price_variance(purchase_orders)

    score, level = compute_vendor_risk_score(delay, variance, accuracy)

    risk_entry = RiskScore(
        vendor_id=vendor_id,
        product_id=product_id,
        risk_score=score,
        risk_level=level,
        calculated_at=datetime.utcnow(),
    )

    db.add(risk_entry)
    db.commit()

def rank_vendors_by_risk(vendor_metrics):
    """
    vendor_metrics: list of tuples
    (vendor_id, risk_score)
    """
    sorted_vendors = sorted(vendor_metrics, key=lambda x: x[1])
    return [v[0] for v in sorted_vendors]
