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