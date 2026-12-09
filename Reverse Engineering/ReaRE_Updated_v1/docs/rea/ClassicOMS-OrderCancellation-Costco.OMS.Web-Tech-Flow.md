# Classic OMS Order Cancellation - Technical Flow

## 1. Scope, Analysis Mode, And Evidence

Source-only analysis of operator-initiated Order Cancellation in Classic OMS, including standard order/line cancellation, its batch branch, and advanced order/fulfilment cancellation. Purchase-order cancellation, return cancellation, reversal of cancellation, and unrelated automatic cancellation entry points are outside scope.

No assemblies were inspected, projects built, packages restored, applications or tests executed, or live systems contacted. The solution's UI project paths do not directly match the available nested source tree; evidence uses the actual available source paths. Deployed configuration, live permissions, and external outcomes are not established by static source.

The standard handler [CancelOrder.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/CancelOrder.cs#L418) checks the latest order version and item exclusions before saving. Its batch branch reports submission rather than completion and directs the operator to Batch Processing Results. The advanced handler [CancelOrderAdvanced.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/CancelOrderAdvanced.cs#L90) returns separate response text and item-cancellation success information.

## 2. UI Ergonomics And Page Sequence

### Standard Cancellation

1. Order Master or its context action opens the Cancel Order/Lines control. The client also contains batch-processing and held-order entry variants. The control is [CancelOrder.ascx](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/UserControls/OrdersClient/CancelOrderClient/CancelOrder.ascx); its [client manager](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderClient/CancelOrderClient/CancelOrder.js#L1) preserves originating context.
2. W01 loads access, lock/version status, order candidates, fulfilment items, warehouse choices, and grid structure. The handler executes these preparatory operations in parallel, not a serial service sequence. Warehouse choices are limited to OMS warehouses accessible to the user. An access, exclusion, or lock response prevents entry.
3. Operator selects order lines and uses Auto Fill Cancel Quantity or Update Cancel Quantity. Open quantity is ordered minus cancelled minus shipped. W03 supplies active cancellation reason codes, a configured default, and permission to change that reason. Linked-fee and parent/add-on selection rules apply; Continue depends on selected lines having reasons. See [selection/reason logic](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderClient/CancelOrderClient/CancelOrder.js#L482).
4. Continue opens a review with selected-line count, grid, Cancel Order Line(s), and Abort. W04 supplies hold-code access information; inaccessible holds block this UI confirmation. Abort closes the confirmation without firing submission. See [CancelOrderConfirmation.js](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderClient/CancelOrderClient/CancelOrderConfirmation.js#L44).
5. Confirm invokes W05. The client builds its source-order string once per selected line, without deduplication. Consequently multiple selected lines can produce a comma-separated string even for one order; the handler's batch-versus-direct selection must not be described as strictly the number of distinct orders.
6. Results use application popup data, not HTTP success alone. Standard success acknowledgement closes/refreshes the working context; batch acknowledgement instructs the operator to inspect Batch Processing Results. AJAX error callbacks inspected here log returned errors but do not establish a guaranteed visible recovery message or an automatic retry.

The legacy standalone [Forms/Orders/CancelOrder.aspx.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/Orders/CancelOrder.aspx.cs#L44) uses initial page authorization, reads one or more order IDs, initializes the legacy control, and opens a popup. It requires the advanced-cancellation access operation at page entry; this is separate from the standard JSON bootstrap permission. Do not equate this page with a React route.

### Advanced Cancellation

1. The Order Master advanced control or [Common Tasks standalone page](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/CommonTasks/CancelOrderAdvanced.aspx#L1) opens cancellation of order items with associated purchase orders/picktickets. The standalone page hosts the legacy Web Forms control; the client variant uses [CancelOrderAdvancedManager.js](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderClient/CancelOrderAdvancedClient/CancelOrderAdvancedManager.js#L2400).
2. W06 loads order and fulfilment data, lookup choices, grid definitions, and an empty working cancellation set. W07 searches by source order and warehouse. Distribution-data loading and vendor-request flags select variants; W08 rechecks lock/version before quantity editing, and W09 checks item exclusions.
3. Operator selects items, adjusts quantities, and supplies a reason. Save builds fulfilment cancellation data and invokes W10 only when changes exist. No selected positive cancellation quantity produces a no-changes message rather than submission.
4. [Save-result handling](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderClient/CancelOrderAdvancedClient/CancelOrderAdvancedManager.js#L1568) distinguishes supported-vendor request submission, unsupported-vendor manual follow-up through CommerceHub/email, and direct pickticket cancellation. A true `AreItemsCancelled` can accompany a pending vendor request; it is not proof of final cancellation. Successful acknowledgement closes the advanced screen. Explicit failure text is shown otherwise.

Web Forms, Telerik, Kendo, and authored JavaScript are evidenced for these paths. A React cancellation implementation was not established; no React behavior is asserted. No general durable duplicate-submission token or exactly-once UI mechanism was established.

## 3. Endpoint And External-Call Inventory

Web actions use POST and the conventional `{controller}/{action}/{id}` route, without a required `/api` prefix. See [WebApiConfig.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/App_Start/WebApiConfig.cs#L29). These are not ASPX postback routes.

| ID | Owner / Category | Operation | Order Or Condition |
| --- | --- | --- | --- |
| W01 | OMS Web / JSON HTTP | `/Order/GetCancelOrderData` | Standard initialization; parallel preparatory checks. |
| W02 | OMS Web / JSON HTTP | `/Order/GetCancelOrderDataOnSearch` | Subsequent standard search. |
| W03 | OMS Web / JSON HTTP | `/Order/GetAutoFillQuantityData` | Quantity/reason editor initialization. |
| W04 | OMS Web / JSON HTTP | `/Order/GetConfirmationGridStructure` | Review grid and hold access. |
| W05 | OMS Web / JSON HTTP | `/Order/DoCancelOrder` | Confirmed direct save or batch submission. |
| W06 | OMS Web / JSON HTTP | `/Order/GetCancelOrderAdvancedData`, `/Order/GetCancelOrderAdvancedDataFromHomePage` | Advanced initialization variants. |
| W07 | OMS Web / JSON HTTP | `/Order/GetCancelOrderAdvancedSearchData` | Advanced search. |
| W08 | OMS Web / JSON HTTP | `/Order/GetLockAndVerifyDataVersion` | Before advanced quantity changes. |
| W09 | OMS Web / JSON HTTP | `/Order/IsExcludedFromCancellation` | Advanced exclusion check. |
| W10 | OMS Web / JSON HTTP | `/Order/SaveCancelOrderAdvancedData` | Advanced save. |
| S01 | SkyNet / ASMX SOAP | `OrderWebService.GetOrdersToCancel` | Standard candidate lookup. |
| S02 | SkyNet / ASMX SOAP | `OrderWebService.CancelOrders` | Standard full-order branch. |
| S03 | SkyNet / ASMX SOAP | `OrderWebService.CancelOrderLineItems` | Standard selected-line branch. |
| S04 | SkyNet / ASMX SOAP | `OrderWebService.CancelOrderLineItemAndFulfillmentRequestItem` | Advanced save. |
| S05 | SkyNet / ASMX SOAP | `GetOrderAndFulfillmentDataForCancel`, `GetOrderAndFulfillmentDataForCancelBySourceOrderNumber` | Advanced read by identity or source order. |
| S06 | SkyNet / ASMX SOAP | `OrderWebService.CreateBatchProcess` | Batch branch, not synchronous line completion. |
| D01 | OMS Orders / SQL | `dbo.Order_CancelOrderSearch_r` | Candidate read by order list, dates, items, warehouse. |
| D02 | OMS Orders / SQL | `OrderSaveAccess` header, line, payment, activity, reason, hold updates | Transactional cancellation persistence. |
| X01 | Order Platform / HTTP POST | Configured `CancelOrderLineAdapterApiEndpoint` | Feature-enabled platform-owned line cancellation. |
| X02 | Order Platform / HTTP POST | Configured `CancelOrderLineItemAndFulfillmentRequestItemAdapterApiEndpoint` | Feature-enabled platform-owned advanced cancellation. |
| Q01 | Fulfilment integration / queued file-drop request | `FulfillmentRequestDropshipUpdate`, member cancellation | Certified-vendor pending request. |
| Q02 | Customer communications / queued email | Cancellation-requested or cancellation email | Conditional policy/type checks. |
| Q03 | Inventory / demand processing | `DemandUpdate` and inventory quantity updates | Applicable cancelled quantities/reason/program. |
| P01 | Payment / financial processing | Shop Card balance checks and adjustment/refund preparation | Tender-, payment-status-, order-age-, and branch-dependent. |

W01-W05 evidence: [OrderController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/OrderController.cs#L2314). W06-W10: [advanced controller region](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/OrderController.cs#L2561) and the advanced client cited above. S01-S05: [OrderWebService.asmx.cs](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs#L844). S06: [OrderClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.OrderManagement.Client/OrderClientObject.cs#L3385). D/Q/P and platform details follow below. Lock, order/fulfilment reads, warehouse/reason/hold/item-exclusion lookups are supporting operations visible in the bootstrap handlers; their complete transport and storage implementation was not expanded.

## 4. End-To-End Call Sequences

### Standard Direct Save And Batch Branch

1. Confirmation fires the client save event -> W05 -> `CancelOrder.DoCancelOrder`. JSON order objects are mapped to typed `OrderData`; headers, applicable lines, activity, and ship-to rows are copied to a working set.
2. With a non-null source-order string containing no comma, the handler repeats lock/version and group exclusion checks, rejects direct Colorado/state delivery-fee cancellation, and clears independently submitted child cancellation quantities when a parent-fee item is selected. Child handling belongs downstream, not to a second independent cancellation.
3. `OrderClientObject.SaveCancelledOrders` selects S02 or S03 using `IsCancelOrderLineItem`. It sends serialized typed data, reads `CancelResponseData`, and merges returned order information. An empty response-row collection is treated as success by this legacy contract; it must not be called a not-found response.
4. S02 -> `OrderService.CancelOrder` -> `OrderAdapter.CancelOrder` -> warehouse-specific `OrderProcessor.CancelOrder`. The service requires exactly one header. The processor requires Active status and rejects active fulfilment headers; it calculates uncancelled/unshipped quantity, cancellation activities/reasons, totals, and status.
5. S03 -> `OrderService.CancelOrderLineItems`. Empty lines and multiple distinct order identities are rejected. Feature-enabled platform orders go to X01; otherwise `OrderAdapter.CancelOrderLineItems` reloads the full order, overlays requested quantities/reasons, applies delivery/state-fee and optical-pair logic, loads fulfilment state, and calls `OrderProcessor.CancelOrderLineItems`.
6. The line processor bounds absolute requested quantity by remaining quantity, skips inactive/zero-quantity lines, and checks active fulfilment obligations. CWT/PCWT/WM active fulfilment or quantities committed to active requests can prevent standard cancellation. Full remaining cancellation without prior shipment can set a line Cancelled; partially shipped/partially cancelled lines require different final-state calculation.
7. Processors verify the UI lock again inside their transaction, update the header, parent/child/grandchild lines, payments, activities, reasons, and holds, and conditionally restore inventory, queue demand/remaining-fulfilment work and email. They complete local transaction scopes; this does not prove atomic completion of remote systems.
8. The adapter returns success/failure plus message and order XML. Conditional financial work follows the successful operation. The web handler displays the application result and unlocks after the direct save call. Unlock is not protected by an encompassing finally in the inspected handler; exceptions can bypass that line.
9. Otherwise W05 selects the batch branch: each selected/positive-quantity non-fee line becomes a `CancelOrderLineItem` work record. Chunks go through S06. The user receives a submission message directing them to Batch Processing Results. Worker execution and final per-line batch results were not verified here.

Evidence: [direct/batch handler](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/CancelOrder.cs#L418), [client save](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.OrderManagement.Client/OrderClientObject.cs#L3418), [service dispatch](../../src/Costco.BusinessServices.OrderManagement/Services/OrderService.cs#L1148), [line adapter](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs#L8294), [line rules](../../src/Costco.BusinessServices.OrderManagement/Order/OrderProcessor.cs#L2301), [transaction](../../src/Costco.BusinessServices.OrderManagement/Order/OrderProcessor.cs#L2791), [full-order rules](../../src/Costco.BusinessServices.OrderManagement/Order/OrderProcessor.cs#L1569).

### Advanced Order And Fulfilment Save

1. W10 -> `CancelOrderAdvanced.SaveCancelOrderAdvancedData` maps the submitted working cancellation object to `FulfillmentRequestCancelData` and calls `FulfillmentRequestCancelClientObject.OMSCancelOrderLineItemAndFulfillmentRequestItem(false)` -> S04.
2. `OrderService.CancelOrderLineItemAndFulfillmentRequestItem` rejects no-data and multi-order requests. It conditionally routes platform-owned requests to X02; otherwise it calls the classic `OrderAdapter.CancelOrderLineItemAndFulfillmentRequestItem`.
3. The classic adapter reloads full order and fulfilment data, requires an active order, groups fulfilment work by control number, and uses per-fulfilment transaction scopes. Certified-vendor lines are handled as pending requests, not immediately added to the quantity to cancel on the order.
4. Certified-vendor path records pending request data, rejects an already-submitted valid request, queues Q01, conditionally queues a cancellation-requested email, and returns `Cancel Requested` with success true. This is acceptance, not fulfilment completion.
5. Other fulfilment paths select a fulfilment-system processor through `ProcessorFactory.CreateFulfillmentRequestProcessor`; warehouse-inventory program changes this selection to WarehousePickup. System-specific physical-stop implementations and all external acknowledgements remain unverified in this bounded trace. The adapter has multiple per-request transactions; do not promise all-or-nothing outcomes across different fulfilment requests or external systems.
6. After a successful/empty primary result, the service looks up additional multibox fulfilment work and conditionally calls `FulfillmentService.CancelMultiBoxPickTickets`. Its result can replace the primary result; the complete multibox outcome is not established by the first response alone.
7. Client merges returned cancellation rows and supplies response text plus `AreItemsCancelled` to the UI. UI messages separately identify vendor submission, unsupported-vendor manual action, and cancelled picktickets.

Evidence: [advanced save](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/CancelOrderAdvanced.cs#L90), [client response mapping](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.OrderManagement.Client/FulfillmentRequestCancelClientObject.cs#L1227), [service branch and multibox follow-up](../../src/Costco.BusinessServices.OrderManagement/Services/OrderService.cs#L1254), [classic advanced adapter and vendor branch](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs#L8715).

## 5. Skynet endpoints

### S01 And S05: Cancellation Candidate And Fulfilment Reads

1. **Overview:** Supply the standard and advanced cancellation working sets, not cancellation side effects.
2. **Entry point:** ASMX `OrderWebService` operations in inventory S01/S05; not REST routes. S01 accepts `string sourceOrderNumberList`, two `DateTime` limits, `string ItemNumbers`, and `short warehouse`. S05 accepts either `long orderHeaderId` or source order plus `int warehouseNumber`, with `bool loadCWTDistributionData` and `bool sendCancelRequestToVendor`. SOAP binding action strings and deployed URLs are not asserted.
3. **Flow:** Standard client -> SOAP S01 -> `OrderService.GetOrdersToCancel` -> order adapter/data access -> D01. Advanced client -> SOAP S05 -> `OrderService.GetOrderAndFulfillmentRequestDataForCancel`; downstream distribution/fulfilment details are conditional and not fully expanded.
4. **Contracts:** Serialized typed order or combined order/fulfilment datasets in `byte[]` responses. Standard search loads eight related tables: header, lines, activity, payment, holds, ship-to, fee links, and line-payment allocation. Web mapping adds selection, display reason, source order, and computed open quantity.
5. **Rules:** S01 supplies the explicit order/date/item/warehouse filters to SQL; no universal cancellation age limit is established. Web warehouse list is restricted by user access. Exact SQL eligibility predicates remain unverified.
6. **Errors:** Read access uses `OpServiceGetOrderAccess`; data-access exceptions are recorded and rethrown. Empty candidate data is not itself proof the order was cancelled or never existed.
7. **Dependencies:** OMS Orders read access, lookup caches, locks, item exclusions; corporate distribution details only when requested. See [SOAP read contracts](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs#L844), [candidate SQL caller](../../src/Costco.DataServices.OrderManagement/OrderGetterAccess.cs#L1894).

### S02 And S03: Standard Cancellation

1. **Overview:** Cancel a whole eligible order or selected remaining quantities.
2. **Entry point:** SOAP `byte[] CancelOrders(byte[] cancelOrderData)` and `byte[] CancelOrderLineItems(byte[] cancelOrderData)`, both guarded by `OpServiceCancelOrderAccess`. Source: [SOAP mutations](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs#L938).
3. **Flow:** Section 4 standard trace, including platform diversion only for S03 in the inspected service branch. Full-order and selected-line calls are not interchangeable.
4. **Contracts:** Request deserializes to `OrderData`; selected lines carry identity, cancellation quantity, reason, and optional reason message with order context. Response serializes `CancelResponseData`, with `IsSuccessful`, `ResponseMessage`, and `ResponseDataSetXml`; client merges the XML into its order set. Legacy empty response collections mean success to this client.
5. **Rules:** Single-order service boundary, active order for full cancellation, open-quantity bounds, lock/version checks, active fulfilment restrictions, related fees/children, and reason recording. Full cancellation and line cancellation have different payment branches.
6. **Errors:** Business failures return response rows; malformed/no-data service requests can throw. The inspected processor can index missing data after defensive checks in other layers, so arbitrary invalid payloads are not guaranteed graceful results. No general transport retry guarantee was found.
7. **Dependencies:** Warehouse processor factory, OMS Orders SQL, inventory/demand, conditional communication and financial services; platform feature only where explicitly dispatched. See Section 6.

### S04: Advanced Cancellation

1. **Overview:** Coordinate cancellation of selected order items with their existing fulfilment work, or submit a vendor request.
2. **Entry point:** SOAP `byte[] CancelOrderLineItemAndFulfillmentRequestItem(byte[] fulfillmentRequestCancelDataArray, bool isFulfillmentRequestDataRequired)`, guarded by `OpServiceCancelOrderAndFulfillmentRequestAccess` in [OrderWebService](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs#L991). Web save passes false.
3. **Flow:** Section 4 advanced trace. Service, adapter, per-fulfilment transaction, vendor queue, factory dispatch, and multibox follow-up are distinct steps.
4. **Contracts:** `FulfillmentRequestCancelData` includes header/item cancellation working rows and reason rows. Item relationships include order/line identity, fulfilment identity/control number/company, quantity, vendor classification, and output message. Response uses the same cancellation response dataset; web returns updated working rows, `ResponseMessage`, and `AreItemsCancelled`.
5. **Rules:** Reject empty/multi-order inputs, require active classic order, check vendor request validity, and aggregate non-certified-vendor cancellation quantities by order line. UI exclusion checking is a separate operation; do not assume every caller performs it.
6. **Errors:** Already-submitted vendor request returns an explicit failure. `Cancel Requested` can return true. Per-request scopes and unverified external stops prevent an end-to-end atomicity claim. An empty primary response can trigger multibox follow-up.
7. **Dependencies:** Classic fulfilment records/processors, vendor messaging, conditional email, platform routing, multibox handling, order locks, and reason data.

### S06: Batch Submission

1. **Overview:** Submit cancellation work for later processing.
2. **Entry point:** SOAP `CreateBatchProcess`, called by `OrderClientObject.CancelOrdersInBatches`; exact server authorization/worker internals were not expanded.
3. **Flow:** W05 -> per-line batch work records -> chunked SOAP submission.
4. **Contracts:** `BatchProcessData` rows with function `CancelOrderLineItem` and serialized single-line order context. No synchronous final per-item result is consumed here.
5. **Rules:** Selected or positive-quantity lines are submitted; configured Colorado/state fee items are skipped; chunks follow `BatchProcessMaxRowCountEnum.BatchProcessDataMaxRowCount`.
6. **Errors:** The inspected web handler does not verify each worker outcome before reporting submission. Partial submission across chunks and worker retries are unconfirmed.
7. **Dependencies:** Batch persistence/worker and Batch Processing Results operational workflow. See [batch handler](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/CancelOrder.cs#L652).

## 6. Other Endpoints And Integrations

### W01-W10: Web Actions And Working Contracts

1. **Overview:** Provide cancellation initialization, editing, validation, review, and save services to the Web Forms client.
2. **Entry point:** POST routes in Section 3. Controller signatures return `HttpResponseMessage`; standard and advanced source regions are linked there.
3. **Flow:** Controller obtains cached login -> business handler -> client/lookup classes -> SOAP where needed. Bootstrap work is parallel. Advanced save returns the client cancellation result without translating its flag into an HTTP failure status.
4. **Contracts:** `CancelOrderInputData` has `OrderHeader OrderHeader`, `long OrderVersion`, `long OrderHeaderId`; `CancelOrderConfirmInputData` has `string sourceOrderNumber`, `OMSOrderData cancelOrderdata`. `CancelOrderAdvancedInput` has `long OrderHeaderId` and flags `IsFromOrderMaster`, `IsCancelCWTDistributionNeeded`, `SendCancelRequestToVendor`. Advanced search has source order, string warehouse, and the two fulfilment flags. Advanced save has order identity, string item, `bool IsAdvCancel`, `int SeQNumber`, and `OMSFulfillmentRequestCancelData`; exclusion checking uses the additional context. These inspected models declare no validation attributes. See [standard input](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CancelOrder/CancelOrderInputData.cs#L10), [confirm input](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CancelOrder/CancelOrderConfirmInputData.cs#L5), [advanced save input](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CancelOrderAdvanced/CancelOrderAdvancedSaveInput.cs#L6).
5. **Rules:** Standard permission, version lock, group exclusions, direct delivery-fee restrictions, active cancellation reasons, and review-stage hold access. Advanced exclusion checking and version lock are separate client actions; not all gates are repeated in the save handler.
6. **Errors:** Inspected actions return HTTP 200 for populated business responses and return null when cached login is missing; explicit 401 behavior is not established by those actions. Registered [ExceptionFilter](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/App_Code/ExceptionHelper/ExceptionFilter.cs#L8) delegates response status/text to `ExceptionManager`; exact status policy was not expanded. Several handlers log and rethrow; AJAX error callbacks may only log.
7. **Dependencies:** Login cache/user context, application settings, grid definitions, warehouse/reason/hold lookup data, locking, and SOAP clients. Relevant standard keys include `DefaultReasonCodeIdForCallCenterCancel` and `Colorado.RetailDeliveryFee.ItemNumber`; no environment values are copied.

### X01-X02: Order Platform Cancellation

1. **Overview:** Route eligible platform-owned cancellation through the newer order integration instead of classic mutation logic.
2. **Entry point:** HTTP POST via `RestClientHelper.PostAll`, with endpoint-setting properties listed in Section 3; actual addresses are deployment-dependent.
3. **Flow:** Service checks `FeatureFlag_OrderCancellation` or `FeatureFlag_CancelOrderAndFulfillment` plus order ownership -> `OrderPlatformAdapter` -> remote response -> local typed cancellation result. Advanced ownership uses a source-order/identity comparison, not the same header ownership test as standard line cancellation.
4. **Contracts:** Adapter removes XML namespaces and Base64-encodes XML into its request object; advanced request includes fulfilment-required and Manhattan-status-update flags. Response envelope contains Base64-encoded cancellation data, decoded to the local dataset.
5. **Rules:** Both feature enablement and order classification are required. No runtime flag state is asserted. The remote service's detailed business logic is beyond this adapter boundary.
6. **Errors:** Empty remote body returns an empty cancellation dataset, which legacy callers may interpret as success. Caught web exceptions create a failure result. An operator-visible success is therefore not a sufficient end-to-end completion guarantee in every branch.
7. **Dependencies:** API configuration, configured endpoint settings, content type/service identifier, and common API timeout. See [line adapter](../../src/Costco.OrderPlatform.Abstractions/OrderPlatformAdapter.cs#L708) and [advanced adapter](../../src/Costco.OrderPlatform.Abstractions/OrderPlatformAdapter.cs#L1244).

### D01-D02: Database And Audit Persistence

1. **Overview:** Load candidates and persist cancellation state, activity, reasons, payments, and holds.
2. **Entry point:** Internal data-access calls, not HTTP routes. D01 invokes `dbo.Order_CancelOrderSearch_r`; D02 uses the `OrderSaveAccess` update methods.
3. **Flow:** `OrderGetterAccess.GetOrdersToCancel` reads OMS Orders; cancellation processors update related tables in local transaction scopes.
4. **Contracts:** Typed DataTables with identity relationships. Reason rows relate order, item, reason, customer message, and cancellation activity; current user supplies creation/modification attribution.
5. **Rules:** Search filters are passed as typed SQL parameters. Detailed stored-procedure predicates and database-side duplicate guarantees were not verified.
6. **Errors:** Data-access exceptions are recorded/rethrown; local rollback does not establish rollback of remote or previously completed fulfilment work.
7. **Dependencies:** OMS Orders read/write connections without exposing connection values. See [read access](../../src/Costco.DataServices.OrderManagement/OrderGetterAccess.cs#L1894), [reason audit persistence](../../src/Costco.DataServices.OrderManagement/OrderSaveAccess.cs#L2878), and processor transactions in Section 4.

### Q01-Q03 And P01: Operational And Financial Side Effects

1. **Overview:** Coordinate vendor requests, customer communication, inventory demand, and conditional financial adjustments.
2. **Entry point:** Internal queue/file-drop, email, inventory, and financial calls; not additional user-facing cancellation REST endpoints.
3. **Flow:** Certified vendor branch inserts pending request -> validates new request -> queues `FulfillmentRequestDropshipUpdate` -> conditionally queues request email. Processor persistence can emit demand updates and conditional cancellation emails. Successful cancellation adapter branches can prepare digital-wallet/Shop Card adjustments.
4. **Contracts:** Pending vendor information includes fulfilment item, order line, quantity, reason, customer message, and request tracking. Financial work uses existing tender/order context; sensitive account values are omitted here.
5. **Rules:** Vendor request is distinct from cancellation completion. Notification is conditional. Inventory replenishment depends on reason, item/program and order type. Digital-wallet cancellation may prepare a financial adjustment; line cancellation contains conditional stored-value refund logic. Full-order ordinary operator cancellation does not uniformly execute the same Shop Card branch as self-service/fraud cancellation. Age threshold is configured, not a fixed number of days asserted by this report.
6. **Errors:** Duplicate vendor submission is explicitly rejected when validity checking reports none valid. Queue acceptance is not proof of email delivery or vendor acceptance. Missing payment-account information, particular account arrangements, or non-positive balance on an older Shop Card can lead to holds instead of an automatic adjustment; exact bank settlement timing remains unknown.
7. **Dependencies:** Vendor fulfilment processing, communications, inventory/demand processing, Shop Card balance and financial adjustment services. Evidence: [vendor branch](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs#L8950), [line financial handling](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs#L8425), [full-order financial branches](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs#L7950), [persistence and messages](../../src/Costco.BusinessServices.OrderManagement/Order/OrderProcessor.cs#L2791).

## 7. Coverage And Open Questions

- Covered source paths: standard selection/reason/review, direct full-order and line mutations, batch submission boundary, advanced order/fulfilment save, certified-vendor pending request, unsupported-vendor UI guidance, platform-routing adapter boundary, processor persistence/audit, and conditional communications/inventory/payment work.
- Source evidence supports current behavior, not an approved business policy or executed acceptance suite. User permissions, feature flags, external acknowledgements, settlement, email delivery, and actual persisted state were not verified.
- The legacy standalone controls coexist with the JSON client controls; their full behavioral equivalence was not established. No React cancellation implementation was established.
- Full lock/lookup service internals, detailed SQL search predicates, batch worker/retry/results processing, distribution/EWM/warehouse-specific physical-stop processors, multibox completion, remote platform business logic, and downstream vendor acknowledgement lifecycle remain unexpanded boundaries. No whole-solution or every-external-call completeness claim is made for those branches.
- Empty response data can be interpreted as success; vendor-request success is pending; batch acknowledgement is submission. These are material limitations for operational confirmation.
- Confirm whether business policy requires additional supervisor approval, customer identity verification, a universal cancellation time window, end-to-end retry protection, and explicit recovery guidance after an uncertain network outcome. Those guarantees were not established in this trace.
