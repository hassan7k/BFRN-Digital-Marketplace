"""Camunda 8 REST job worker prototype. All monetary values are integer pence."""
import json
import os
import time
import urllib.request
import urllib.error
from threading import RLock
from .marketplace import Marketplace

class Workers:
    def __init__(self, market=None):
        self.market = market or Marketplace()
        self.completed = {}
        self.lock = RLock()
        self.handlers = {
            'validate-stock': self.validate, 'split-order': self.split,
            'calculate-order-total': self.split, 'process-payment': self.payment,
            'update-inventory': self.inventory, 'calculate-commission': self.commission,
            'settle-producers': self.settle, 'notify-producers': self.notify,
            'notify-customer': self.notify, 'record-payment-result': self.payment_result,
            'handle-unavailable-items': self.unavailable, 'isolate-batch': self.isolate,
            'trace-batch': self.trace, 'retrieve-product-details': self.trace,
            'identify-affected-orders': self.trace, 'identify-affected-customers': self.trace,
            'request-batch-logs': self.request_logs, 'receive-batch-logs': self.logs,
            'send-investigation-package': self.package, 'restore-stock': self.restore,
            'recall-and-refund': self.refund, 'process-refund': self.refund,
            'apply-penalty': self.penalty, 'close-and-notify': self.close,
            'notify-affected-customers': self.notify_affected,
            'record-notification-results': self.notification_results,
        }

    def dispatch(self, kind, variables, job_key=None):
        with self.lock:
            if job_key is not None and job_key in self.completed:
                return self.completed[job_key]
            result = self.handlers[kind](variables)
            if job_key is not None:
                self.completed[job_key] = result
            return result

    def validate(self, v):
        items = v['basketItems']
        if not isinstance(items, dict) or not items or not v.get('customerId'):
            return {'stockValid': False, 'stockAvailable': False, 'unavailableItems': []}
        bad = []
        for b, q in items.items():
            try: row = self.market.batch(b)
            except KeyError: bad.append(b); continue
            if type(q) is not int or q <= 0 or row['status'] != 'available' or row['quantity'] < q: bad.append(b)
        return {'stockValid': not bad, 'stockAvailable': not bad, 'unavailableItems': bad}

    def split(self, v):
        groups = {}
        for b,q in v['basketItems'].items():
            if type(q) is not int or q <= 0: raise ValueError('Invalid quantity')
            row = self.market.batch(b)
            groups[row['producer']] = groups.get(row['producer'], 0) + row['price'] * q
        return {'producerOrders': groups, 'orderTotal': sum(groups.values())}

    def payment(self, v):
        if v.get('orderId'):
            row = self.market.order(v['orderId'])
        else:
            success = v.get('simulatePaymentSuccess', True)
            if type(success) is not bool: raise ValueError('Expected boolean payment flag')
            row = self.market.checkout(v['customerId'], v['basketItems'], success)
        return {'orderId': row.get('id'), 'paymentStatus': row.get('paymentStatus', 'not_attempted'), 'paymentSuccessful': row.get('paymentStatus') == 'success', 'stockValid': row.get('stockValid', False), 'orderStatus': row['status']}

    def inventory(self, v):
        row = self.market.order(v['orderId'])
        return {'remainingStock': {b:self.market.stock(b) for b in row['items']}, 'inventoryUpdated': True}

    def commission(self, v):
        groups = v.get('producerOrders')
        if groups is None: groups = self.market.order(v['orderId'])['producer_subtotals']
        if any(type(n) is not int or n < 0 for n in groups.values()): raise ValueError('Invalid subtotal')
        fees = {p:self.market.commission(n) for p,n in groups.items()}
        return {'commission': fees, 'producerPayment': {p:n-fees[p] for p,n in groups.items()}}

    def settle(self, v):
        decisions = v['producerDecisions']
        row = self.market.order(v['orderId'])
        if set(decisions) != set(row['producer_subtotals']) or any(type(x) is not bool for x in decisions.values()): raise ValueError('All producer decisions required')
        for p, accepted in sorted(decisions.items(), key=lambda x:x[1]):
            row = self.market.fulfil(v['orderId'], p, accepted)
        return {'orderStatus': row['status'], 'settlementStatus': 'pending' if row['status']=='fulfilled' else 'not_payable', 'settlements': [s for s in self.market.settlements() if s['order_id']==v['orderId']]}

    def notify(self, v):
        return {'notificationStatus': 'sent' if v.get('simulateNotificationSuccess', True) else 'retry_pending'}

    def payment_result(self,v):
        return {'paymentRecorded': True, 'paymentStatus': v['paymentStatus']}

    def unavailable(self,v):
        return {'requiresBasketAmendment': True, 'unavailableItems': v.get('unavailableItems', [])}

    def isolate(self,v):
        row = self.market.report_incident(v['customerId'],v['orderId'],v['batchId'],v['issue'])
        return {'incidentId':row['id'],'productStatus':'suspended'}

    def trace(self,v):
        row = self.market.trace(v['incidentId'])
        return {'producerId':row['producer'],'batchId':row['batch'],'affectedOrderIds':row['orders'],'affectedCustomerIds':row['customers']}

    def request_logs(self,v):
        return {**self.trace(v), 'logsRequested': True, 'logDeadlineHours':24}

    def logs(self,v):
        self.market.submit_logs(v['incidentId'],v['batchLogs'])
        return {'logsReceived':True}

    def package(self,v):
        if v.get('logsReceived') is not True: raise ValueError('Producer logs required')
        return {**self.trace(v),'investigationReady':True}

    def resolution(self,v,confirmed):
        if v.get('incidentConfirmed') is not confirmed: raise ValueError('Matching human administrator decision required')
        row = self.market.resolve(v['incidentId'],confirmed,v.get('simulateNotificationSuccess',True))
        if row['confirmed'] is not confirmed: raise ValueError('Incident already resolved differently')
        return {'productStatus':'recalled' if confirmed else 'available','incidentStatus':row['status'],'refundedCustomerIds':row['refunded_customers'],'penaltyRecorded':row['penalty_recorded'],'notificationStatus':row['notificationStatus']}

    def restore(self,v): return self.resolution(v,False)
    def refund(self,v): return self.resolution(v,True)
    def penalty(self,v):
        if v.get('penaltyRecorded') is not True: raise ValueError('Recall must record penalty first')
        return {'penaltyRecorded':True}
    def close(self,v):
        if v.get('incidentStatus') != 'closed': raise ValueError('Resolve incident first')
        return {'incidentStatus':'closed',**self.notify(v)}
    def notify_affected(self,v):
        return {'notificationResults':{c:'sent' if v.get('simulateNotificationSuccess',True) else 'failed' for c in v['affectedCustomerIds']}}
    def notification_results(self,v):
        return {'failedNotifications':[c for c,s in v['notificationResults'].items() if s!='sent']}

class RestClient:
    def __init__(self, base): self.base=base.rstrip('/')
    def post(self,path,data):
        req=urllib.request.Request(self.base+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'},method='POST')
        with urllib.request.urlopen(req,timeout=25) as response:
            raw=response.read(); return json.loads(raw) if raw else {}

def seed():
    m=Marketplace(); m.add_batch('B1','P1',400,10); m.add_batch('B2','P2',300,10); return m

def run():
    workers=Workers(seed()); client=RestClient(os.getenv('CAMUNDA_REST_URL','http://localhost:8080/v2'))
    print('Starting local workers:', ', '.join(workers.handlers),flush=True)
    while True:
        for kind in workers.handlers:
            try:
                jobs=client.post('/jobs/activation',{'type':kind,'worker':'bfrn-python','timeout':60000,'maxJobsToActivate':5,'requestTimeout':100}).get('jobs',[])
                for job in jobs:
                    key=job['jobKey']
                    try: result=workers.dispatch(kind,job.get('variables',{}),key)
                    except Exception as exc:
                        client.post(f'/jobs/{key}/failure',{'retries':max(0,job.get('retries',1)-1),'errorMessage':str(exc),'retryBackOff':1000}); continue
                    client.post(f'/jobs/{key}/completion',{'variables':result}); print('Completed',kind,key,flush=True)
            except (OSError,urllib.error.URLError) as exc:
                print('Camunda request failed:',exc,flush=True); time.sleep(3); break
        time.sleep(.2)

if __name__=='__main__': run()
