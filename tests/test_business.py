"""Acceptance contracts for the proposed backend, not a mock implementation."""
import importlib
import pytest

@pytest.fixture
def service():
    try:
        module = importlib.import_module('src.marketplace')
    except ModuleNotFoundError as exc:
        if exc.name in ('src', 'src.marketplace'):
            pytest.skip('Backend src.marketplace not implemented yet')
        raise
    return module.Marketplace()

@pytest.fixture
def seeded(service):
    service.add_batch('B1', 'P1', 400, 10)
    service.add_batch('B2', 'P2', 600, 10)
    return service

@pytest.mark.parametrize('items,paid,expected', [
    ({'B1': 2, 'B2': 1}, True, 'paid'),
    ({'B1': 11}, True, 'insufficient_stock'),
    ({'B1': 1}, False, 'payment_failed'),
    ({'B1': 0}, True, 'invalid_order'),
    ({'B1': -1}, True, 'invalid_order'),
    ({}, True, 'invalid_order'),
    ({'UNKNOWN': 1}, True, 'invalid_order'),
])
def test_checkout_outcomes(seeded, items, paid, expected):
    result = seeded.checkout('C1', items, payment_success=paid)
    assert result['status'] == expected
    if expected != 'paid':
        assert seeded.stock('B1') == 10
        assert seeded.stock('B2') == 10
        assert seeded.settlements() == []

def test_order_split_and_inventory(seeded):
    order = seeded.checkout('C1', {'B1': 2, 'B2': 1}, payment_success=True)
    assert order['producer_subtotals'] == {'P1': 800, 'P2': 600}
    assert order['total'] == 1400
    assert seeded.stock('B1') == 8
    assert seeded.stock('B2') == 9

def test_commission_and_settlement_after_fulfilment(seeded):
    order = seeded.checkout('C1', {'B1': 2, 'B2': 1}, payment_success=True)
    assert seeded.settlements() == []
    seeded.fulfil(order['id'], 'P1', accepted=True)
    assert seeded.settlements() == []
    seeded.fulfil(order['id'], 'P2', accepted=True)
    rows = seeded.settlements()
    assert {r['producer']: r['amount'] for r in rows} == {'P1': 760, 'P2': 570}
    assert sum(r['commission'] for r in rows) == 70

def test_producer_rejection(seeded):
    order = seeded.checkout('C1', {'B1': 1}, payment_success=True)
    seeded.fulfil(order['id'], 'P1', accepted=False)
    assert seeded.settlements() == []
    assert seeded.order(order['id'])['status'] in ('refunded', 'refund_pending', 'fulfilment_exception')

def test_retry_after_failed_payment(seeded):
    seeded.checkout('C1', {'B1': 1}, payment_success=False)
    assert seeded.checkout('C1', {'B1': 1}, payment_success=True)['status'] == 'paid'
    assert seeded.stock('B1') == 9

@pytest.fixture
def incident(seeded):
    order = seeded.checkout('C1', {'B1': 1}, payment_success=True)
    seeded.checkout('C2', {'B1': 1}, payment_success=True)
    seeded.checkout('C3', {'B2': 1}, payment_success=True)
    case = seeded.report_incident('C1', order['id'], 'B1', 'contamination')
    return seeded, case['id']

def test_batch_suspended(incident):
    s, case = incident
    assert s.batch('B1')['status'] == 'suspended'
    assert s.checkout('C4', {'B1': 1}, payment_success=True)['status'] != 'paid'
    assert s.checkout('C4', {'B2': 1}, payment_success=True)['status'] == 'paid'

def test_trace_affected_customers(incident):
    s, case = incident
    trace = s.trace(case)
    assert trace['producer'] == 'P1'
    assert set(trace['customers']) == {'C1', 'C2'}

def test_recall_and_refund(incident):
    s, case = incident
    s.submit_logs(case, {'batch': 'B1', 'hygiene': 'failed'})
    result = s.resolve(case, confirmed=True)
    assert s.batch('B1')['status'] == 'recalled'
    assert set(result['refunded_customers']) == {'C1', 'C2'}
    assert result['penalty_recorded'] is True
    assert result['status'] == 'closed'

def test_clear_and_restore(incident):
    s, case = incident
    s.submit_logs(case, {'batch': 'B1', 'hygiene': 'passed'})
    result = s.resolve(case, confirmed=False)
    assert s.batch('B1')['status'] == 'available'
    assert result['refunded_customers'] == []
    assert result['status'] == 'closed'

def test_notification_failure_recorded(incident):
    s, case = incident
    s.submit_logs(case, {'batch': 'B1', 'hygiene': 'failed'})
    result = s.resolve(case, confirmed=True, notification_success=False)
    assert result['notificationStatus'] in ('failed', 'retry_pending')
