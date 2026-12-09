# STANDARD OPERATING PROCEDURE

## Shipment Processor Triage, Error Handling, and Stuck Order Resolution

**OMS Modernization | Shipment Processor (gdx-svc-ordr-shipment-processor)**

> **Safety principle:** Never manually retry or replay a shipment until you have confirmed whether
> the shipment was already created/updated successfully. Retrying a shipment that already went
> through can create a duplicate shipment or shipment line.

---

## 1. What This Document Covers

This guide helps you investigate and resolve orders that are **stuck in shipment processing** -
meaning the shipment was not created, not updated, or the shipment status was not sent to the
other teams/systems that need it (Settlement, Order).

It covers two kinds of shipment requests. Both flows create the shipment and auto-ship it together
(the shipment is created and shipped in the same flow) - they differ only in who sends the order
and what triggers the shipment:

| Order type | What happens | Who sends it |
|---|---|---|
| **New shipment (fulfillment process sends)** | A new shipment record is created and auto-shipped based on the fulfillment release event | **Instacart, Groupon, and Uber** orders |
| **New shipment (membership-adapter sends)** | A new shipment record is created and auto-shipped based on the shipment update event | **Web-Membership** orders |

Use this guide when:

- A customer order is not progressing (stuck) and the shipment status hasn't updated.
- An order appears to be missing a shipment record entirely.
- The order shows as processed on our side, but Settlement/Order say they never received the
  shipment status update.
- An error code is reported against the order and you need to know whether it is safe to retry.

---

## 2. First 10-Minute Triage: Where to Look First

| Priority | Look here first | What to capture | Decision |
|---|---|---|---|
| 1 | Alert / incident / order details | Environment, Order ID, Fulfillment ID, Shipment ID, which flow is affected (new shipment create vs shipment update), correlation ID, timestamps, which channel/subscription delivered the message | Establish exact scope; avoid guessing against a sample Order ID. |
| 2 | Transaction status for the Order ID (Section 3.1 query) | Latest status, failed step, completed steps | `FAILED` -> go to the linked error details. `COMPLETED` with no downstream status event -> check the status-update/event journal step. No row found -> message may not have reached this service yet. |
| 3 | Linked error details (Section 3.1, second query) | Error message, error code, attempt count, retry limit, status, next retry time, channel | Classify retryable vs non-retryable (see [Section 8](#8-error-code-reference)) and check whether it is still eligible for automatic retry. |
| 4 | Existing shipment record (Section 3.3 query) | Existing shipment by Order ID/Fulfillment ID/Shipment ID; status codes/descriptions | Confirm whether the shipment was actually created/updated already despite an apparent failure, so you avoid causing a duplicate. |
| 5 | Downstream system evidence (Shipment system / Order Details system) | Request/response logs, response code, whether retries were attempted and exhausted | Processed successfully: do not replay the create/update. Not processed (temporary error, retries exhausted): safe-retry candidate. Unknown/ambiguous: escalate, keep the order marked as failed. |
| 6 | Message delivery state (subscription/queue) | Redelivery count, reason the message is being rejected, which subscription/channel it is on | A message repeatedly failing with no linked error record usually means it never reached the normal processing steps (e.g. malformed data) rather than a tracked step failure - see [Section 6.5](#65-order-is-stuck-with-no-error-logged-at-all). This service has no separate failure queue - a problem message keeps being redelivered on its original channel until it is fixed or acknowledged. |
| 7 | Status-update/event journal record | Whether the shipment-status update was recorded/sent for this transaction | Missing downstream update with a completed order status -> use Event Replay (Section 7). |

> **Stop condition:** If the downstream system outcome (Shipment system / Order Details system)
> cannot be confirmed (ambiguous timeout, no response captured), do not manually retry or replay.
> Leave the order marked as failed and escalate to engineering/on-call.

---

## 3. Standard Query Pack

These queries are typically run by engineering or a DBA. Share the Order ID, Fulfillment ID, and
order type when requesting a lookup.

### 3.1 Find the latest status and error for an order

```sql
-- Replace placeholders; add environment-qualified table names if required.
SELECT *
FROM TransactionHeaderState
WHERE orderId = '<ORDER_ID>'
  AND transactionId = '<TRANSACTION_ID>'   -- e.g. SHIPMENT_CREATE (Instacart/Groupon/Uber) | SHIPMENT_UPDATE (Web Membership)
ORDER BY createdTs DESC;

SELECT *
FROM TransactionErrors
WHERE transactionHeaderStatePk = '<TRANSACTION_HEADER_STATE_PK>'
ORDER BY createdTs DESC;
```

### 3.2 Find orders waiting on the next automatic retry

```sql
SELECT th.orderId, th.transactionId, th.failedStep, te.*
FROM TransactionErrors te
JOIN TransactionHeaderState th
  ON th.transactionHeaderStatePk = te.transactionHeaderStatePk
WHERE te.status = 'OPEN'
  AND te.errorCount < te.maxRetryCount
  AND te.retryTs <= CURRENT_TIMESTAMP()
ORDER BY te.createdTs ASC;
```

### 3.3 Check whether a shipment already exists

```sql
SELECT ShipmentPk, ShipmentId, OrderId, OriginalSaleOrderId, FulfillmentId,
	   StatusDesc, MaxStatusCode, MinStatusCode, MaxStatusDesc, MinStatusDesc
FROM Shipment
WHERE OrderId = '<ORDER_ID>'
   OR FulfillmentId = '<FULFILLMENT_ID>';
```

### 3.4 Look up the status update record (for Event Replay)

```sql
SELECT * FROM `p-609-tst-ordr-core-sbx.oms_dataset.EventJournal`
WHERE orderId = '<OrderId>' AND transactionId LIKE '%SHIPMENT%';
```

> Any direct data changes (resetting a retry count, forcing a status, etc.) must go through the
> standard, peer-reviewed production change process - request these through engineering rather
> than performing them directly.

---

## 4. Classification and Resolution Decision

| What you see | What it means | What to do |
|---|---|---|
| Error says required order/shipment info is missing (see error codes ending `E00001`, `E00002`, `E00003`, `E00005`, `E00009`, `E00011`, `E00017` in Section 9) | The order data sent to us was incomplete | Do **not** retry. The source system (Fulfillment for Instacart/Groupon/Uber, or the Membership adapter for Web) needs to resend the order with the correct information. Escalate to the source-system team. |
| Error says "unsupported transaction" (`E00012`) | The order was sent in a format/type we don't support | Do **not** retry. Escalate to engineering - this needs a source-system fix. |
| Error says "existing shipment not found" (`E00013`) on a Web/Membership update | The update arrived before the original shipment was created, or the create never happened | Check whether a shipment already exists for this order/fulfillment (Section 3.3). If it doesn't exist yet, the original create needs to be resolved first - escalate to engineering to confirm. |
| Error relates to a temporary connection/service issue (`E00006`, `E00007`, `E00010`, `E00018` with a timeout/connection message) | A downstream system (Shipment system or Order Details) was temporarily unavailable | This is usually safe to retry once the downstream system is healthy again. See Section 7. |
| Error says "duplicate transaction" (`E00004`) | This exact order update was already processed before | Do **not** retry - this is expected protection against double-processing. If it keeps happening for new orders, escalate to engineering. |
| Shipment record already exists/looks correct, but the order status still shows as failed | Our records are out of sync, but the shipment itself is fine | Do **not** retry the shipment creation/update again (this risks creating a duplicate). If the only thing missing is the status update to Settlement/Order/Lister, use Event Replay (Section 8). |
| Status shows COMPLETED, but Settlement/Order/Lister say they never received the update | The shipment was processed correctly, but the notification to other teams did not go out | Use Event Replay (Section 8) - do not touch the shipment itself. |
| Order is stuck with no error at all, and no transaction record found | The order never reached this service, or something failed before it could be logged | Escalate to engineering with the Order ID, Fulfillment ID, and timestamp - this needs log investigation and is not something to retry yourself. |

---

## 5. Shipment Flow Runbook

| Flow / condition | Look first | Expected / recovery action |
|---|---|---|
| New shipment create (Instacart/Groupon/Uber) fails while saving the shipment | Linked error details (Section 3.1), Shipment system logs | If the failure was a temporary connection/service issue and retries are not yet exhausted, the system already retries automatically in the background; if it still shows failed, use the standard retry process (Section 7.1). |
| Shipment update (Web/Membership) fails because the existing shipment wasn't found | Existing shipment record by Order ID/Fulfillment ID/Shipment ID (Section 3.3) | Confirm the original shipment create was processed for the same Fulfillment ID. If not, that needs to be resolved first - do not force an out-of-order update. |
| Shipment update (Web/Membership) partially completes (e.g., status updated but shipment lines missing, or vice versa) | Shipment record and completed/failed step details | Engineering resumes processing from the exact step that failed rather than re-running the whole order from scratch. |
| New shipment create processed but no shipment created, and auto-ship was expected | Auto-ship configuration setting for the channel | Verify the auto-ship setting for the relevant channel/division with engineering; this is a configuration issue, not a retry/replay issue (see Section 10). |
| Expected status update not seen by Settlement/Order/Lister | Status-update/event journal record for the transaction | Use Event Replay (Section 8) targeting the specific transaction; confirm the resent update reaches the receiving team. |
| Order stuck with no progress and no error recorded at all | Message delivery/subscription logs (message may never have reached normal processing) | Check the source system (Fulfillment for Instacart/Groupon/Uber, Membership adapter for Web) and escalate to engineering before assuming a processing bug in this service. |

---

## 6. Quick Reference by Order Type

| Order type | Common stuck reason | What to do |
|---|---|---|
| Instacart / Groupon / Uber (new shipment) | Shipment creation failed due to a temporary system issue | Confirm the shipment doesn't already exist (Section 3.3), then retry per Section 7. |
| Web / Membership (shipment update) | Update failed because the original shipment wasn't found | Confirm whether the Instacart/Groupon/Uber-style create already happened for this fulfillment. If not, that needs to be resolved first. |
| Web / Membership (shipment update) | Some of the shipment was updated but not all of it (e.g., status updated but shipment lines missing) | Escalate to engineering - this needs to resume from the exact point it stopped rather than being retried from scratch. |
| Instacart / Groupon / Uber (new shipment) | No shipment created and the order was expected to auto-ship | This is likely a configuration setting (Section 10), not an error - check with engineering whether auto-ship is turned on for the channel. |
| Any order type | Status looks fine, but other teams never got the update | Use Event Replay (Section 8). |

---

## 7. Error and Stuck-Order Procedures

### 7.1 Before you retry

1. Confirm the underlying issue (connection/service outage) has actually been resolved.
2. Confirm a shipment does **not** already exist for this order (Section 3.3) - if it does, do not
   retry; see Section 4.
3. Confirm the error is one of the "safe to retry" cases from Section 4.

### 7.2 How retries normally happen

- Most retryable errors are automatically retried on a schedule by the system itself, up to a
  limited number of attempts. You do not need to do anything for these - just monitor until the
  order moves to a completed status.
- If an order needs an **urgent** manual retry before its scheduled attempt, engineering can
  trigger this safely using the original Order ID/correlation ID so the order resumes from where it
  left off, instead of starting over. Request this through engineering/on-call rather than
  attempting it yourself.
- After any retry (automatic or manual), confirm the order reaches a completed status and that
  only one shipment/shipment line exists for it (no duplicates).

### 7.3 Retry limit reached

Each failed order is allowed a limited number of automatic retry attempts. Once that limit is
reached, the system stops retrying automatically, even though the order may still show as open.

**What to do:**

1. Confirm the order has hit its retry limit (engineering can confirm the attempt count).
2. Check whether the downstream system actually completed the shipment despite the error
   (Section 3.3) - classify as not processed, processed, or unknown.
3. If not processed and a retry is approved, engineering can reset the attempt count following the
   standard change process (requires peer review and evidence).
4. If it turns out the shipment was processed successfully despite the error, do **not** retry
   again - only use Event Replay (Section 8) if the downstream notification is missing.

### 7.4 "Duplicate order" error keeps appearing

1. This means the exact same order update was already processed before - this is expected
   protection and not a bug.
2. Confirm the order/transaction was indeed already processed (Section 3.1). If so, no action is
   needed.
3. If this error is appearing for orders that should be new, escalate to the source system
   (Fulfillment/Membership adapter) - something is re-sending an order that was already handled.

### 7.5 Order is stuck with no error logged at all

1. This usually means the order never reached our processing pipeline, or failed before it could
   be logged (for example, a badly formatted message).
2. Capture the Order ID, Fulfillment ID, channel, and approximate timestamp.
3. Escalate to engineering - this requires checking service logs and the source system to confirm
   whether the order was sent correctly and when.
4. Do not assume a fix and do not attempt to recreate the order manually; let engineering confirm
   root cause first.

---

## 8. Standard Event Journal Replay

1. Identify the transaction to replay using the transaction/error records
   (`transactionHeaderStatePk`, `orderId`, `transactionId`, `correlationId`) and confirm it is
   `COMPLETED` (i.e. the shipment side-effect from the create/update flow is correct) but the
   downstream status event is missing.
2. Retrieve the corresponding event-journal payload/headers for that transaction (Section 3.4).
3. Validate the `channelName` against the expected event/region before replay.
4. Submit the replay request through the approved Event Journal replay process so the correct
   downstream status event is republished for that specific transaction.
5. Confirm the replay was acknowledged successfully; if it is not acknowledged, the replay itself
   failed and must be retried/investigated before assuming success.
6. Verify the replayed event is consumed by the expected downstream system(s) (Settlement/Order).

> **Replay principle:** Replay the smallest correct transaction. Do not replay a chain of shipment
> events "just in case" - this risks duplicate downstream status events for Settlement/Order.
> Preserve original evidence and record the transaction/event identifiers used.

---

## 9. Error Code Reference

| Error code | What it means | Order type | Safe to retry? |
|---|---|---|---|
| `OMS-SHIP-PROC-E00001` | Fulfillment information is missing from the order | Instacart/Groupon/Uber | No - needs a corrected order |
| `OMS-SHIP-PROC-E00002` | Customer Order ID missing from the order | Instacart/Groupon/Uber | No - needs a corrected order |
| `OMS-SHIP-PROC-E00003` | Order has no fulfillment lines | Instacart/Groupon/Uber | No - needs a corrected order |
| `OMS-SHIP-PROC-E00004` | Duplicate order - already processed before | Both | No - expected behavior |
| `OMS-SHIP-PROC-E00005` | Order has no shipment lines | Web/Membership | No - needs a corrected order |
| `OMS-SHIP-PROC-E00006` | Couldn't retrieve order details from the Order system | Web/Membership | Yes, once the Order system is healthy |
| `OMS-SHIP-PROC-E00007` | Couldn't generate a shipment confirmation number | Both | Yes, once the dependency is healthy |
| `OMS-SHIP-PROC-E00008` | No shipments found on the order | Both | No |
| `OMS-SHIP-PROC-E00009` | Order payload is empty/missing | Both | No - needs a corrected order |
| `OMS-SHIP-PROC-E00010` | Shipment couldn't be saved | Both | Yes, if the failure was a temporary connection issue - confirm first |
| `OMS-SHIP-PROC-E00011` | Fulfillment ID missing - required to create a shipment | Instacart/Groupon/Uber | No - needs a corrected order |
| `OMS-SHIP-PROC-E00012` | Unsupported order type | Both | No - escalate to engineering |
| `OMS-SHIP-PROC-E00013` | Existing shipment not found for this update | Web/Membership | See Section 4/5/6 - check order sequencing first |
| `OMS-SHIP-PROC-E00015` | Order details came back empty | Web/Membership | Yes, if due to a temporary Order system issue |
| `OMS-SHIP-PROC-E00016` | Order line status not valid for shipment processing | Web/Membership | No |
| `OMS-SHIP-PROC-E00017` | Order ID missing from the order | Both | No - needs a corrected order |
| `OMS-SHIP-PROC-E00018` | General processing failure (often a downstream system issue) | Both | Yes, if the root cause was a temporary downstream failure |
| `OMS-SHIP-PROC-E00019` | Shipment quantity doesn't match ordered quantity | Web/Membership | No |
| `OMS-SHIP-PROC-E00020` | Pick ticket was cancelled | Web/Membership | No |
| `OMS-GEN-E05007` | Order/Shipment/Fulfillment ID not found in our records | Both | No |
| `OMS-GEN-E05009` | Unexpected system error | Both | No - escalate to engineering for root cause |
| `OMS-GEN-E05051` | Order tracking record couldn't be read or saved | Both | No - escalate to engineering |

---

## 10. Auto-Ship Setting (Orders Not Shipping Automatically)

Some channels are configured to automatically ship orders once fulfillment is released. If orders
for a channel are not auto-shipping as expected, this is usually a configuration setting, not a
processing error.

1. Ask engineering to confirm the auto-ship setting for the affected channel (the setting is
   centrally managed and cannot be changed directly).
2. The setting is managed in
   [businessconfig.json](https://github.com/nxt-costco-com/gdx-svc-ordr-core-businessconfig-api/blob/main/config/businessconfig/shipment/businessconfig.json)
   under the `SHIPMENT.AUTOSHIP` config key - engineering can check this to confirm the current
   value for the affected channel/environment.
3. If it needs to change, engineering updates the value via PR in the file above, then updates the
   corresponding Terraform repo
   ([firestore-tst.yaml](https://github.com/nxt-costco-com/gcp-gdx-tf-ordr-shipment-env/blob/main/.github/workflows/firestore-tst.yaml))
   once the PR merges and the pipeline builds an image.
4. Engineering syncs the Business Config API application and restarts the Shipment Processor
   application so the updated config takes effect, then confirms the new setting is active.
5. Setting value meaning: **Y** - shipments auto-ship after fulfillment; **N** - shipments require
   manual intervention before shipping. Only `Y`/`N` are valid values.
