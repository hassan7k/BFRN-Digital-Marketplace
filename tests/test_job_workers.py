import pytest
from src.job_workers import Workers, seed

@pytest.fixture
def w(): return Workers(seed())

def buy(w):
    return w.dispatch('process-payment',{'customerId':'C1','basketItems':{'B1':2,'B2':1}})['orderId']

def incident(w):
    oid=buy(w)
    return w.dispatch('isolate-batch',{'customerId':'C1','orderId':oid,'batchId':'B1','issue':'contamination'})['incidentId']

@pytest.mark.parametrize('kind',['validate-stock','split-order','calculate-order-total'])
def test_basket(w,kind):
    r=w.dispatch(kind,{'customerId':'C1','basketItems':{'B1':2,'B2':1}})
    assert r.get('stockValid',r.get('orderTotal')==1100)

def test_invalid_stock(w): assert not w.dispatch('validate-stock',{'customerId':'C1','basketItems':{'B1':99}})['stockValid']
def test_payment_failure(w):
    assert not w.dispatch('process-payment',{'customerId':'C1','basketItems':{'B1':2},'simulatePaymentSuccess':False})['paymentSuccessful']
    assert w.market.stock('B1')==10

def test_inventory(w): assert w.dispatch('update-inventory',{'orderId':buy(w)})['remainingStock']=={'B1':8,'B2':9}
def test_commission(w): assert w.dispatch('calculate-commission',{'orderId':buy(w)})['producerPayment']=={'P1':760,'P2':285}
@pytest.mark.parametrize('accept',[True,False])
def test_settle(w,accept):
    r=w.dispatch('settle-producers',{'orderId':buy(w),'producerDecisions':{'P1':accept,'P2':True}})
    assert r['orderStatus']==('fulfilled' if accept else 'refunded')
@pytest.mark.parametrize('kind',['notify-producers','notify-customer'])
def test_notify(w,kind): assert w.dispatch(kind,{'simulateNotificationSuccess':False})['notificationStatus']=='retry_pending'
def test_record_payment(w): assert w.dispatch('record-payment-result',{'paymentStatus':'failed'})['paymentRecorded']
def test_unavailable(w): assert w.dispatch('handle-unavailable-items',{})['requiresBasketAmendment']
@pytest.mark.parametrize('kind',['trace-batch','retrieve-product-details','identify-affected-orders','identify-affected-customers','request-batch-logs'])
def test_trace(w,kind): assert w.dispatch(kind,{'incidentId':incident(w)})['affectedCustomerIds']==['C1']
@pytest.mark.parametrize('kind,confirmed',[('restore-stock',False),('recall-and-refund',True),('process-refund',True)])
def test_resolution(w,kind,confirmed):
    v={'incidentId':incident(w),'batchLogs':{'batch':'B1','hygiene':'checked'},'incidentConfirmed':confirmed}
    v.update(w.dispatch('receive-batch-logs',v)); assert w.dispatch('send-investigation-package',v)['investigationReady']
    v.update(w.dispatch(kind,v)); assert v['productStatus']==('recalled' if confirmed else 'available')
    if confirmed: assert w.dispatch('apply-penalty',v)['penaltyRecorded']
    assert w.dispatch('close-and-notify',v)['incidentStatus']=='closed'
def test_human_decision(w):
    with pytest.raises(ValueError): w.dispatch('recall-and-refund',{'incidentId':incident(w),'incidentConfirmed':False})
def test_notification_results(w):
    r=w.dispatch('notify-affected-customers',{'affectedCustomerIds':['C1'],'simulateNotificationSuccess':False})
    assert w.dispatch('record-notification-results',r)['failedNotifications']==['C1']
def test_retry(w):
    v={'customerId':'C1','basketItems':{'B1':2}}
    assert w.dispatch('process-payment',v,'123')==w.dispatch('process-payment',v,'123')
    assert w.market.stock('B1')==8
