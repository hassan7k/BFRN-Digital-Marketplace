import pytest

from brfn_logic import (
    calculate_commission_amount,
    calculate_producer_settlements,
    group_order_items,
)


def test_five_percent_commission():
    assert calculate_commission_amount(100, 0.05) == 5.00


def test_commission_rounds_half_up():
    assert calculate_commission_amount(19.99, 0.05) == 1.00


def test_custom_commission_rate_is_used():
    assert calculate_commission_amount(100, 0.10) == 10.00


def test_invalid_commission_rate_is_rejected():
    with pytest.raises(ValueError):
        calculate_commission_amount(100, 1.5)


def test_order_items_are_grouped_by_producer():
    items = [
        {"producerId": "P1", "unitPrice": 2.5, "quantity": 2},
        {"producerId": "P2", "unitPrice": 4, "quantity": 1},
        {"producerId": "P1", "unitPrice": 3, "quantity": 1},
    ]
    result = group_order_items(items)
    assert len(result) == 2
    assert result[0]["producerId"] == "P1"
    assert len(result[0]["items"]) == 2


def test_settlement_deducts_commission_per_producer():
    suborders = [{"producerId": "P1", "items": [
        {"unitPrice": 10, "quantity": 2},
    ]}]
    result = calculate_producer_settlements(suborders, 0.05)
    assert result == [{
        "producerId": "P1",
        "grossAmount": 20.0,
        "commissionAmount": 1.0,
        "settlementAmount": 19.0,
    }]
