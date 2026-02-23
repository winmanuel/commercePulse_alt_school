from typing import Dict, Any
import json
from typing import Dict, Any



def normalize_payment_event(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert messy vendor-specific payment payload into canonical schema.
    """

    payload = event.get("payload", {})
    vendor = event.get("vendor")
    event_type = event.get("event_type")
    event_id = event.get("event_id")
    event_time = event.get("event_time")
    ingested_at = event.get("ingested_at")

    # Order ID variations
    

    order_id = (
        payload.get("order_id")
        or payload.get("id")
        or payload.get("orderRef")
        or (
            payload.get("order", {}).get("id")
            if isinstance(payload.get("order"), dict)
            else payload.get("order")
        )
    )

    # Status variations
    payment_status = (
        payload.get("payment_status")
        or payload.get("status")
        or payload.get("state")
    )

    # Amount variations
    amount = (
        payload.get("amount")
        or payload.get("amountPaid")
        or payload.get("amt")
    )

    # Currency variations
    currency = (
        payload.get("currency")
        or payload.get("currencyCode")
        or payload.get("ccy")
    )

    return {
        "event_id": event_id,
        "event_type": event_type,
        "order_id": str(order_id) if order_id else None,
        "vendor": vendor,
        "payment_status": payment_status,
        "amount": float(amount) if amount else None,
        "currency": currency,
        "event_time": str(event_time),
        "ingested_at": ingested_at,
    }



def normalize_refund_event(event: Dict[str, Any]) -> Dict[str, Any]:
    payload = event.get("payload", {})
    vendor = event.get("vendor")
    event_type = event.get("event_type")
    event_id = event.get("event_id")
    event_time = event.get("event_time")
    ingested_at = event.get("ingested_at")

    # Order ID variations
    order_id = (
        payload.get("order_id")
        or payload.get("orderRef")
        or payload.get("order")
        or (payload.get("order", {}).get("id") if isinstance(payload.get("order"), dict) else None)
    )

    # Refunded time variations
    refunded_at = (
        payload.get("refunded_at")
        or payload.get("refundedAt")
        or payload.get("ts")
        or payload.get("timestamp")
    )

    # Amount variations
    refund_amount = (
        payload.get("refund_amount")
        or payload.get("amount")
        or payload.get("refundedAmount")
        or payload.get("amt")
    )

    # Status variations
    refund_status = (
        payload.get("refund_status")
        or payload.get("status")
        or payload.get("state")
        or "refunded"
    )

    # Currency variations
    currency = (
        payload.get("currency")
        or payload.get("currencyCode")
        or payload.get("ccy")
    )

    # Partial refund detection
    items = payload.get("items")
    is_partial = bool(items) and isinstance(items, list)

    items_json = json.dumps(items, sort_keys=True) if items is not None else None

    return {
        "event_id": event_id,
        "event_type": event_type,
        "order_id": str(order_id) if order_id else None,
        "vendor": vendor,
        "refund_status": refund_status,
        "refund_amount": float(refund_amount) if refund_amount else None,
        "currency": currency,
        "refunded_at": str(refunded_at) if refunded_at else None,
        "is_partial": is_partial,
        "items_json": items_json,
        "event_time": str(event_time),
        "ingested_at": ingested_at,
    }


def normalize_shipment_event(event: Dict[str, Any]) -> Dict[str, Any]:
    payload = event.get("payload", {})
    vendor = event.get("vendor")
    event_type = event.get("event_type")
    event_id = event.get("event_id")
    event_time = event.get("event_time")
    ingested_at = event.get("ingested_at")

    # Order ID
    order_id = (
        payload.get("order_id")
        or payload.get("orderRef")
        or payload.get("order")
        or (payload.get("order", {}).get("id") if isinstance(payload.get("order"), dict) else None)
    )

    shipment_id = payload.get("shipment_id") or payload.get("shipmentId") or payload.get("id")

    shipment_status = (
        payload.get("shipment_status")
        or payload.get("status")
        or payload.get("state")
        or payload.get("current_status")
    )

    carrier = payload.get("carrier") or payload.get("logistics_provider") or payload.get("courier")
    tracking_number = payload.get("tracking_number") or payload.get("trackingNumber") or payload.get("tracking")

    shipped_at = payload.get("shipped_at") or payload.get("shippedAt")
    delivered_at = payload.get("delivered_at") or payload.get("deliveredAt")

    return {
        "event_id": event_id,
        "event_type": event_type,
        "order_id": str(order_id) if order_id else None,
        "vendor": vendor,
        "shipment_id": str(shipment_id) if shipment_id else None,
        "shipment_status": shipment_status,
        "carrier": carrier,
        "tracking_number": tracking_number,
        "shipped_at": str(shipped_at) if shipped_at else None,
        "delivered_at": str(delivered_at) if delivered_at else None,
        "event_time": str(event_time),
        "ingested_at": ingested_at,
    }



def normalize_order_event(event: Dict[str, Any]) -> Dict[str, Any]:
    payload = event.get("payload", {})
    vendor = event.get("vendor")
    event_id = event.get("event_id")
    event_time = str(event.get("event_time"))
    ingested_at = event.get("ingested_at")

    # Order ID variations
    order_id = (
        payload.get("order_id")
        or payload.get("id")
        or payload.get("orderRef")
        or payload.get("order")
        or (payload.get("order", {}).get("id") if isinstance(payload.get("order"), dict) else None)
    )

    # Customer variations
    customer_id = (
        payload.get("customer_id")
        or payload.get("customerId")
        or (payload.get("customer", {}).get("id") if isinstance(payload.get("customer"), dict) else None)
    )

    
    # Status variations
    order_status = (
        payload.get("order_status")
        or payload.get("status")
        or payload.get("state")
        or payload.get("current_status")
    )

    # If no status exists (historical orders), default to 'created'
    if not order_status:
        order_status = "created"

    # Guard against vendors putting location into "status"
    bad_status_values = {"lagos", "abuja", "kano", "kaduna", "ph"}
    if isinstance(order_status, str) and order_status.strip().lower() in bad_status_values:
        order_status = None


    # Totals variations
    order_total = (
        payload.get("order_total")
        or payload.get("total")
        or payload.get("amount")
        or (payload.get("pricing", {}).get("total") if isinstance(payload.get("pricing"), dict) else None)
    )

    currency = (
        payload.get("currency")
        or payload.get("currencyCode")
        or payload.get("ccy")
    )

    created_at = payload.get("created_at") or payload.get("createdAt")
    updated_at = payload.get("updated_at") or payload.get("updatedAt")

    return {
        "order_id": str(order_id) if order_id else None,
        "vendor": vendor,
        "customer_id": str(customer_id) if customer_id else None,
        "order_status": order_status,
        "order_total": float(order_total) if order_total else None,
        "currency": currency,
        "created_at": str(created_at) if created_at else None,
        "updated_at": str(updated_at) if updated_at else None,
        "last_event_time": event_time,
        "last_ingested_at": ingested_at,
        "source_event_id": event_id,
    }