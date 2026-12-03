from decimal import Decimal, ROUND_HALF_UP

def commission(total, rate=0.05):
    return float((Decimal(str(total)) * Decimal(str(rate))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def test_five_percent_commission():
    assert commission(100) == 5.0

def test_rounding():
    assert commission(19.99) == 1.0
