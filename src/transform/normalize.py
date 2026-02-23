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
        or payload.get("orderRef")
        or payload.get("order")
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