
"""BRFN Camunda 8 workers. Payments and notifications are simulated."""

import asyncio
import grpc

from pyzeebe import ZeebeWorker

from brfn_logic import (
    calculate_commission_amount,
    calculate_producer_settlements,
    group_order_items,
)


# || Camunda Connection || #
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

channel = grpc.aio.insecure_channel("localhost:26500")
worker = ZeebeWorker(channel)


# || Order Validation || #
@worker.task(task_type="validate-order")
async def validate_order(stockAvailable=True, orderTotal=0):
    return {
        "stockAvailable": bool(stockAvailable),
        "orderTotal": round(float(orderTotal), 2),
    }


# || Commission || #
@worker.task(task_type="calculate-commission")
async def calculate_commission(orderTotal=0, commissionRate=0.05):
    commission = calculate_commission_amount(orderTotal, commissionRate)
    total = float(orderTotal)

    return {
        "commissionRate": float(commissionRate),
        "commissionAmount": float(commission),
        "producerPayoutTotal": round(total - float(commission), 2),
    }


# || Payment || #
@worker.task(task_type="request-payment")
async def request_payment(paymentShouldSucceed=True):
    return {
        "paymentSuccessful": bool(paymentShouldSucceed),
        "paymentReference": "BRFN-TEST-PAYMENT",
    }


@worker.task(task_type="record-payment-failure")
async def record_payment_failure(paymentReference=None):
    return {
        "paymentStatus": "FAILED",
        "paymentReference": paymentReference,
    }


@worker.task(task_type="record-payment-success")
async def record_payment_success(paymentReference=None):
    return {
        "paymentStatus": "PAID",
        "paymentReference": paymentReference,
    }


# || Producer Orders || #
@worker.task(task_type="create-producer-suborders")
async def create_suborders(orderItems=None):
    return {
        "producerSuborders": group_order_items(orderItems)
    }


@worker.task(task_type="send-suborders-to-producers")
async def send_suborders_to_producers(allProducersCanFulfil=True):
    return {
        "allProducersCanFulfil": bool(allProducersCanFulfil),
        "producerOrdersSent": True,
    }


@worker.task(task_type="handle-unavailable-items")
async def handle_unavailable_items(refundRequired=False):
    return {
        "fulfilmentExceptionStatus": "REVIEWED",
        "refundRequired": bool(refundRequired),
    }


# || Settlement || #
@worker.task(task_type="calculate-producer-settlements")
async def calculate_settlements(producerSuborders=None, commissionRate=0.05):
    return {
        "producerSettlements": calculate_producer_settlements(
            producerSuborders,
            commissionRate,
        )
    }


@worker.task(task_type="process-producer-settlements")
async def process_producer_settlements(producerSettlements=None):
    settlements = producerSettlements or []

    return {
        "settlementsProcessed": True,
        "numberOfProducerSettlements": len(settlements),
    }


# || Notifications || #
@worker.task(task_type="send-notifications")
async def send_notifications(orderId="DEMO-ORDER"):
    return {
        "notificationStatus": "SIMULATED",
        "notificationOrderId": orderId,
    }


# || Worker Startup || #
async def main():
    await worker.work()


if __name__ == "__main__":
    try:
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        print("Worker shutting down...")
    finally:
        loop.run_until_complete(channel.close())
        loop.close()
