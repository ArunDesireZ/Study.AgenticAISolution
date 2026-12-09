# Classic OMS Order Creation - Technical Flow

## 1. Scope, Analysis Mode, And Evidence

Source-only analysis of the Classic OMS manual order-creation wizard, including ordinary single-order entry and the specialized Holiday Import spreadsheet route. The spreadsheet route builds one manual order with multiple ship-to groups; it is not evidence of a general bulk job that creates many separate orders. Order update, clone, credit, exchange, recharge, automatic imports, and general batch processing are out of scope.

No binaries or DLLs were inspected; no project was built, package restored, application or test executed, or live service/database/queue contacted. The available UI is ASP.NET Web Forms with Telerik controls and authored JavaScript. No React implementation was established for this flow. Configuration values and runtime outcomes are not established by source.

Primary UI: [CreateNewOrder.aspx](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/Orders/CreateNewOrder.aspx#L458) and [page code-behind](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/Orders/CreateNewOrder.aspx.cs#L90). The ordinary route requires manual-order access; the spreadsheet entry requires separate spreadsheet-import access. Both finish through the manual order creation event.

## 2. UI Ergonomics And Page Sequence

### Ordinary Manual Order

1. An authorized operator opens the manual-order wizard. Initial access is checked by the page. A new working order and note are prepared for the selected warehouse; the available API bootstrap also prepares settings and grid definitions in parallel, but its caller was not established as part of this Web Forms sequence.
2. The operator progresses through membership, item selection, shipping, gift messages, bill-to details, total review, payment, notes, and final review. The page contains a separate original-order-lines step for other entry modes; it is not required for a standard new order.
3. The final step is explicitly a review step. The operator chooses **Create Order** to submit. The page saves the working order and displays a creation message only when a source order number is returned; otherwise it displays a generic error. Exceptions are logged and surfaced through the same general error popup.

### Holiday Spreadsheet Import

1. Page entry checks the separate spreadsheet-import permission. The wizard opens the Holiday Import step with warehouse and Standard/Express shipping choices and accepts one `.xls` file.
2. The uploaded file is temporarily stored on the server. The page validates its spreadsheet structure and billing/shipment information. After upload, the client calls `POST /Order/GetHolidayImportData`; the helper removes the temporary file in a `finally` block.
3. The helper validates the configured item-count threshold, maps billing data and item rows, loads item and shipping details, and checks address/inventory information. The default threshold in source is 199 items and may be overridden by configuration. Invalid file structure or data is returned for correction. Items that cannot be added are included in an error message and the client does not enable Next.
4. A valid import creates one working manual order containing multiple ship-to groups, then displays billing/shipment summary. The operator continues to the same membership, review, payment, notes, final review, and Create Order stages. The import action itself does not persist the order.

No general multi-order upload, independent per-row order submission, or bulk worker was established in this scope.

## 3. Endpoint And External-Call Inventory

| ID | Owner / Category | Operation | UI step and condition |
| --- | --- | --- | --- |
| W01 | OMS Web / JSON HTTP POST | `/Order/GetHolidayImportData` | Holiday spreadsheet uploaded; processes the temporary file and returns a working order plus validation/summary data. |
| W02 | OMS Web / JSON HTTP POST | `/Order/GetNewOrderData` | Available warehouse-based working-order bootstrap. A caller in the examined Web Forms sequence was not established. |
| S01 | SkyNet / ASMX SOAP | `OrderWebService.CreateManualOrder` | Shared final save for ordinary and spreadsheet-prepared manual orders. |
| S02 | SkyNet / ASMX SOAP | Item inventory quantity update | Conditional inventory reservation for eligible order lines before persistence. Exact caller transport details depend on the Item client. |
| X01 | Order Platform / configured HTTP POST | Manual order creation adapter | Used when the order is a standard order and the manual-order platform feature is enabled. Classic processing is used if the platform result has no valid order number. |
| D01 | OMS Orders / database | Order, line, shipment, payment, hold, and note persistence through the order save path | Final save; exact statement-level database behavior is outside this bounded trace. |
| Q01 | Order processing / queued message | Imported order processing request | Queued for an eligible created order without a hold. |
| Q02 | Customer communications / queued email | Order confirmation | Conditional queueing after creation when the order is not held and an email address is available. |

W01 is wired by [HolidayImportClient.js](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderManagementClient/HolidayImportClient.js#L20) and implemented in [OrderController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/OrderController.cs#L3305). W02 is implemented at [OrderController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/OrderController.cs#L1168); use from the wizard was not proven. The SOAP mutation is [OrderWebService.asmx.cs](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs#L240). Platform routing is controlled in [OrderService.cs](../../src/Costco.BusinessServices.OrderManagement/Services/OrderService.cs#L78) and implemented by [OrderPlatformAdapter.cs](../../src/Costco.OrderPlatform.Abstractions/OrderPlatformAdapter.cs#L1104).

## 4. End-To-End Call Sequences

### Ordinary Manual Order Sequence

1. The Web Forms page checks manual-order access and initializes a warehouse-specific working order and note through the order-entry helper.
2. The operator supplies membership, items, shipping and bill-to information, payment allocations, notes, and any allowed hold. Page and control validation happens as the wizard progresses.
3. On final submission, the page saves hold selections and calls the shared order-entry finish routine. That routine adds applicable address-validation, non-credit-tender, and no-payment holds, then calls the order client.
4. The client cleans incomplete notes, propagates address-validation outcomes, sets new-order rows for insertion, maps the working data to order/note data, and calls the SOAP creation operation.
5. SkyNet checks create-order access, maps the request, and the order service selects the standard order path. If its feature is enabled, it attempts Order Platform creation. A returned order number is accepted; an empty/invalid result falls back to Classic reservation and save. Platform timeouts and selected server/gateway errors can throw rather than fall back.
6. Classic processing reserves inventory for eligible lines. A failed reservation returns line reservation results without persisting the order; the browser receives no order number. If reservation succeeds, Classic saves the order and related records in a transaction, then queues eligible downstream processing and confirmation email.
7. The client extracts the returned source order number. The page confirms creation only when that value is present. The confirmation does not establish completion of later fulfillment, payment settlement, or email delivery.

### Holiday Spreadsheet Multi-Shipment Order

1. The page checks spreadsheet-import access. The operator selects warehouse and shipping preference and uploads one `.xls` spreadsheet.
2. The server validates spreadsheet layout, billing fields, item/ship-to rows, and configured size threshold; it builds a single working order with multiple recipient shipment groups. Item master, ship method, address, and inventory checks contribute to validation and order preparation.
3. Any returned validation or item-addition message keeps the operator from advancing. A successful import displays a bill-to and shipment-count summary and enables the wizard to continue.
4. The operator completes the same later manual-order wizard and final submission as the ordinary flow. Import success is only working-order preparation; final creation and downstream processing are governed by the ordinary save sequence above.

## 5. Skynet Endpoints

### S01: Create Manual Order

1. **Overview:** Persists a new manual order and its notes for the ordinary and Holiday Import wizard. Caller: the final wizard submit through the order client.
2. **Entry Point:** ASMX SOAP `CreateManualOrder(byte[] orderDataSetArray, byte[] noteDataSetArray)`, protected by the service create-order access operation. It is not a REST route. [OrderWebService.asmx.cs](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs#L240).
3. **Step-By-Step Flow:** The Web Forms finish handler calls `NewOrderEntryFlow.Finish`; the order client maps and serializes order/note changes; SOAP deserializes them and calls `OrderService.CreateManualOrder`; standard orders use `CreateManualOrderAndReserveInventory`; successful Classic processing persists the order and returns the mutated order data. [Finish handler](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/Orders/CreateNewOrder.aspx.cs#L1201), [entry flow](../../src/Costco.OMS.Web/Costco.OMS.Common/Costco.OMS.Helper/Order/NewOrderEntryFlow.cs#L70), [client save](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.OrderManagement.Client/OrderClientObject.cs#L10508), [service dispatch](../../src/Costco.BusinessServices.OrderManagement/Services/OrderService.cs#L78).
4. **Request/Response Contracts:** Serialized order changes and optional notes; response is serialized order data containing generated order identity and source order number when available. The UI extracts the returned source number. This flow does not use a bulk-of-orders contract.
5. **Business Rules And Validation:** Requires service authorization. Order processing checks eligible line inventory before Classic save; holds affect downstream message/email handling. Address validation and payment-related conditions can create holds before the service call.
6. **Error Handling:** Exceptions propagate to the UI finish handler, which displays an error. If inventory reservation is incomplete, the Classic adapter returns without saving and the response lacks a source order number. A returned error does not always prove no record exists where a remote attempt or later failure occurred. No safe retry guarantee was established.
7. **Dependencies:** OMS order data, inventory quantity service, optional Order Platform adapter, order database, order-processing queue, payment services, and email queue. Platform routing is feature-controlled. Source: [reservation and save path](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs#L1696), [transaction and downstream actions](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs#L2872).

### S02: Inventory Quantity Update

1. **Overview:** Reserves eligible manual-order item quantities before Classic persistence.
2. **Entry Point:** Internal Item service call from the order adapter; the precise external SOAP operation contract was not expanded in this scope.
3. **Step-By-Step Flow:** New order activities supply quantities; the adapter submits reservation rows; returned reserved quantities are compared with requested quantities; incomplete reservation returns the order data without proceeding to Classic save.
4. **Request/Response Contracts:** Item, warehouse, quantity, reservation action, and a line reference are sent; returned reservation quantities determine line-level reserve state.
5. **Business Rules And Validation:** Service/custom/fee lines, nonnumeric items, and lines not configured to decrement site inventory are excluded from reservation as implemented.
6. **Error Handling:** Inventory-call exceptions are not uniformly converted into a business failure in this method; downstream behavior depends on the client/service. Incomplete returned quantities prevent Classic persistence.
7. **Dependencies:** Item inventory service and, after successful save, conditional website inventory updates. Detailed remote inventory semantics are outside available evidence.

## 6. Other Endpoints And Integrations

### W01: Holiday Spreadsheet Validation And Mapping

1. **Overview:** Convert the uploaded holiday spreadsheet into a working manual order; it does not create the order.
2. **Entry Point:** JSON HTTP POST `/Order/GetHolidayImportData`, called by the Holiday Import client after upload. The browser sends the temporary filename, warehouse, and shipping choice.
3. **Step-By-Step Flow:** The controller passes the request to the holiday helper; the helper reads and validates the spreadsheet, maps one billing profile and multiple item/ship-to rows, enriches them from item/shipping/address/inventory sources, returns working order and summary data, and deletes the temporary file in `finally`.
4. **Request/Response Contracts:** Request contains temporary file reference, selected warehouse, and shipping choice. Response contains working order/note data, validation messages, summary data, grid and settings information. No final order number is returned at this stage.
5. **Business Rules And Validation:** One `.xls` file is processed. Item count is limited by the configured holiday-import maximum (source fallback 199). Billing/shipping fields, item details, supported item types, tax configuration, destination restrictions, address, and inventory are checked. Item-add failures are surfaced in the response.
6. **Error Handling:** Spreadsheet format, missing columns, invalid data, oversized files, and item-level failures produce error information; the UI blocks advancing when the response contains errors. A failed HTTP callback may only log details; no automatic retry is established.
7. **Dependencies:** Temporary server file storage, item and shipping lookups, address validation, inventory checks, application settings, and the shared manual-order wizard. Source: [HolidayImportHelper.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/HolidayImportHelper.cs#L65), [client response handling](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderManagementClient/HolidayImportClient.js#L50).

### W02: Warehouse-Based New Order Bootstrap

1. **Overview:** Produces an empty working order, notes, settings, and grid definitions.
2. **Entry Point:** JSON HTTP POST `/Order/GetNewOrderData`, with warehouse number in the request body.
3. **Step-By-Step Flow:** Controller calls the new-order business handler; order setup, settings, and grid structures are prepared in parallel.
4. **Request/Response Contracts:** Warehouse identifier in; new-order working data, notes, settings, grids, and full-tender access result out.
5. **Business Rules And Validation:** Access checks and settings influence available wizard behavior; the Web Forms page's exact use of this endpoint was not established, so it is recorded as an available bootstrap action rather than an asserted call in W01.
6. **Error Handling:** Missing cached login returns no response object from this controller method; other failures propagate through framework handling. No endpoint-specific retry behavior was found.
7. **Dependencies:** Order-entry initialization, access checks, application settings, and grid definitions. Source: [OrderController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/OrderController.cs#L1168), [business handler](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/CreateNewOrder.cs#L77).

### X01: Order Platform Manual Order Adapter

1. **Overview:** Optional order-creation route for eligible standard orders.
2. **Entry Point:** Configured HTTP POST through the Order Platform adapter; deployed address is not asserted.
3. **Step-By-Step Flow:** Order service checks the manual-order feature flag, sends order/note data to the adapter, decodes a returned order data set, and accepts it only when a valid source order number is present; otherwise it continues through the Classic reservation/save path.
4. **Request/Response Contracts:** Order and optional note data are converted to XML, Base64 encoded, and posted; response XML carries encoded order data. This is an integration boundary, not a bulk creation API.
5. **Business Rules And Validation:** Only standard order type plus enabled feature flag enters this branch.
6. **Error Handling:** Empty or ordinary non-timeout web failures return empty order data, which permits Classic fallback. Timeout and selected server/gateway errors are rethrown, so fallback is not guaranteed for every platform failure.
7. **Dependencies:** Deployment configuration, shared API timeout, platform service, and Classic order/inventory save fallback. Platform-internal processing is not visible here.

## 7. Coverage And Open Questions

- Traced ordinary manual order entry, the dedicated Holiday Import spreadsheet route, their shared final save, optional Order Platform routing, and conditional inventory, queue, and confirmation-email boundaries.
- The Holiday Import route creates one order with multiple shipments; it does not demonstrate creation of many independent orders in one batch.
- UI authorization and feature-flag values were not verified in a live deployment. The precise inventory SOAP contract, full payment-provider behavior, downstream processing completion, and queue/email delivery remain outside this source trace.
- The default and configured spreadsheet maximum were not read from a live environment. Error messages and validation behavior reflect available source only, not a tested spreadsheet.
- No build, runtime, binary, or test verification was performed; this is a source-only static analysis.
