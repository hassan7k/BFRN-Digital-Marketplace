"""
BRFN worker code

A worker is a small Python function that carries out a task from the
Camunda process. Camunda sends the task to this file, the function does
the work, and the result is sent back to Camunda.

This is a demonstration:
- Payments are simulated. No real money is taken.
- Notifications are simulated. No emails or texts are sent.
"""

import asyncio
from pyzeebe import ZeebeClient, ZeebeWorker


# Connect to the local Camunda 8 Run Zeebe gateway.
client = ZeebeClient("localhost:26500")
worker = ZeebeWorker(client)


# 1. Check whether the products in the order are available.
@worker.task(task_type="validate-order")
async def validate_order(stockAvailable=True, orderTotal=0):
    return {
        "stockAvailable": stockAvailable,
        "orderTotal": round(float(orderTotal), 2)
    }


# 2. Calculate the marketplace's 5% commission.
@worker.task(task_type="calculate-commission")
async def calculate_commission(orderTotal=0):
    commission_rate = 0.05
    commission = float(orderTotal) * commission_rate
    producer_payment = float(orderTotal) - commission

    return {
        "commissionRate": commission_rate,
        "commissionAmount": round(commission, 2),
        "producerPayoutTotal": round(producer_payment, 2)
    }


# 3. Simulate a payment result.
@worker.task(task_type="process-payment")
async def process_payment(paymentShouldSucceed=True):
    return {
        "paymentSuccessful": paymentShouldSucceed,
        "paymentReference": "BRFN-TEST-PAYMENT"
    }


# 4. Split the order into separate orders for each producer.
@worker.task(task_type="create-producer-suborders")
async def create_suborders(orderItems=None):
    producer_orders = {}

    if orderItems is None:
        orderItems = []

    for item in orderItems:
        producer = item["producerId"]
        if producer not in producer_orders:
            producer_orders[producer] = []
        producer_orders[producer].append(item)

    suborders = []

    for producer, items in producer_orders.items():
        suborders.append({
            "producerId": producer,
            "items": items
        })

    return {"producerSuborders": suborders}


# 5. Calculate how much each producer should receive.
@worker.task(task_type="calculate-settlements")
async def calculate_settlements(producerSuborders=None):
    settlements = []

    if producerSuborders is None:
        producerSuborders = []

    for suborder in producerSuborders:
        total = 0

        for item in suborder["items"]:
            item_total = float(item["unitPrice"]) * int(item["quantity"])
            total += item_total

        commission = total * 0.05
        producer_payment = total - commission

        settlements.append({
            "producerId": suborder["producerId"],
            "grossAmount": round(total, 2),
            "commissionAmount": round(commission, 2),
            "settlementAmount": round(producer_payment, 2)
        })

    return {"producerSettlements": settlements}

# 6. Record that the order notification would be sent.
@worker.task(task_type="send-notifications")
async def send_notifications(orderId="DEMO-ORDER"):
    return {
        "notificationStatus": "SIMULATED",
        "notificationOrderId": orderId
    }


# Keep the worker running so it can receive tasks from Camunda.
async def main():
    await worker.work()


if __name__ == "__main__":
    asyncio.run(main())
