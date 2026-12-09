from decimal import Decimal, ROUND_HALF_UP


def money(value):
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_commission_amount(order_total, commission_rate=0.05):
    rate = Decimal(str(commission_rate))
    if rate < 0 or rate > 1:
        raise ValueError("commission_rate must be between 0 and 1")
    return money(Decimal(str(order_total)) * rate)


def group_order_items(order_items):
    grouped = {}
    for item in order_items or []:
        producer_id = item["producerId"]
        grouped.setdefault(producer_id, []).append(item)
    return [{"producerId": producer_id, "items": items} for producer_id, items in grouped.items()]


def calculate_producer_settlements(producer_suborders, commission_rate=0.05):
    settlements = []
    for suborder in producer_suborders or []:
        gross = sum(
            (Decimal(str(item["unitPrice"])) * int(item["quantity"]) for item in suborder.get("items", [])),
            Decimal("0.00"),
        )
        commission = calculate_commission_amount(gross, commission_rate)
        gross = money(gross)
        settlements.append({
            "producerId": suborder["producerId"],
            "grossAmount": float(gross),
            "commissionAmount": float(commission),
            "settlementAmount": float(money(gross - commission)),
        })
    return settlements
