# Service Tasks and Automated Business Logic

Service tasks automate business processes in Camunda without manual input.

## Multi-Vendor Trading and Payment

| Service task | Business logic |
|---|---|
| Validate stock | Check whether the requested quantity is available. |
| Split order | Group products by producer. |
| Process payment | Use a simulated payment service. |
| Calculate commission | Deduct the 5% marketplace commission. |
| Update inventory | Reduce stock after successful payment. |
| Notify producers | Send confirmed order details. |

Commission = producer subtotal × 0.05.

If stock is insufficient or payment fails, the customer can amend the order or retry payment as appropriate.

## Food Safety and Traceability

| Service task | Business logic |
|---|---|
| Retrieve product | Identify the affected product and producer. |
| Identify customers | Find customers who purchased the affected product. |
| Suspend product | Prevent further sales when suspension is authorised. |
| Notify customers | Send safety notifications and record their status. |

Failed notifications should be recorded for retry or manual follow-up.

## Camunda Integration

Process variables such as `stockValid`, `paymentStatus` and `notificationStatus` control gateway decisions and exception paths.

These are proposed service tasks. Implementation and testing are still required.
