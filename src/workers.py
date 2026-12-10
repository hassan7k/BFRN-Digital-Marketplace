"""Food safety message integration using the existing marketplace and workers."""
import os
from .job_workers import Workers, RestClient, seed, run

class FoodSafetyWorkers(Workers):
    def __init__(self, market, client):
        super().__init__(market)
        self.client = client
        self.handlers.update({'publish-complaint': self.complaint,
            'request-batch-logs': self.request, 'publish-batch-logs': self.publish_logs,
            'receive-batch-logs': self.receive, 'send-investigation-package': self.escalate,
            'close-and-notify': self.close_publish})

    def publish(self, name, key, variables):
        self.client.post('/messages/publication', {'name': name, 'correlationKey': key,
            'timeToLive': 3600000, 'messageId': name + ':' + key, 'variables': variables})

    def complaint(self, v):
        key = v['orderId'] + ':' + v['batchId']
        data = {k:v[k] for k in ('customerId','orderId','batchId','issue')}
        data['complaintKey'] = key
        self.publish('bfrn-complaint', key, data)
        return {'complaintKey': key}

    def request(self, v):
        data = {**super().request_logs(v), 'incidentId':v['incidentId']}
        self.publish('bfrn-log-request', v['incidentId'], data)
        return data

    def publish_logs(self, v):
        logs = {'batch':v['batchId'], 'hygiene':v['hygieneRecords']}
        self.publish('bfrn-batch-logs', v['incidentId'], {'batchLogs':logs})
        return {'batchLogs':logs}

    def receive(self, v):
        return super().logs(v)

    def escalate(self, v):
        data = {**super().package(v), **{k:v[k] for k in ('incidentId','complaintKey','issue','batchLogs')}}
        self.publish('bfrn-investigation', v['incidentId'], data)
        return data

    def close_publish(self, v):
        result = super().close(v)
        self.publish('bfrn-resolution', v['complaintKey'], {**result,'productStatus':v['productStatus']})
        return result

if __name__ == '__main__':
    client = RestClient(os.getenv('CAMUNDA_REST_URL','http://localhost:8080/v2'))
    market = seed()
    order = market.checkout('C1', {'B1':2,'B2':1})
    print('Sample purchase:', order['id'], 'customer C1, batch B1 or B2', flush=True)
    run(FoodSafetyWorkers(market, client), client)
