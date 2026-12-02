"""In-memory prototype of BFRN business services. Money is integer pence."""
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP
from threading import RLock


class Marketplace:
    def __init__(self):
        self._batches = {}
        self._orders = {}
        self._incidents = {}
        self._settlements = []
        self._lock = RLock()

    def add_batch(self, batch_id, producer, price, quantity):
        with self._lock:
            if not batch_id or not producer or type(price) is not int or price <= 0 or type(quantity) is not int or quantity < 0 or batch_id in self._batches:
                raise ValueError('Invalid or duplicate batch')
            self._batches[batch_id] = dict(producer=producer, price=price, quantity=quantity, status='available')

    def batch(self, batch_id):
        with self._lock:
            return deepcopy(self._batches[batch_id])

    def stock(self, batch_id):
        return self.batch(batch_id)['quantity']

    def order(self, order_id):
        with self._lock:
            return deepcopy(self._orders[order_id])

    def settlements(self):
        with self._lock:
            return deepcopy(self._settlements)

    def checkout(self, customer, items, payment_success=True, notification_success=True):
        """Validate, split, simulate payment, and update stock atomically."""
        with self._lock:
            if not customer or not isinstance(items, dict) or not items or any(b not in self._batches or type(q) is not int or q <= 0 for b, q in items.items()):
                return {'status': 'invalid_order', 'stockValid': False}
            if any(self._batches[b]['status'] != 'available' or self._batches[b]['quantity'] < q for b, q in items.items()):
                return {'status': 'insufficient_stock', 'stockValid': False}
            subtotals = {}
            prices = {}
            for b, q in items.items():
                batch = self._batches[b]
                p = batch['producer']
                prices[b] = batch['price']
                subtotals[p] = subtotals.get(p, 0) + prices[b] * q
            if not payment_success:
                return {'status': 'payment_failed', 'stockValid': True, 'paymentStatus': 'failed'}
            oid = f'O{len(self._orders)+1}'
            for b, q in items.items():
                self._batches[b]['quantity'] -= q
            order = dict(id=oid, customer=customer, items=dict(items), prices=prices, producer_subtotals=subtotals, total=sum(subtotals.values()), status='paid', stockValid=True, paymentStatus='success', notificationStatus='sent' if notification_success else 'retry_pending', fulfilled=[], refunds={})
            self._orders[oid] = order
            return deepcopy(order)

    @staticmethod
    def commission(subtotal):
        return int((Decimal(subtotal) * Decimal('0.05')).quantize(Decimal('1'), rounding=ROUND_HALF_UP))

    def fulfil(self, order_id, producer, accepted=True):
        """Record producer decision; settle only after all producers accept."""
        with self._lock:
            order = self._orders[order_id]
            if producer not in order['producer_subtotals']:
                raise ValueError('Producer not part of order')
            if order['status'] != 'paid' or producer in order['fulfilled']:
                return deepcopy(order)
            if not accepted:
                for b, q in order['items'].items():
                    if b not in order['refunds']:
                        order['refunds'][b] = q * order['prices'][b]
                        if self._batches[b]['status'] != 'recalled':
                            self._batches[b]['quantity'] += q
                order['status'] = 'refunded'
                return deepcopy(order)
            order['fulfilled'].append(producer)
            if set(order['fulfilled']) == set(order['producer_subtotals']):
                if any(self._batches[b]['status'] != 'available' for b in order['items']):
                    order['status'] = 'fulfilment_exception'
                    return deepcopy(order)
                for p, subtotal in order['producer_subtotals'].items():
                    fee = self.commission(subtotal)
                    self._settlements.append(dict(order_id=order_id, producer=p, amount=subtotal-fee, commission=fee, status='pending'))
                order['status'] = 'fulfilled'
            return deepcopy(order)

    def report_incident(self, customer, order_id, batch_id, issue):
        """Verify purchase and immediately isolate the affected batch."""
        with self._lock:
            order = self._orders[order_id]
            if order['customer'] != customer or batch_id not in order['items'] or not issue:
                raise ValueError('Complaint does not match purchase')
            if self._batches[batch_id]['status'] != 'available':
                raise ValueError('Batch already isolated or recalled')
            cid = f'I{len(self._incidents)+1}'
            self._batches[batch_id]['status'] = 'suspended'
            case = dict(id=cid, customer=customer, order_id=order_id, batch=batch_id, issue=issue, status='investigating', logs=None)
            self._incidents[cid] = case
            return deepcopy(case)

    def trace(self, incident_id):
        with self._lock:
            case = self._incidents[incident_id]
            b = case['batch']
            orders = [o for o in self._orders.values() if b in o['items']]
            return dict(producer=self._batches[b]['producer'], batch=b, customers=sorted({o['customer'] for o in orders}), orders=[o['id'] for o in orders])

    def submit_logs(self, incident_id, logs):
        with self._lock:
            case = self._incidents[incident_id]
            if case['status'] != 'investigating' or not isinstance(logs, dict) or logs.get('batch') != case['batch'] or not logs.get('hygiene'):
                raise ValueError('Invalid logs or incident state')
            case['logs'] = deepcopy(logs)
            return deepcopy(case)

    def resolve(self, incident_id, confirmed, notification_success=True):
        """Apply a human administrator's decision, not an automated risk assessment."""
        with self._lock:
            case = self._incidents[incident_id]
            if case['status'] == 'closed':
                return deepcopy(case)
            if case['logs'] is None or type(confirmed) is not bool:
                raise ValueError('Producer logs and administrator decision required')
            b = case['batch']
            batch = self._batches[b]
            refunded = set()
            if confirmed:
                batch['status'] = 'recalled'
                for o in self._orders.values():
                    if b not in o['items'] or b in o['refunds']:
                        continue
                    o['refunds'][b] = o['items'][b] * o['prices'][b]
                    refunded.add(o['customer'])
                    o['status'] = 'refunded' if len(o['refunds']) == len(o['items']) else 'partially_refunded'
                    # Recalculate pending settlement for the affected producer.
                    for row in self._settlements:
                        if row['order_id'] == o['id'] and row['producer'] == batch['producer']:
                            remaining = sum(q*o['prices'][key] for key,q in o['items'].items() if key not in o['refunds'] and self._batches[key]['producer'] == row['producer'])
                            row['commission'] = self.commission(remaining)
                            row['amount'] = remaining - row['commission']
            else:
                batch['status'] = 'available'
            case.update(status='closed', confirmed=confirmed, refunded_customers=sorted(refunded), penalty_recorded=confirmed, notificationStatus='sent' if notification_success else 'retry_pending')
            return deepcopy(case)
