import asyncio
import grpc
import json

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


# || Order Intake || #
@worker.task(task_type="receive-order-details")
async def receive_order_details(orderId="BRFN-TEST", orderItems=None, orderItemsJson=None, orderTotal=0):
    if orderItems is None and orderItemsJson:
        try:
            orderItems = json.loads(orderItemsJson)
        except (TypeError, json.JSONDecodeError) as error:
            raise ValueError("Basket items must be valid JSON.") from error
    if not isinstance(orderItems or [], list):
        raise ValueError("Basket items must be a JSON array.")
    return {
        "orderDetailsReceived": True,
        "orderId": orderId,
        "orderItems": orderItems or [],
        "orderTotal": round(float(orderTotal or 0), 2),
    }


@worker.task(task_type="group-order-items")
async def group_items_by_producer(orderItems=None):
    grouped = group_order_items(orderItems)
    return {
        "groupedOrderItems": grouped,
        "producerCount": len(grouped),
    }


@worker.task(task_type="calculate-order-total")
async def calculate_order_total(orderItems=None, orderTotal=None):
    if orderTotal is None:
        total = sum(
            float(item.get("unitPrice", 0)) * int(item.get("quantity", 0))
            for item in (orderItems or [])
        )
    else:
        total = float(orderTotal)
    return {"orderTotal": round(total, 2)}


# || Validation || #
@worker.task(task_type="check-stock")
async def check_stock(stockAvailable=True, unavailableItems=None):
    return {
        "stockAvailable": bool(stockAvailable),
        "unavailableItems": unavailableItems or [],
    }


@worker.task(task_type="validate-order")
async def validate_order(stockAvailable=True, orderTotal=0):
    return {
        "stockAvailable": bool(stockAvailable),
        "orderTotal": round(float(orderTotal or 0), 2),
        "orderValid": bool(stockAvailable) and float(orderTotal or 0) >= 0,
    }


@worker.task(task_type="identify-unavailable-items")
async def identify_unavailable_items(stockAvailable=True, unavailableItems=None):
    items = unavailableItems or []
    return {
        "unavailableItems": items,
        "hasUnavailableItems": (not bool(stockAvailable)) or bool(items),
    }


@worker.task(task_type="notify-customer-unavailable")
async def notify_customer_unavailable(orderId="BRFN-TEST", unavailableItems=None):
    return {
        "customerNotificationStatus": "SIMULATED",
        "notificationOrderId": orderId,
        "notifiedUnavailableItems": unavailableItems or [],
    }


# || Payment and Commission || #
@worker.task(task_type="calculate-commission")
async def calculate_commission(orderTotal=0, commissionRate=0.05):
    commission = calculate_commission_amount(orderTotal, commissionRate)
    total = float(orderTotal or 0)
    return {
        "commissionRate": float(commissionRate),
        "commissionAmount": float(commission),
        "producerPayoutTotal": round(total - float(commission), 2),
    }


@worker.task(task_type="request-payment")
async def request_payment(paymentShouldSucceed=True, orderId="BRFN-TEST"):
    return {
        "paymentSuccessful": bool(paymentShouldSucceed),
        "paymentReference": f"BRFN-SANDBOX-{orderId}",
        "paymentProvider": "SIMULATED_SANDBOX",
    }


@worker.task(task_type="record-payment-failure")
async def record_payment_failure(paymentReference=None):
    return {"paymentStatus": "FAILED", "paymentReference": paymentReference}


@worker.task(task_type="record-payment-success")
async def record_payment_success(paymentReference=None):
    return {"paymentStatus": "PAID", "paymentReference": paymentReference}


# || Producer Fulfilment || #
@worker.task(task_type="create-producer-suborders")
async def create_suborders(orderItems=None):
    return {"producerSuborders": group_order_items(orderItems)}


@worker.task(task_type="send-suborders-to-producers")
async def send_suborders_to_producers(allProducersCanFulfil=True):
    return {
        "allProducersCanFulfil": bool(allProducersCanFulfil),
        "producerOrdersSent": True,
    }


@worker.task(task_type="record-producer-rejection")
async def record_producer_rejection(producerId=None, orderId=None, rejectionReason=None):
    return {
        "producerResponseStatus": "REJECTED",
        "rejectedProducerId": producerId,
        "rejectedOrderId": orderId,
        "producerRejectionReason": rejectionReason or "Producer unable to fulfil",
    }


@worker.task(task_type="prepare-producer-order")
async def prepare_producer_order(producerId=None, producerSuborders=None):
    return {
        "producerOrderPrepared": True,
        "preparedProducerId": producerId,
    }


@worker.task(task_type="confirm-producer-fulfilment")
async def confirm_producer_fulfilment(allProducersCanFulfil=True, producerId=None):
    return {
        "producerFulfilmentConfirmed": bool(allProducersCanFulfil),
        "producerFulfilmentStatus": "CONFIRMED" if allProducersCanFulfil else "UNAVAILABLE",
        "producerId": producerId,
    }


@worker.task(task_type="handle-unavailable-items")
async def handle_unavailable_items(refundRequired=False, unavailableItems=None):
    return {
        "fulfilmentExceptionStatus": "REVIEWED",
        "refundRequired": bool(refundRequired),
        "unavailableItems": unavailableItems or [],
    }


# || Producer Settlement || #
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
    print("BRFN workers connected. Listening for Zeebe jobs...")
    await worker.work()


if __name__ == "__main__":
    try:
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        print("BRFN workers shutting down...")
    finally:
        loop.run_until_complete(channel.close())
        loop.close()
