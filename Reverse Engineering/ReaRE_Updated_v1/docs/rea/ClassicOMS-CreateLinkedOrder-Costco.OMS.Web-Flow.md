# Classic OMS Credit and Linked Order Flow

## Scope and Evidence

Source-only technical analysis of the `Costco.OMS.Web` CreateCreditOrder workflow and its downstream SkyNet CreateLinkedOrder operation. No projects were built, no binaries were inspected, and no remote services or databases were contacted. Routes below are application-relative; deployment hostnames and active configuration values are not established by source inspection.

The UI-facing submit operation is `CreateCreditOrderController.CreateManualCreditOrder`, not an HTTP operation named CreateLinkedOrder. SkyNet exposes CreateLinkedOrder as an ASMX SOAP operation. Supporting lookups and validations are conditional and must not be interpreted as a single unconditional HTTP sequence.

## UI REST-style JSON Endpoints

All actions below are explicitly `[HttpPost]`, return `HttpResponseMessage`, obtain cached credentials using `APIAuthHelper.GetLoginCredentialsFromcache`, and return HTTP 200 with their response object when credentials exist. When credentials are absent these methods return null; they do not explicitly construct a 401 response. Framework/filter behavior must not be inferred from that null return alone.

Source: [CreateCreditOrderController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/CreateCreditOrderController.cs). Route registration: [WebApiConfig.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/App_Start/WebApiConfig.cs). The conventional template is `{controller}/{action}/{id}`; there is no required `/api` prefix.

| Relative Route | Request DTO | Purpose / Response |
|---|---|---|
| `/CreateCreditOrder/GetCreditOrderAccessChecks` | `CreateCreditOrderRequestModel` | Convert OrderHeaderId to long; return `CreateCreditOrderAccessModel`. |
| `/CreateCreditOrder/GetCreditOrderAccessChecksForReturnData` | `CreateCreditOrderRequestModel` | Convert OrderHeaderId and ReturnOrderId; return return-aware access checks. |
| `/CreateCreditOrder/GetCreditOrderData` | `CreateCreditOrderRequestModel` | Load `CreateCreditOrderResponseModel`; remove lines matching configured Colorado fee item or `ItemTypeEnum.RetailDeliveryFee`. |
| `/CreateCreditOrder/GetAddItemLoadData` | `AddItemLoadRequestModel` | Return `AddItemLoadResponseModel` for item-entry initialization. |
| `/CreateCreditOrder/GetItemData` | `AddItemLoadRequestModel` | Return `GetItemDataResponseModel` for a selected item. |
| `/CreateCreditOrder/GetBusinessFeatureExclusionData` | `AddExclusionModel` | Use ItemTypeId and parsed SeqNumber; return `BusinessFeatureExclusionResponseModel`. |
| `/CreateCreditOrder/ReviewOrderLoadData` | `ReviewOrderRequestModel` | Return `ReviewOrderResponseModel` for review initialization. |
| `/CreateCreditOrder/UpadateCreditNoteData` | `CreditOrderCreationRequestModel` | Preserve the source spelling; return updated `OMSNoteData`. |
| `/CreateCreditOrder/ValidateDWMemberShipAndOverLimit` | `ValidateDigitalWalletRequestModel` | Return `ValidateDigitalWalletResponseModel`. |
| `/CreateCreditOrder/CreateManualCreditOrder` | `CreditOrderCreationRequestModel` | Submit credit; return `CreditOrderCreationResponseModel`. |

Manager: [CreateCreditOrderManager.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/CreateCreditOrderManager.cs).

## UI Ergonomics and Screen Sequence

### Available UI Implementations

The available credit wizard is ASP.NET Web Forms with Telerik RadWizard, Kendo grids, jQuery, and authored JavaScript. It is not demonstrated to be a React credit wizard. A source search under `src` found no `.jsx`, `.tsx`, or package manifests outside excluded dependency/build folders; a search of OMS UI JavaScript/ASPX/ASCX found no ReactDOM/createElement mounts. The workspace's `ecomm-nc-oms` directory is empty. Therefore React-specific routes, components, state transitions, and service calls cannot be established from the available source. Do not treat the JSON API as proof of a React implementation.

| Sequence | Page / View | Ergonomics and Business Behavior |
|---|---|---|
| 1 | Order Master, customer order history, or Linked Orders view | Operator starts from the original order or a return-related entry. The Order Master launcher calls access checks before opening the wizard; ordinary failures show an error and lock failures show a lock question. |
| 2 | `Forms/OrdersClient/CreateCreditOrder.aspx?Orderid=...&USID=...&origin=...&pid=...` | Opens a separate named browser window, retains originating page identity, and titles the window with the source order number. `returnOrderId` is also used by the linked-order/return entry. Initial Page_PreInit requires numeric Orderid and `OpCreateCreditOrderAccess`; invalid URLs or access failures redirect to UnAuthorized.aspx. |
| 3 | `CreateCreditOrderWizard`, hosted on that same page | Choose original lines or add permitted customer-service items; parent/detail grids retain quantities, references, reason codes, prices, taxes, and original credit/recharge history. Previous is disabled on the first step. Item price overrides and adding items absent from the original order are access-dependent. |
| 4 | `ReviewOrderWizard`, same page | Review/adjust credit totals before tender allocation; JavaScript validates totals before moving forward. Adjustment privileges and original-balance override checks are distinct lookup operations. |
| 5 | `AddPaymentInfoWizard`, same page | The active control is shared `ViewOrAddPaymentInformation.ascx`; the older dedicated credit-payment control is commented out. Operator allocates credit to eligible tenders; coupon notes and digital-wallet checks can run here. |
| 6 | `ReceiptWizard`, same page | Despite the name, this is the pre-submit review, not proof of persistence. Show membership, payment, ship-to/item information and hold choices; Next is disabled, and Create Order is enabled at the final stage. |
| 7 | Creation-result popup, same window | A nonempty SourceOrderNumber displays "New Order #... has been created." A missing number or HTTP failure displays the generic creation error. Acknowledging either popup closes and clears the window's working objects. |
| Cancel | Close confirmation | Warn that the wizard is incomplete; confirmed close sends GET CommonHandler with `method=ManuallyShipConfirmUnLock`, original orderHeaderId and entity=OrderHeader, then closes. The asynchronous unlock is not awaited before window.close. |

Primary sources: [OrdersClient page](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/OrdersClient/CreateCreditOrder.aspx), [page authorization](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/OrdersClient/CreateCreditOrder.aspx.cs), [wizard manager](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderManagementClient/CreateCreditOrder/CreateCreditOrderManager.js), [Order Master launcher](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderClient/OrderMasterManager.js), [Linked Orders launcher](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderClient/OrderMasterViews/LinkedOrders.js).

### Legacy Postback Variant

[Forms/Orders/CreateCreditOrder.aspx.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/Orders/CreateCreditOrder.aspx.cs) inherits CreateCreditOrderBasePage. Page_Load reads `Orderid` and `returnId`, loads the original order, calls `CreditOrderEntryFlow.SetupNewOrder`, retains order/return/note objects in page/session-backed properties, marks the header Inserted/CreditMemo, sets the window title, and loads ucCreditOrder. Return-related initialization rejects cancelled returns. Its return-missing test uses `ReturnHeader == null && ReturnHeader.FirstOrDefault() == null`; that expression is not null-safe. This variant must not be confused with the OrdersClient page's `returnOrderId` parameter or JSON bootstrap.

The separate [Forms/CreditOrder/CreditOrder.aspx](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/CreditOrder/CreditOrder.aspx) contains an empty form, not the implemented wizard.

## Ordered UI-to-Service Flow

### 1. Access, Original Order, and Lock

1. OrderMasterManager posts OrderHeaderId/ReturnOrderId to GetCreditOrderAccessChecks. The return-specific variant also retrieves ReturnHeader.
2. CreateCreditOrderManager.GetCreditOrderAccess delegates to `CreditOrderEntryFlow.GetCreateCreditOrderAccess`.
3. UserAccessWeb.HasAccessToCreateCreditOrder must succeed before the helper loads the original order with `OrderClientObject.LoadOrder(orderId, true, true)`.
4. `OrderClientObject.OMSIsOrderValidToBeCredited` rejects absent original headers, TwoPercentReRing subtype, CreditMemo originals, and cancelled originals. For nonarchived orders it calls LockClientObject.OMSLockAndVerifyDataVersion with entity OrderHeader, ID, and current Version. Lock/version failure returns ErrorMessage and IsLocked=true; archived orders skip the transaction-database lock.
5. Access results are business data, not necessarily non-200 HTTP statuses. The launcher inspects HasAccessToCreateCreditOrder/ErrorMessage/IsLocked.

Sources: [CreditOrderEntryFlow.cs](../../src/Costco.OMS.Web/Costco.OMS.Common/Costco.OMS.Helper/Order/CreditOrderEntryFlow.cs), [OrderClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.OrderManagement.Client/OrderClientObject.cs).

### 2. Bootstrap New Credit Working Data

1. GetCreditOrderData -> manager.GetCreditOrderReponseData -> CreditOrderEntryFlow.SetupCreditOrder.
2. If ReturnOrderId > 0, ReturnClientObject.LoadReturnById loads the return. LoadOrder(orderId, true, true) loads the original and linked-order context; LoadOrderLineStatistics builds credit/recharge/return amounts and computed columns from loaded data.
3. LoadOrderItemWorkingDataForCreateLinkedOrderProcess(CreditMemo[, returnData]) builds a local working table. Return mode excludes cancelled return lines and copies return quantity, price, description, type, merchandise/shipping credit amounts and source-line links.
4. CreditOrderClientObject.CreateNewClientOrder copies original context, with return authorization number when present. CreateCustomerServiceItemWorkingTable and LoadOrderLineCreditAndRechargeTotals prepare credit-specific working totals.
5. GenerateOrderDataObject/GenerateOrderDataObjectOrginal/GenerateReturnData/GenerateNotesData map typed DataTables to JSON-facing OMS object lists. OriginalOrderHeaderId follows the root original when present; ReferenceOrderId identifies the selected order. A new order note is initialized.
6. Manager adds grid definitions, app settings, user access, discount-tender IDs, and domain-qualified username. The controller removes retail delivery fee lines from the original-order line list returned to the browser.
7. The Order Master launcher can store this response under OMSCreateCreditOrderData using a USID. The wizard reads and removes stored bootstrap data when available, otherwise calls GetCreditOrderData. Calls can overlap because the launcher opens the window after issuing the AJAX request, not inside its success callback.

### 3. Add or Inspect Items

GetAddItemLoadData performs four parallel tasks, propagating HttpContext: ItemClientObject.LoadOMSItem; active `UseForCreditMemo` reason codes; warehouse SupportsMultipleTaxComponents; and XML grid definitions. Availability booleans suppress redundant lookups and return empty lists/default structures for already supplied values. Response maps item/warehouse IDs, price, tax code, AS400 department, department/FSACategory IDs, description, and UseThisDepartmentForCreditOrder/UseThisTaxCodeForCreditOrder.

GetItemData obtains reason codes and loops through ItemNumberList with MaxDegreeOfParallelism=1; each item uses LoadItemDataOnly then GenerateItemDataObject. GetBusinessFeatureExclusionData calls ItemClientObject.LoadBusinessFeatureExclusionOnly(ItemTypeId) and echoes parsed sequence/type with isItemLevelDisabled. These lookups support operator edits; they do not create an order.

### 4. Totals, Tender, Notes, and Review

- ReviewOrderLoadData parses MembershipNumber (empty becomes zero), obtains membership without renewal fee, warehouse Manual hold codes, configured hold-code-list entries, and grid definitions. When membership is positive and all three availability flags are false, the four loads run in parallel; otherwise only missing pieces are populated. Manual holds are sorted by code; configured-list holds by LongName.
- Membership load success returns membership data and IsMemberShipExpirationValid; a failed TryLoadMembership with an exception returns Error text. Zero/no-result can return null. Caught exceptions are logged and rethrown.
- UpadateCreditNoteData creates a missing coupon payment note only when a coupon maps to exactly one line payment. Subject combines department/description (apostrophes escaped), links NoteTypesEnum.OrderPayment and payment ID, and supplies active state, priority 5, audit fields and Inserted RowState. It avoids an existing note with the same entity, payment, and subject.
- ValidateDWMemberShipAndOverLimit independently tries positive numeric membership and calls OrderClientObject.IsOverStoredValueLimit for wallet IDs not equal to the empty string. It returns IsMembershipValid and IsDigitalWalletOverLimit; it does not itself persist a credit. A null wallet ID is not excluded by `!= ""`.

### 5. Submit and Map Back to Typed DataSets

1. Wizard finish synchronizes active-step objects, saves manual hold selection, clears expected-ship dates, and changes null ConfiguredItemData/ConfiguredItemType/ImageURL to empty strings. It posts the four root objects in CreditOrderCreationRequestModel.
2. CreateCreditOrderManager.CreateManualCreditOrder calls UpdateNotes, retaining only Inserted/Modified/Deleted notes and passing each through Note.GenerateOmsNotesRows.
3. CreditOrderEntryFlow.Finish wraps the request objects in OrderClientObject, CreditOrderClientObject, ReturnClientObject and NoteClientObject. If return data exists, it follows line/reference cross-references and adds return activities for the credited lines (CreatedCredit status).
4. Nonarchive: CreditOrderClientObject.CreateManualOrder -> CreateNewManualOrderData. SetRowStateForReturnData adjusts related return rows to Inserted for newly inserted activities; mapping methods reconstruct OrderData/NoteData/ReturnData, and ReturnData.GetChanges selects changes.
5. SerializeDatasetToArray produces the SOAP byte-array parameters; CreateLinkedOrder returns serialized OrderData. The client extracts OrderHeader[0].SourceOrderNumber or returns an empty string if the returned header is missing.
6. Archive: CreateManualOrderFromArchivedOrder uses the four-argument CreateNewManualOrderData overload and sends the original OrderData as well, invoking CreateLinkedOrderFromArchivedOrder instead. This overload maps return/note data directly, unlike the nonarchive overload's null checks and return GetChanges path.
7. Finish logs/rethrows errors and always attempts LockClientObject.UnLock in finally. An unlock exception can replace a preceding create exception or turn a successful create into an error observed by the caller.
8. The controller returns `{ "SourceOrderNumber": "<generated value>" }` on ordinary success. The browser treats an empty SourceOrderNumber as failure even if HTTP status is 200.

Sources: [CreditOrderClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.OrderManagement.Client/CreditOrderClientObject.cs), [request DTO](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CreateCreditOrder/CreditOrderCreationRequestModel.cs), [shared payment JavaScript](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/Common/AddPayments.js).

## Section Skynet Endpoints

### Transport and Ownership

SkyNet operations below use ASMX SOAP over HTTP POST, not REST resource routes. The endpoint address is the ASMX resource; the operation is selected by SOAP action/body, not by assuming an MVC `/service/method` URL. Source-defined hosts are [OrderWebService.asmx](../../src/Costco.Services.OrderManagement/OrderWebService.asmx), [ItemWebService.asmx](../../src/Costco.Services.ItemManagement/ItemWebService.asmx), [ApplicationWebservice.asmx](../../src/Costco.Services.Application/ApplicationWebservice.asmx), and [ReturnWebService.asmx](../../src/Costco.Services.ReturnManagement/ReturnWebService.asmx).

| Group | Host and Namespace | Operations / Timing |
|---|---|---|
| Original order and consistency | `Costco.Services.OrderManagement/OrderWebService.asmx`; `http://costco.services.com/OrderManagement/OrderWebService/` | GetOrderWithLinkedOrders for shared setup/access; GetOrder/GetCompleteOrder in adjacent legacy loads; IsVersionCurrent before locking. |
| Item and reason selection | `Costco.Services.ItemManagement/ItemWebService.asmx`; `http://costco.services.com/ItemManagement/ItemWebService/` | GetItemDataFromItemNumber, BusinessFeatureExclusion; optional item-entry calls. |
| Domain/reason lookup | OrderWebService | GetCodesForDynamicData and GetCodesForAllDomainData; dynamic versus cache-backed lookup paths. |
| Notes and locks | `Costco.Services.Application/ApplicationWebservice.asmx`; `http://costco.services.com/Application/ApplicationWebservice/` | GetNotes and note-specific reads for existing-note controls; Lock/Unlock for consistency and cleanup. New-note initialization alone does not imply GetNotes. |
| Returns | `Costco.Services.ReturnManagement/ReturnWebService.asmx` | GetReturnById only when based on a return. |
| Membership and wallet | OrderWebService | GetMembershipData and IsOverStoredValueLimit during review/payment validation. |
| Tokenization | OrderWebService | ETSCreate, ETSCreateToken, ETSUpdateToken, ETSRetrievePayments, ETSGetBalance when entering/editing tokenized payment details. |
| Persistence | OrderWebService | CreateLinkedOrder, or CreateLinkedOrderFromArchivedOrder for archived originals. |

### S1. Original Order Retrieval and Version Check

**Entry contracts:** `byte[] GetOrderWithLinkedOrders(long orderId, bool getFromArchiveIfNotFound)`, `byte[] GetOrder(long orderId, bool getFromArchiveIfNotFound)`, `byte[] GetCompleteOrder(long orderId)`, and `bool IsVersionCurrent(int entityId, long identityId, long version)`. Read operations carry OpServiceGetOrderAccess where declared. [OrderWebService.asmx.cs](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs).

**Purpose:** obtain the original/linked order hierarchy, historic credited/recharged amounts, addresses, tenders, shipment activities and identifiers used to cap another credit. Archive fallback is requested by the shared setup's three-argument LoadOrder overload.

**Flow:** OrderClientObject.LoadOrder -> LoadOrderDataWithLinkedOrders -> SOAP GetOrderWithLinkedOrders -> OrderService.GetOrderWithLinkedOrders -> OrderAdapter.GetOrderWithLinkedOrders -> OrderGetterAccess reads. When general Order Platform integration is enabled, OrderService.GetOrderWithLinkedOrdersFromClassicOrOrderPlatform runs Classic and OrderPlatformAdapter.GetOrderWithLinkedOrdersAdapter in parallel. The platform client posts `{OrderId, GetFromArchiveIfNotFound=false}` to OrderWithLinkedOrdersAdapterApiEndpoint, parses XML, base64-decodes its result and reads OrderData XML. Nonempty platform headers take precedence; Classic results are fallback; absent successful data yields empty OrderData. Platform results get locale `en-TT` to match DataSet relationships. Classic archive behavior is distinct from the platform request's explicit false flag.

**Response/error:** serialized OrderData; missing original headers become a business eligibility failure in the UI helper. Platform HTTP/deserialization errors are logged and converted to empty results. The service's parallel helper catches wait failures and chooses completed results. Version mismatch prevents acquiring the UI lock and produces the stale-data message.

Sources: [OrderService.cs](../../src/Costco.BusinessServices.OrderManagement/Services/OrderService.cs), [OrderAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs), [OrderGetterAccess.cs](../../src/Costco.DataServices.OrderManagement/OrderGetterAccess.cs), [OrderDetailsAdapterClient.cs](../../src/Costco.OrderPlatform.Abstractions/Integrations/OrderDetailsAdapterClient.cs).

### S2. ItemWebService.GetItemDataFromItemNumber

**Entry:** `byte[] GetItemDataFromItemNumber(int warehouseNumber, string itemNumber)`; OpServiceGetItemAccess. Purpose: load authoritative item, warehouse, price, fulfillment, restriction, tax, department and related context for a credit/service-item line.

**Flow:** UI GetAddItemLoadData/GetItemData -> ItemClientObject.LoadOMSItem/LoadItemDataOnly -> ItemWebService.GetItemDataFromItemNumber -> ItemService.GetItemData -> ItemProcessor.GetItemData -> ItemAccess.GetItemData. DataServices uses OMSItems and `[Item_ItemData_ByItemNumber_r]`, with warehouse/item parameters, to populate typed ItemData. ItemService then invokes InventoryProcessor.GetWebSphereInventory. That method initializes SiteQuantity from SQL Quantity; with RealtimeInventory.Select.Enabled it calls XCatalogServices.GetWebItemInventoryData with warehouse/item. A response Code=0 replaces SiteQuantity; empty/error responses retain SQL quantity.

**Contracts/mapping:** serialized ItemData in SOAP; ItemClientObject adds client columns and manager maps into OMSItemDataObject and primary item metadata for JSON. The schema is [ItemData.xsd](../../src/Costco.DataObjects.ItemManagement/BusinessData/ItemData.xsd). This lookup does not reserve inventory or create an order.

**Rules/errors:** web method has no explicit format/required-field validation. Data-access exceptions are logged/rethrown. Live inventory failures are swallowed and do not normally fail the item read, but initial indexing of ItemWarehouse[0] is outside the inventory helper's try block. Manager methods also dereference primary rows, so an empty item response is not uniformly converted to a friendly not-found result.

Sources: [ItemWebService.asmx.cs](../../src/Costco.Services.ItemManagement/ItemWebService.asmx.cs), [ItemService.cs](../../src/Costco.BusinessServices.ItemManagement/Services/ItemService.cs), [ItemProcessor.cs](../../src/Costco.BusinessServices.ItemManagement/Item/ItemProcessor.cs), [ItemAccess.cs](../../src/Costco.DataServices.ItemManagement/ItemAccess.cs), [InventoryProcessor.cs](../../src/Costco.BusinessServices.ItemManagement/Item/InventoryProcessor.cs).

**Related exclusion operation:** `byte[] BusinessFeatureExclusion(int warehouseNumber, string itemNumber)`. ItemClientObject.LoadBusinessFeatureExclusionData actually passes hard-coded warehouse 1 and the item-type ID converted to string, despite the service parameter name itemNumber. It filters ItemTypeBusinessFeatureExclusionXref for ItemTypeId and IsItemLevelCancelDisabled=1; null transfer data returns false, and caught lookup errors are logged. This is a type-level cancellation-exclusion lookup, not another item-number master lookup. [ItemClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.ItemManagement.Client/ItemClientObject.cs).

### S3. OrderWebService.GetCodesForDynamicData

**Entry:** `byte[] GetCodesForDynamicData(int dynamicCodeEnum)`; OpServiceGetOrderAccess. Purpose: obtain changeable credit reason codes.

**Flow:** ReasonCodeLookupClientObject.OMSCreateReasonCodeLookup -> OrderManagementCodeLookupLoader.LoadLookupDynamicCodes(ReasonCode) -> SOAP -> MasterLookupService.GetDynamicData -> MasterLookupAccess.GetDynamicCodeTable -> read-only OMSOrders -> `dbo.ReasonCode_CodeLookupDataForReasonCode_r` -> ReasonCodeLookupData -> serialized byte[]. UI maps rows and keeps only IsActive && UseForCreditMemo.

**Rules/errors:** this dynamic operation is not cached at the service. Only ReasonCode is implemented by the switch, even though the enum also declares NoteTemplates and UserProfileNames. Unsupported values throw `Dynamic Query Value not Defined: ...`; database errors are logged/rethrown and can become SOAP faults. Availability flags can suppress the UI call if the browser already has reason codes.

**Related cache operation:** `byte[] GetCodesForAllDomainData()` -> MasterLookupService.GetDomainData(AllDomains); supplies warehouse/tender/hold/domain configuration used by client lookup caches, rather than implying one SOAP call per displayed dropdown.

Sources: [OrderWebService.Application.cs](../../src/Costco.Services.OrderManagement/OrderWebService.Application.cs), [MasterLookupService.cs](../../src/Costco.BusinessServices.OrderManagement/Services/MasterLookupService.cs), [MasterLookupAccess.cs](../../src/Costco.DataServices.OrderManagement/MasterLookupAccess.cs), [ReasonCodeLookupClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.Application.Client/OrderManagement/LookupObjects/ReasonCodeLookupClientObject.cs).

### S4. ApplicationWebService.GetNotes

**Entry:** `byte[] GetNotes(short TypeId, long TypeValueId)`; OpServiceApplicationAccess. Purpose: read existing entity notes when the surrounding notes UI requests them. This is not the same action as initializing the unsaved new credit note or persisting notes inside CreateLinkedOrder.

**Flow:** NoteClientObject entity loader -> SOAP GetNotes -> NoteAdapter.GetNotes -> NoteAccess.GetNotes -> Application database and note-type-selected stored procedure -> typed NoteData -> serialized byte[]. The generic SQL path uses `dbo.Notes_NoteData_r` with EntityId, EntityIdentityId and ActiveOnly=false. Order-specific client reads can instead use GetNotesDataOrder(OrderHeaderId, loadFromArchiveDatabase), and item reads GetNotesDataOrderItem.

**Platform branch:** general Order Platform integration enables parallel Classic and adapter reads. Adapter request is GetNotesDataOrder with NoteTypeId, loadFromArchive and entity ID stored as OrderHeaderId; POST to NotesAdapterGetNotesAPIEndpoint -> XML response -> base64 NoteData XML. Nonempty platform notes win, details newlines are normalized, otherwise Classic results are used. CustomerNotes feature additionally resolves shopper IDs and merges successful customer-note sources, with fallback to normal retrieval.

**Errors/contracts:** [NoteData.xsd](../../src/Costco.DataObjects.Application/BusinessData/NoteData.xsd) contains notes, entity associations and audit data. Classic data-access failures propagate. Platform adapter failures return empty NoteData; 404 is intentionally not logged as an error in its WebException branch. The standard parallel method uses unguarded Task.WaitAll, so a Classic task fault can escape before result fallback. Customer-note handling has its own caught parallel-failure path. No enum-range validation is applied at the SOAP entry.

Sources: [ApplicationWebservice.asmx.cs](../../src/Costco.Services.Application/ApplicationWebservice.asmx.cs), [NoteAdapter.cs](../../src/Costco.BusinessServices.Application/NoteAdapter.cs), [NoteAccess.cs](../../src/Costco.DataServices.Application/NoteAccess.cs), [OrderPlatformAdapter.cs](../../src/Costco.OrderPlatform.Abstractions/OrderPlatformAdapter.cs), [NoteClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.Application.Client/NoteClientObject.cs).

### S5. Consistency and Return Operations

| Action Signature | Business Flow and Contract |
|---|---|
| `byte[] ApplicationWebService.Lock(int entityId, long entityIdentityId)` | LockClientObject checks order version through OrderWebService before this call; Application LockService acquires/returns LockData. IsSuccess=false is returned as lock data, not necessarily a fault. Client determines whether operator has unlock privilege and builds the appropriate message. |
| `void ApplicationWebService.Unlock(int entityId, long entityIdentityId)` | LockClientObject.UnLock -> LockService.Unlock. Called by Finish finally and confirmed cancellation. The SOAP description limits release to a lock owned by the current user. |
| `byte[] ReturnWebService.GetReturnById(long returnHeaderId)` | ReturnClientObject.LoadReturnById -> ReturnService.GetReturnById -> return business/data services. The SOAP bytes contain ReturnWebServiceSendReceiveObject, whose ReturnData member carries the typed return, not a bare JSON return header. Required only for a return-based credit. |

Sources: [ApplicationWebService.Lock.cs](../../src/Costco.Services.Application/ApplicationWebService.Lock.cs), [LockClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.Application.Client/LockClientObject.cs), [ReturnWebService.asmx.cs](../../src/Costco.Services.ReturnManagement/ReturnWebService.asmx.cs), [ReturnClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.ReturnManagement.Client/ReturnClientObject.cs), [ReturnData.xsd](../../src/Costco.DataObjects.ReturnManagement/BusinessData/ReturnData.xsd).

### S6. Membership and Digital Wallet Validation

**Membership entry:** `byte[] GetMembershipData(long membershipNo, bool includeRenewalFee)` on OrderWebService. MembershipClientObject.TryLoadMembership uses includeRenewalFee=false for credit review -> OrderService.GetMemberData. MembershipService.UseEComWebAPI selects WebAPIMembershipAdapter.GetMemberInfo (eCOM/GMP integration) or CorporateSystemAdapter.GetMemberInfo (legacy corporate/iSeries integration). Result is serialized MembershipData, mapped into OmsMembershipData; the client evaluates membership expiration. TryLoadMembership catches exceptions into its out error, enabling the manager to return review Error text rather than always raising HTTP errors.

**Wallet entry:** `bool IsOverStoredValueLimit(string walletId, long orderHeaderId, decimal amountCharge)`; OpServiceGeneralAccess. OrderService -> OrderAdapter.IsOverStoredValueLimit -> GetWalletStoredValueShopCardBalance -> PaymentHub.WalletsAdapter.GetWalletBalances with PaymentsHubConfiguration.GetConfiguration_V4. Select ShopCard bucket CurrentBalance.Amount; compare balance + amountCharge to WalletStoredValueShopCard.limit (fallback 10000). Outer exceptions return true. However the balance helper catches failures and returns -1; missing bucket/amount also leaves -1. That sentinel can produce false (under limit), so failure semantics are inconsistent, not uniformly fail-closed. UI validation returns booleans independently from membership and shows combined or individual warnings.

Sources: [MembershipClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.CorporateSystems.Client/MembershipClientObject.cs), [OrderService.cs](../../src/Costco.BusinessServices.OrderManagement/Services/OrderService.cs), [OrderAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs), [WebAPIMembershipAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Membership/WebAPIMembershipAdapter.cs).

### S7. OrderWebService.ETSCreate and Optional Payment Operations

**Entry:** `CreateSessionResponseType ETSCreate(string merchantID)`; OpServiceGeneralAccess. Purpose: create an Enterprise Token Service session for payment entry, not create or save an OMS order.

**Flow:** browser TokenizationSession/CreateSession -> WebAPI business TokenizationSession.CreateSession -> OrderClientObject.ETSCreate -> SkyNet ETSCreate -> OrderService.ETSCreate -> OrderAdapter.ETSCreate -> EnterprisePaymentSessionServiceAdapter.ETSCreate -> WCF PaymentSessionServiceClient.create via ObscLogUtility.WcfClientCall.

**Mapping:** request CreateRequestType has MerchantId, AccertifyVersion from configuration, ApplicationName=OMS.Net, MessageName=Create, SendingApplication=OMS Client and LocaleCode=US-en. WCF CreateSessionResponseType returns through SOAP; the UI business layer maps session status, merchant/session data into its tokenization result. Missing/invalid AccertifyVersion can fail conversion. EnterprisePayment credentials/endpoint selection are loaded through EnterpriseTokenServiceContext; values are intentionally not reproduced. WCF errors are recorded by EnterpriseTokenServiceExceptionProcessor/OmsLogger and rethrown.

**Other optional SOAP calls:** ETSCreateToken creates payment identifiers from the tokenization session/card metadata, ETSUpdateToken updates token metadata, ETSRetrievePayments retrieves payment/card classification including FSA, and ETSGetBalance queries stored value. The browser invokes them through the corresponding TokenizationSession Web API actions below; these are not unconditional prerequisites when selecting an existing original tender. CyberSource capture-context/authorization is an alternative configured path, not evidence that ETSCreate always executes.

Sources: [TokenizationSessionController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/TokenizationSessionController.cs), [UI tokenization business](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/TokenizationSession.cs), [OrderAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs), [EnterprisePaymentSessionServiceAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Common/EnterprisePaymentSessionServiceAdapter.cs), [EnterpriseTokenServiceContext.cs](../../src/Costco.BusinessServices.OrderManagement/Common/EnterpriseTokenServiceContext.cs).

### S8. OrderWebService.CreateLinkedOrder

**Entry:** `byte[] CreateLinkedOrder(byte[] orderDataSetArray, byte[] noteDataSetArray, byte[] returnDataSetArray)`; OpServiceCreateOrderAccess. Purpose: persist a linked credit/exchange/recharge based on the supplied typed DataSets. In this UI the requested order is CreditMemo.

**Contracts:** required OrderData bytes, optional NoteData and ReturnData bytes. These are application-serialized DataSets transported as SOAP byte arrays, not a JSON order DTO or reconstructed C# source. Success returns the updated serialized OrderData, including generated IDs, source order number, shipment number and recalculated values. The web method ignores the business adapter's returned string and serializes the mutated DataSet. [OrderData.xsd](../../src/Costco.DataObjects.OrderManagement/BusinessData/OrderData.xsd).

**Ordered implementation:**

1. SOAP method deserializes the inputs before its try block. Malformed serialized input does not activate the fallback catch.
2. OrderService.CreateManualOrder(OrderData, NoteData, ReturnData) routes ordinary Order to CreateManualOrderAndReserveInventory; all other types to OrderAdapter.CreateManualOrder, which delegates to the four-argument overload with null archived data. The feature-flagged two-argument manual-order service overload is not the overload used here.
3. Adapter requires exactly one header. It clears PartnerOrderReference/SalesChannelId, preserves SourceOrderedDate and converts OrderedDate to local time. Non-MSC orders receive a new source order number; normal linked credits get SourceOrderSystem=Manual. BusinessReconcile is derived from the original source system. NarvarImageUrl database lookup supplies each item's image when found.
4. Hold rows determine isOrderOnHold. ValidateDataForSpecialOrderTypes allocates a shipment number, forces a modified new header to Added, finds the original dataset (archive payload if supplied), and rejects missing original header/lines with the exact message `Orginal OrderHeaderId not found on Credit/Recharge order`.
5. Every non-MSC credit line needs an OrderLineItemReferenceXref and a New activity. The original referenced line must have a Shipped activity; migration-tagged originals have special item-number/other-shipped-line fallbacks. Unshipped originals otherwise throw. When not held, CreateShippedActivity creates the financial activity for the new linked credit. Numeric non-fee credit lines can generate CWT/tire-related processing from fulfillment validation data; this is not a browser call.
6. CalculateTotalAmount recomputes line/activity totals. The adapter loads reference original/return data for system-note stamping, checks fulfillment context, removes duplicate ship address/ship-to rows, adds OrderFraudCheck, and adds CashCardQueue rows for StoredValueCard/DigitalWalletSC tenders. A fraud-check row here does not itself prove a synchronous external fraud request.
7. IsCybersourceEnabled selects the shop-card-pay helper before the transaction, or the legacy cash-card-pay helper within it. Both helpers explicitly accept only Order/Recharge and therefore do not execute pay for this CreditMemo branch.
8. Within TransactionScope(Required, ReadUncommitted), UpdateOrder(ds,true) saves the order, bypassing its internal lock requirement for creation. It sets up DataSet relationships, performs pre-save normalization, records pending IDs, recalculates totals and propagates generated keys after each dependent write. Database save details appear below.
9. On a generated ID other than -1, remap return activity identity values and call ReturnAdapter.UpdateReturnLineItemActivity. Remap note entity IDs and call NoteAccess.UpdateNotes, then AddSystemNotes for credit/exchange relationships.
10. CreditMemo without a hold queues Fulfilled for subsequent tax/sales/settlement processing. Although CreateRealTimeRefund code exists, IsPOSRealTimeRefundEnable and IsNonPOSRealTimeRefundEnable currently return false, so this path does not invoke that immediate refund branch. A successful create response is not evidence of completed settlement.
11. EmailService queueing depends on recipient, configured email policy, source/type/subtype, and tender/reason/item rules. CreditEmail is suppressed for AR-only payment, INVALIDITEM, SLR reason, and stored-value-card-only credit. MSC confirmation also excludes stored-value-only credit. AppleCare feature + AppleCare line + no CPC reason queues CancelAppleCareOrder; this cancellation branch exists for both held and non-held credits.
12. scope.Complete commits the successful transactional work. Source number is returned to the SOAP layer through the mutated DataSet, then extracted by CreditOrderClientObject and wrapped as the JSON creation response.

**Failure/fallback:** the SOAP catch checks exception text, not a typed error code. Only the missing-original message attempts OrderService.CreateOrderPlatformManualOrder, and only when general Order Platform integration is enabled. That adapter re-deserializes the original input arrays (not the partly mutated Classic objects), converts each DataSet's XML to base64, POSTs CreateLinkedOrder to ReturnModAdapterApiEndpoint, parses XML CreateLinkedOrderResponse.CreateLinkedOrderResult, decodes it and reads OrderData XML. Empty/failed HTTP calls are logged and return byte[0]; the service's XML read can then fail. Other Classic exceptions become `new Exception(ex.Message)`, losing the original exception type/stack.

Sources: [OrderWebService.asmx.cs](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs), [OrderService.cs](../../src/Costco.BusinessServices.OrderManagement/Services/OrderService.cs), [OrderAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs), [OrderAdapterV4.cs](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapterV4.cs), [OrderPlatformAdapter.cs](../../src/Costco.OrderPlatform.Abstractions/OrderPlatformAdapter.cs), [RestClientHelper.cs](../../src/Costco.OrderPlatform.Abstractions/Common/RestClientHelper.cs).

### S9. OrderWebService.CreateLinkedOrderFromArchivedOrder

**Entry:** `byte[] CreateLinkedOrderFromArchivedOrder(byte[] orderDataSetArray, byte[] noteDataSetArray, byte[] returnDataSetArray, byte[] originalOrderDataSetArray)`; OpServiceCreateOrderAccess.

**Flow:** deserialize all supplied DataSets -> OrderService.CreateLinkedOrderFromArchivedOrder -> OrderAdapter.CreateManualOrder(newOrder, notes, returns, referencedArchiveOrderData) -> same validation/save pipeline, using the supplied original data in place of transaction-database original reads where implemented -> serialize changed new OrderData. Archive fulfillment validation selects its archive mode. This method has no message-based Order Platform retry catch comparable to CreateLinkedOrder. Archive UI setup skips the original-order transaction lock, but Finish still attempts cleanup unlock.

**Contract risk:** the client archive object overload maps note/return objects directly, while the nonarchive overload null-checks those objects and filters return changes. Null/mapping failures may therefore differ between the two flows.

## Supporting Browser Endpoints

These are conditional calls from controls used by the credit wizard, not a claim that every operator executes every action. API action routes follow the same conventional route configuration as the primary controller.

### Payment Session and Card Entry

All seven routes use POST. Source: [TokenizationSessionController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/TokenizationSessionController.cs), [TokenizationSession.js](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/Common/TokenizationSession.js), [business TokenizationSession.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Business/TokenizationSession.cs).

| Route / Action | Input Contract | Processing / Desired Output |
|---|---|---|
| `/TokenizationSession/CreateSession` | TokenizationSessionInput: WarehouseNumber:int, IsTokenizablePayment:bool | Resolve warehouse merchant -> ETSCreate -> TokenizationSessionResult: SessionId, MerchantId, StatusCode, CreateSessionSuccess, TokenizerUrl, WarehouseNumber. Voice-tokenizer selection additionally requires enablement, operator access and tokenizable payment. |
| `/TokenizationSession/CreateToken` | CreateTokenInput: WarehouseNumber, orderPayment, StatusCode, CustomerId, orderPayments, OrderBillAddress, MerchantId, SessionId, SourceIdentifier, OrderTotal, ExpiryMonth, NameOnCard, ExpiryYear | Business CreateToken maps payment/account classification and billing data -> ETSCreateToken; return TokenResponse with tokenized payment information. |
| `/TokenizationSession/UpdateToken` | UpdateTokenInput: WarehouseNumber, AccountClassification, CustomerId, OrderPaymentRow | ETSUpdateToken updates cardholder/display/expiry metadata; returns UpdateTokenResponse. |
| `/TokenizationSession/RetrievePayments` | RetrievePaymentsInput: SessionId, OrderTotal:string, WarehouseNumber:int | ETSRetrievePayments -> RetrievePaymentsResponse, for FSA/co-branded classification. |
| `/TokenizationSession/GetBalance` | GetBalanceInput: CountryCode, IsEPRIdrequired, OrderPaymentRow, IsSessionIdrequired, WarehouseNumber, SessionId, OrderTotal | Choose session and/or EPR identifiers -> ETSGetBalance -> CheckBalanceResponse. |
| `/TokenizationSession/GetCaptureContextForCC` | `[FromBody] string warehouseNumber` | Business -> OrderClientObject.GetCaptureContextForCC -> SkyNet GetCaptureContextForCC(BaseUrl, warehouseNumber) -> OrderService -> OrderAdapterV4 -> PaymentsHub integration. Return capture-context string; caught errors explicitly return 500 Request Failed. |
| `/TokenizationSession/GetCCAuthorization` | CreditCardAuthorizeRequest | Business -> OrderClientObject.CreditCardAuthorizePayment -> SkyNet CreditCardAuthorizePayment -> OrderService -> OrderAdapterV4/payment integration. Return authorization responses only on first result code SUCCESS; empty/non-success/exception returns 500, with non-success detail serialized in the error. |

The first five controller actions require cached login plus WarehouseNumber != 0; otherwise return null. The last two methods do not perform that same cached-login check in their bodies; upstream authentication behavior is not established by these bodies alone. Capturing/tokenizing card information is separate from settlement of the credit.

Exact additional SkyNet SOAP signatures in [OrderWebService.asmx.cs](../../src/Costco.Services.OrderManagement/OrderWebService.asmx.cs):

```csharp
CreateTokenResponseType ETSCreateToken(string merchantID, string sessionID,
	string sourceIdentifier, string accountClassification, string cardName,
	string[] billingAddress, int expiryMonth, int expiryYear, string OrderTotal);
ServiceResultType ETSUpdateToken(string merchantID, string paymentID,
	string cardholderID, string displayNumber, string expiryMonth,
	string expiryYear, string sourceIdentifier, string accountClassification,
	string cardName, string OrderTotal);
RetrieveResponseType ETSRetrievePayments(string merchantID, string sessionID,
	string OrderTotal);
CheckBalanceResponseType ETSGetBalance(string merchantId, string sessionId,
	string paymentID, string cardholderID, string countryCode, string OrderTotal);
string GetCaptureContextForCC(string targetOrigin, string warehouseNumber);
List<CreditCardAuthorizeResponse> CreditCardAuthorizePayment(
	CreditCardAuthorizeRequest request);
```

These token operations flow through OrderService and OrderAdapter's ETS methods into Enterprise payment session/token/payment adapters; capture-context/card authorization uses OrderAdapterV4. WCF addresses, payment hub routes and configured merchant identities are deployment/integration settings, not browser API routes.

### Lookup, Override, Notes, and Cleanup

| Transport / Relative Endpoint | Selector or Action / Input | Purpose and Ownership |
|---|---|---|
| GET `/AsyncHandlers/LookUpManagementHandler.ashx` | tabName=GetAccessForCreateAndUpdateCreditOrderTotals | UserAccessWeb.HasAccessToCreateCreditOrderAndChangeOrderTotals; returns access and domain metadata used by totals editing. |
| Same GET handler | tabName=GetAccessToCreateCreditOrderWithTotalMoreThanOriginalOrderBalance | Separate UserAccessWeb override privilege, not implied by general credit-create access. |
| Same GET handler | tabName=LoadWarehouseLookupData | Warehouse/domain configuration for totals/tax behavior. |
| Same GET handler | tabName=OrderReceiptTenderObject, wareHouseNumber | Receipt tender lookup used to describe allocated payments. |
| GET `/AsyncHandlers/CommonHandler.ashx` | method=AuthorizeManagerLogin; encrypted operator credential fields, domain, operationId | Manager override control -> authorization response. Credential values are deliberately not recorded here and were not read from configuration. |
| Same GET handler | method=ManuallyShipConfirmUnLock; orderHeaderId, entity=OrderHeader | Cancellation unlock and surrounding lock-management UI. |
| POST `/Order/UpdateLookupDataOnWarehouseChange` | Shared AddPayments control's warehouse-change payload | Refresh shared payment lookup context when that control's warehouse-change branch runs; not an unconditional credit bootstrap call. |
| POST `/Notes/GetDataForNoteContextMenuCommon` | long[] entityId | Note.GetNoteTemplateRows(entityId[0], createdBy, HttpContext), returns TemplateNoteData. Requires cached login. |
| POST `/Notes/SaveNotesData` | IList<NotesData> | Existing shared-note save: new note GenerateOmsNotesData -> NoteClientObject.OMSSaveBulkNoteData; edit maps DTO to typed NoteData, sets Modified, applies content/audit fields, saves and maps rows back. This is distinct from staging unsaved credit notes until creation. |

Sources: [LookUpManagementHandler.ashx.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/AsyncHandlers/LookUpManagementHandler.ashx.cs), [CommonHandler.ashx.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/AsyncHandlers/CommonHandler.ashx.cs), [ManagerLogin.js](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderManagementClient/ManagerLogin.js), [NotesController.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Controller/NotesController.cs), [NotesCommon.js](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/NoteClient/NotesCommon.js).

## External and Integration Call Catalog

| Category | Boundary / Method / Wire Contract | Trigger / Business Meaning / Failure |
|---|---|---|
| HTTP GET, order identity | OrderAdapter.GetNextIdValueOrderNumber -> GetNextIdValueCommon -> GetNextIdValueFromRestService. URL = RestOrdersUrl + RestOrdersUrl.Method.OrderNumberGenerator + `?channelIdentifier=COSTCOOMSB2C`; JSON OrderNumberResponse.OrderNumber. | Non-MSC linked order creation. RetryCount/TimedOut come from the corresponding OrderNumberGenerator settings (defaults 1/1000). Empty URL, unsuccessful request, invalid/empty JSON number or caught exception falls back to SQL CounterEnum.OrderHeaderSourceOrderNumberForManualOrders. The public method's CounterTable/UON parameters are not forwarded to the common helper in this implementation. |
| HTTP POST/XML, Order Platform reads | OrderDetailsAdapterClient -> OrderWithLinkedOrdersAdapterApiEndpoint; GetOrderWithLinkedOrders request -> XML response containing base64 DataSet XML. | General platform integration, during original/linked load; nonempty platform order wins over Classic. HTTP/read errors become empty adapter results. |
| HTTP POST/XML, Return Mod write | OrderPlatformAdapter.CreateOrderPlatformManualOrder -> ReturnModAdapterApiEndpoint; CreateLinkedOrder request with base64 OrderDataSetArray/NoteDataSetArray/ReturnDataSetArray -> CreateLinkedOrderResult. | Only special missing-original exception plus enabled platform. Adapter catches/logs and returns empty byte[]; XML read in service can still throw. Not a general retry for any Classic failure. |
| HTTP POST/XML, notes | OrderPlatformAdapter.GetNotesFromAdapter -> NotesAdapterGetNotesAPIEndpoint; GetNotesDataOrder -> base64 NoteData XML. Customer-note feature has a shopper-ID variant. | Existing notes read with platform integration. Standard read prefers platform notes over Classic, not an unconditional merge. |
| HTTP OAuth/token | RestClientHelper.PostAll -> OrderPlatformTokenHelper.GetToken -> configured OAuth settings, then authenticated adapter request. | Prerequisite for platform adapter calls. No token/secret values are included in this document. URLs, timeouts and routing content type come from CommonSettingsProvider/settings. |
| HTTP GET/JSON, membership | WebAPIMembershipAdapter.PerformEComApiCallForMembership -> RestOrdersUrl + formatted eCOMWebAPI.MembershipData.Path(membershipNo, includeRenewalFee). | MembershipService.UseEComWebAPI=true and service enabled. GET uses TLS 1.2, environment/service/tracking/API-key headers and optional proxy. 200 maps JSON member/account/name/address/status/expiry/renewal data to typed MembershipData. HTTP 404 maps to a row with empty expiration; other WebExceptions return null. DEBUG source can synthesize six-digit member responses, so build configuration can affect this path; no build was performed. |
| SOAP, legacy membership | CorporateSystemAdapter.GetMemberInfo -> CorporateSystemsWebService.GetMembershipData(long membershipNo) -> MembershipService.GetMembershipData -> typed MembershipData. | ECom membership flag false; MembershipService.Enabled=false returns null. Service exceptions are enriched/rethrown. This is an additional service hop behind OrderWebService, not the UI's direct membership host. |
| Payment Hub API, wallet | OrderAdapter.GetWalletStoredValueShopCardBalance -> WalletsAdapter.GetWalletBalances -> WalletsApi.WalletsGetWalletBalancesWithHttpInfo; WalletStoredValueBalances result. | Digital-wallet validation. WalletId required; DW-Request-Proxy header and transaction audit updates are applied; accepts HTTP 200 with matching WalletId. Wrapper errors propagate to the balance helper, which swallows them into -1. Exact SDK HTTP URI/verb is not established by the inspected wrapper. |
| SOAP/WCF, Enterprise payment | ETSCreate -> PaymentSessionServiceClient.create; other ETS operations use session/token/payment adapters. | Optional new/edit tokenized tender. Merchant/account classification from warehouse/tender lookup, EnterprisePayment configuration and AccertifyVersion. Does not imply credit settlement completed. |
| Browser/payment-provider | TokenizerUrl/VoiceTokenizerURL/EckohVoiceTokenizerURL; CyberSource microform capture context and authorization. | Flags/access determine which hosted/tokenized input is available. Browser-provider internals and actual deployed URLs cannot be reconstructed from these call sites alone. |
| SOAP, XCatalog inventory | InventoryProcessor -> XCatalogServices.GetWebItemInventoryData; itemArray warehouse/item request -> quantity/code result. | Optional RealtimeInventory.Select.Enabled on item read; successful Code=0 replaces site quantity; call errors are swallowed. |
| Messaging, financial processing | Service.QueueOMSProcessingRequestMessage(Fulfilled, warehouse, order ID, shipment). | Non-held credit after save; schedules subsequent processing. Immediate refund helpers are disabled by source constants. |
| Messaging, precollected tenders | UpdateOrder -> QueueOMSProcessingRequestMessageForARSettlement for IsFundsCollectedAlready tenders in line activity settlements. | Held DigitalWalletSC credit is explicitly skipped; other eligible tenders can queue settlement work through this nested save path. |
| Messaging, fulfillment | ValidateDataForSpecialOrderTypes -> QueueFileDrop(TireData/CWTData). | Eligible numeric non-fee credit lines with fulfillment history and no hold. These messages can be emitted during special-order validation, before the later outer create transaction scope. |
| Messaging, AppleCare | QueueFileDrop(AppleCareOrder, CancelAppleCareOrder processing request). | AppleCare.Feature.Enabled, AppleCare line, and no CPC reason; held and non-held credit branches both include cancellation queueing. |
| Database then messaging, email | EmailService.QueueEmailToSendToWC -> EmailAccess.InsertEmailGenerationQueue and downstream request handling. | Recipient/policy/type/subtype/tender/reason restrictions. Queueing is not proof of external mail delivery. |
| Conditional shared save/inventory | UpdateOrder calls ItemService.UpdateBackOrderAvailableQuantityDecrement for backorder rows; UpdateDropshiprAvailableQuantity for EDI catalog/non-presell lines with updateInventory=true; SendRealTimeDemandMessage when InventoryChangesId exists. | Data-dependent shared save side effects, not unconditional credit calls. ReserveFulfillmentCenterInventory is invoked by UpdateOrder but guarded to ordinary Order/Exchange, so it does not reserve fulfillment-center inventory for CreditMemo. |

Boundary owners: [OrderAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Order/OrderAdapter.cs), [CorporateSystemAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Common/CorporateSystemAdapter.cs), [CorporateSystemsWebService.asmx.cs](../../src/Costco.Services.CorporateSystems/CorporateSystemsWebService.asmx.cs), [WalletsAdapter.cs](../../src/Costco.BusinessServices.OrderManagement/Payment/PaymentsHub/WalletsAdapter.cs), [EmailService.cs](../../src/Costco.BusinessServices.OrderManagement/Services/EmailService.cs), [Service.cs](../../src/Costco.BusinessServices.Messaging/Service.cs).

### Queue Transport and Atomicity

Service.WriteTheMessage selects MessageBroker through MasterLookupAccess.GetMessageTypes. Exactly one matching message-type row is required. IsUsingQueue selects MSMQ QueueLocation; otherwise FileLocation receives a GUID-named XML file. The queue implementation sends with MessageQueueTransactionType.None; file writes are ordinary filesystem operations. Do not assume these sends/file drops participate atomically in the SQL TransactionScope merely because a caller is inside it. A later create failure can therefore leave an already emitted integration message. Actual transport selections/locations are database configuration, not established here. [MessageBroker.cs](../../src/Costco.BusinessServices.Messaging/MessageBroker.cs).

## Database and DataObject Trace

### Save Order and Generated Keys

OrderAdapter.UpdateOrder sets up OrderObject relationships, normalizes pre-save data, and records pending row IDs. It then updates bill address -> header (creating a customer when CustomerId <= 0) -> optional batch settlement/fraud/milestone -> ship address/ship-to -> parent, child and grandchild lines -> gift messages -> payments/eligible authorizations -> account features and transaction IDs -> cash-card queue/payment settlement -> line activities and activity settlements -> line-payment allocations -> reason/fee/hold rows -> optional inventory rows -> customer search rows -> original/reference cross-references -> order logs -> membership/campaign rows. DataSetUtilities.PropagateChanges remaps dependent keys after writes. Not every request contains every table.

Payment numbers/CVV are encrypted before payment persistence on non-import, non-Exchange saves; credit-card authorizations are only persisted under the relevant CyberSource/payment-account conditions. OrderAdapter's creation call bypasses UpdateOrder's internal lock check; the UI preflight lock is a separate earlier step. The supplied RowState determines insert/update/delete behavior. Discarding it or treating temporary IDs as permanent changes the write semantics.

| Data Boundary | Method / Stored Procedure Evidence | DataObject / Business Use |
|---|---|---|
| OMSOrders read | OrderGetterAccess.GetOrderDataWithLinkedOrders -> `dbo.Order_OrderData_GetOrderAndLinkedOrdersbyOrderId_r` | OrderData original/linked graph; line statistics are then calculated locally. |
| OMSOrders identity | OrderGetterAccess.GetNextIdValue -> `Counter_GetNext_u`; UON fallback for source number, shipment-number allocation for special orders | Counter enum selects identity domain; IDs are not assumed contiguous or rolled back on later failure. |
| OMSOrders enrichment | OrderGetterAccess.NarvarImageUrl -> `GetNarvarImageUrl_r`; OrderSaveAccess BusinessReconcile source-system lookups | Image URL and reconciliation metadata on new linked order. |
| OMSOrders save | OrderSaveAccess.UpdateOrderHeader -> `dbo.OrderHeader_OrderData_i` / `dbo.OrderHeader_OrderData_u`; output Id on insert; header Version increments for modified/unchanged rows | OrderData header and generated identity; other tables use the named Update/Insert methods in the ordered save above. |
| OMSItems read | ItemAccess.GetItemData -> `[Item_ItemData_ByItemNumber_r]` | ItemData -> OMS item lists and primary metadata. |
| OMSOrders lookup | MasterLookupAccess.GetDynamicCodeTable -> `dbo.ReasonCode_CodeLookupDataForReasonCode_r`; domain lookup/caches | ReasonCodeLookupData and domain tables for warehouse/tender/hold policy. |
| OMSReturns read | ReturnService.GetReturnById -> ReturnAdapter.GetReturnById -> ReturnGetterAccess.GetReturnDataById -> `dbo.Return_ReturnData_ByReturnHeaderId_r` | ReturnData in ReturnWebServiceSendReceiveObject. |
| OMSReturns write | ReturnAdapter.UpdateReturnLineItemActivity -> ReturnAccess.UpdateReturnLineItemActivity -> `dbo.ReturnLineItemActivity_i` / `dbo.ReturnLineItemActivity_ById_u`; increment header via `dbo.ReturnHeader_IncrementVersion_u` | Generated return-to-credit activity identities remapped after order save. Modified existing activities are accepted before the insert-focused update path. |
| Application notes | NoteAccess.GetNotes; generic `dbo.Notes_NoteData_r`; NoteAccess.UpdateNotes for changed/new identity-remapped notes and AddSystemNotes | NoteData -> staged OMSNoteData -> persisted credit/order/payment notes. |
| Application locks | Application LockService and its data-access dependencies | LockData owner/success state, separate from OrderHeader version check. |
| Email queue | EmailAccess.InsertEmailGenerationQueue | Queued email intent, not external SMTP response. |

DataServices sources: [OrderSaveAccess.cs](../../src/Costco.DataServices.OrderManagement/OrderSaveAccess.cs), [OrderGetterAccess.cs](../../src/Costco.DataServices.OrderManagement/OrderGetterAccess.cs), [ReturnGetterAccess.cs](../../src/Costco.DataServices.ReturnManagement/ReturnGetterAccess.cs), [ReturnAccess.cs](../../src/Costco.DataServices.ReturnManagement/ReturnAccess.cs), [ReturnAdapter.cs](../../src/Costco.BusinessServices.ReturnManagement/Return/ReturnAdapter.cs).

Stored procedure names establish application/database boundaries, not the procedures' full internal SQL effects. Triggers, permissions, deployed procedure definitions, remote database links and downstream jobs are not verified by these C# call sites.

## Request and Response Contracts

| Contract | Fields / Meaning / Transformation |
|---|---|
| CreateCreditOrderRequestModel | OrderHeaderId:long, ReturnOrderId:long. Used by access/bootstrap. |
| AddItemLoadRequestModel | WarehouseNumber:int, ItemNumber:string, ItemNumberList:IList<string>, IsGridStructureAvailable:bool, IsReasonCodeLookUpDataAvailable:bool, IsSupportsMultipleTaxComponentsAvailable:bool. Different actions use scalar versus list input. |
| AddExclusionModel | ItemTypeId:int, SeqNumber:string; controller int.Parse can throw for invalid sequence text. |
| ReviewOrderRequestModel | MembershipNumber:string, Warehouse:int, HoldCodeIdList:string, and IsGridStructureAvailable/IsHoldCodeWarehouseDomainsAvailable/IsOrderListHoldCodeDataAvailable booleans. Cache flags affect which response fields are populated. |
| ValidateDigitalWalletRequestModel | MembershipNumber:string, WalletId:string, OrderHeaderId:long, AmountToCharge:decimal. Output booleans IsMembershipValid/IsDigitalWalletOverLimit. |
| CreditOrderCreationRequestModel | OMSCreditOrderOrginalData:OMSOrderData (source spelling preserved), OMSCreditOrderData:OMSOrderData, OMSReturnData:OMSReturnData, OMSNotesData:OMSNoteData. |
| OMSOrderData | JSON-facing lists for header, bill/ship addresses, ship-to, line items/activities, payment and allocations, authorization/settlement, reason codes, holds, original/reference cross-references and working totals. Not every list is persisted; typed mapping and RowState select actual changes. |
| OMSNoteData | Notes and bulk-note associations; changed notes gain standardized audit/default fields, then map to typed NoteData. Payment notes refer to temporary payment IDs until create remaps them. |
| OMSReturnData | Return header/lines/activities, package associations and related return data; credited-line activity references link to the new order/line activities. |
| CreditOrderCreationResponseModel | SourceOrderNumber:string. Nonempty means the UI can show the generated linked-order number; empty means UI failure. It does not include a settlement receipt or guarantee all asynchronous work completed. |
| SOAP DataSets | JSON object lists -> Map*DataObjectToDataTable -> typed DataSets with DataRowState -> SerializeDatasetToArray -> SOAP bytes; reverse uses ConvertFromBinary and header extraction. |
| Platform adapter DataSets | Typed DataSets -> base64 of XML -> XML operation wrapper over HTTP -> base64 result -> XML reader with InferSchema -> typed DataSet -> SOAP serialization. This is a distinct encoding from the original SOAP byte-array serialization. |

DTO sources: [CreateCreditOrderRequestModel.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CreateCreditOrderRequestModel.cs), [AddItemLoadRequestModel.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CreateCreditOrder/AddItemLoadRequestModel.cs), [ReviewOrderRequestModel.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CreateCreditOrder/ReviewOrderRequestModel.cs), [CreditOrderCreationRequestModel.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/WebAPI/Models/CreateCreditOrder/CreditOrderCreationRequestModel.cs).

## Business Rules and Validation

1. Creating a credit requires create-credit access; viewing complete tender data, changing tender, adding non-original items, exceeding original unit price, changing totals and exceeding original balance are separate privileges. Page authorization and cached API login are not equivalent to rechecking all business privileges at final persistence.
2. Original order must exist and not be cancelled, a CreditMemo, or a TwoPercentReRing source. Current nonarchive version and lock are checked before editing. Archive originals skip the transaction-data lock.
3. Credit selection requires shipment history. Return quantities for non-component return rows must not exceed shipped + recharged - absolute(returned). Return types are constrained by CreateCredit.Valid.ReturnTypeIds. The C# helper treats empty setting as unrestricted; the JavaScript implementation splits the supplied value and does not implement the identical empty-value test, so parity should not be assumed.
4. Only active reason codes marked UseForCreditMemo appear in the item-entry lookup. A selected sentinel reason value -99 disables Save. Customer-service/default reason exclusions are configuration-driven.
5. Unit price input normalizes negatives and invalid numeric values; above-original price requires privilege and a confirmation popup. Without privilege the UI restores the previous value.
6. UI removes Colorado retail-delivery-fee item/type from original selectable lines. This is response filtering in GetCreditOrderData, not proof of a universal server-side persistence prohibition.
7. BML credits cannot exceed remaining original BML amount after other BML allocations. Coupon credit cannot exceed absolute original coupon amount. Other payment credit is capped by original total less coupons where original coupon amount is positive. Tender lists and warehouse-specific exclusions further constrain choices.
8. Membership validity and digital-wallet stored-value limit are separate checks. Invalid membership, over-limit, or both produce distinct warnings. Balance failure sentinel -1 and a null-versus-empty wallet ID can change outcomes.
9. SkyNet requires one header, valid original/reference links and New activities, and independently checks original shipped activity. MSC and migration cases have explicit exceptions/fallback behavior; those are not general permission overrides.
10. Holds suppress Fulfilled and CWT/Tire processing but do not universally suppress every side effect: AppleCare cancellation still has a held branch, and the nested settlement path has tender-specific conditions.
11. Payment pay/refund helpers must be read with their guards: shop-card pay only Order/Recharge; immediate real-time credit refund disabled in current source; fulfillment-center reservation only Order/Exchange. No claim is made that every integration visible in the shared adapter runs for CreditMemo.

UI rule source: [CreateCreditOrder.js](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Content/Scripts/WebForms/OrderManagementClient/CreateCreditOrder/CreateCreditOrder.js), [CreditOrderClientObject.cs](../../src/Costco.OMS.Web/Costco.OMS.BusinessObject/Costco.BusinessObjects.OrderManagement.Client/CreditOrderClientObject.cs).

## Error Handling and Operational Risks

| Failure / Risk | Source-Visible Behavior / Architectural Consequence |
|---|---|
| Missing/expired API login | Primary actions return null if cached login absent; SessionExpiredException, when thrown by helpers, maps to 403. Do not assert null always becomes 401. |
| Global Web API exception filter | ExceptionManager logs and uses direct/inner exception text; TimeoutException -> 408, session expiration -> 403, SoapException containing timeout -> 408 with timeout message, others -> 500. ExceptionFilter uses CreateErrorResponse, so browser commonly reads responseJSON.Message. |
| Business denial / lock conflict | Often HTTP 200 with HasAccess/ErrorMessage/IsLocked; launcher inspects business payload. |
| Empty item/header/return data | Some helper methods index [0]/primary rows without a corresponding empty-result guard. Missing data may become 500/SOAP fault rather than a uniform not-found contract. |
| Legacy missing-return check | Null-unsafe AND expression can dereference a null ReturnHeader collection. |
| Malformed SOAP payload | Deserialization precedes CreateLinkedOrder try; no modernization retry. |
| Classic missing original | Exact misspelled message controls the platform fallback; disabled integration rethrows that failure. Other errors are not fallback eligible. |
| Lost exception context | CreateLinkedOrder constructs a new Exception from message only, losing original type/stack before SOAP propagation. |
| Unlock after save | Finally unlock can fail after successful creation, exposing an error for an order that exists. |
| Network timeout/retry | No idempotency key or deduplication guarantee is visible in the traced UI request/submit contract. Verify whether an order was already created before manual resubmission. |
| Async side effects | MSMQ nontransactional sends and file drops may survive later SQL rollback; validation can emit CWT/Tire messages before main save. Successful HTTP response does not prove processing/refund/email completion. |
| Order Master bootstrap race | Popup opens outside load success callback; local-storage handoff and fallback loading can overlap. Runtime timing is not verified. |
| Tokenization errors | First five API methods generally propagate to global filter; capture/authorization methods explicitly convert failures to 500. Provider success is separate from order persistence. |
| Platform adapter empty response | Caught transport/decode errors become empty results; create service then attempts XML read and may fault. Read paths use their own empty-result fallback policies. |
| Wallet failure | Inner failure can become -1 balance; outer failure returns over-limit=true. Observability must distinguish invalid wallet from under-limit balance. |

Sources: [ExceptionFilter.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/App_Code/ExceptionHelper/ExceptionFilter.cs), [ExceptionManager.cs](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/App_Code/ExceptionHelper/ExceptionManager.cs). These are analysis observations, not code changes or confirmed production incidents.

### Legacy Finish Differences

ManualOrderWizard_FinishButtonClick reads the same four working objects from CreateCreditOrderBasePage, saves manual hold controls, then directly calls CreditOrderEntryFlow.Finish rather than the JSON controller. It emits script-driven success/error popups. Both empty source number and caught exceptions prompt the operator to verify that the order was not already created before retry. Its normalization has an apparent copy/paste defect: when ConfiguredItemType is null it assigns ConfiguredItemData to empty rather than ConfiguredItemType. It does not perform the JSON manager's UpdateNotes pass. [legacy finish handler](../../src/Costco.OMS.Web/Costco.OMS.Web.UI/Forms/Orders/CreateCreditOrder.aspx.cs#L397).

## Dependencies and Feature Configuration

| Dependency / Setting Group | Effect on This Flow |
|---|---|
| BaseUrl, friendly URLs, WebApiConfig | Browser origin/page links, unauthorized redirects, API action routing; BaseUrl is also supplied as payment target origin. |
| Cached LoginData, UserAccessWeb, AccessControlSoapExtention | Operator context, UI privileges and SOAP operation access; do not infer deployment authentication solely from controller bodies. |
| OMSOrders / OMSItems / OMSReturns / Application logical connections | Order, item, return, note and lock data access. Hosts/connection strings/credentials intentionally omitted. |
| RestOrdersUrl and RestOrdersUrl.Method.OrderNumberGenerator plus RetryCount/TimedOut | UON order number GET and SQL-counter fallback. |
| OrderPlatform.Enabled / OrderPlatform.Integration.IsEnabled / enabled feature flags | General read/create fallback routing and CustomerNotes behavior. ReturnModAdapterApiEndpoint, OrderWithLinkedOrdersAdapterApiEndpoint and NotesAdapterGetNotesAPIEndpoint come from CommonSettingsProvider. |
| Common Order Platform OAuth/API settings and API timeout | Token acquisition, authenticated XML adapter POSTs and routing headers. |
| MembershipService.Enabled / MembershipService.UseEComWebAPI | Disable membership or choose eCOM/GMP versus corporate SOAP; eCOMWebAPI.MembershipData.Path, RestOrdersUrl, proxy/environment/API-key configuration support the HTTP branch. |
| WalletStoredValueShopCard.limit / DW-Request-Proxy / PaymentsHub configuration | Wallet validation threshold, proxy routing and payment-hub SDK client. |
| RealtimeInventory.Select.Enabled / XCatalog service configuration | Best-effort live site quantity on item reads. |
| CreateCredit.Valid.ReturnTypeIds / DefaultReasonCodeIdForReturn / CustomerServiceReasonExclusionList | Return eligibility and reason selection. |
| TenderTypeIdListNotAllowedInCreditsAndRecharges / Flag_DisableAmexFor847 / CostcoCC_Disable | Eligible tender selection by policy/warehouse. |
| OrderTenderTypeIdListThatRequireOverrideForNumberChangeInCredit | Tender-number edit override requirements. |
| DefaultHoldCodeIdForManualOrders / hold-code warehouse domains | Manual hold choices and downstream processing suppression. |
| CreateOrderValidation.SettledAmountCalculation.Exclude.TenderTypeIdList / TenderTypeIdForBlockAutoCreditOrder | Settlement amount/tender restrictions exposed to client logic. |
| CustomerServiceItemForDeletedItemReturn / ItemClientObject.PrimaryItemRow.ItemNumber | Customer-service placeholder item handling. |
| Frozen.Program.ShipmethodID / Frozen.DeliveryFee.ItemID / Colorado.RetailDeliveryFee.ItemNumber | Delivery/program/fee handling and retail-delivery-fee line exclusion. |
| CITPaymentTenderType / CITPaymentCardIdentifier | Card/tender identification policy exposed during bootstrap. |
| AccertifyVersion / EnterprisePayment.* | Enterprise payment session request version, credentials and endpoint selection. |
| IsCybersourceEnabled / CybersourceMicroformJsUrl | Modern payment-input branch; does not enable hard-coded-disabled immediate credit refund. |
| EnableVoiceTokenizer / EnableEckohVT / VoiceTokenizerURL / EckohVoiceTokenizerURL / AccertifyURL | Hosted payment-entry selection with user access and merchant substitution. |
| AppleCare.Feature.Enabled / CPC reason | AppleCare cancellation queue decision. |
| MessageTypes configuration | MSMQ versus XML-file transport per processing/file-drop action; queue/file locations unknown here. |
| XML grid definitions / page session / local storage and USID | Layout definitions and original/working object handoff; browser cache flags suppress repeated loads. |

## End-to-End Sequence

```mermaid
sequenceDiagram
	actor Operator
	participant UI as ASPX Wizard / JavaScript
	participant API as OMS Web API / Manager
	participant Client as CreditOrderEntryFlow / ClientObjects
	participant SOAP as SkyNet ASMX
	participant Biz as OrderService / OrderAdapter
	participant DB as OMS Databases
	participant External as HTTP / SOAP Integrations
	participant Broker as Message Broker
	Operator->>UI: Create credit from original order / return
	UI->>API: POST GetCreditOrderAccessChecks
	API->>Client: Eligibility and version / lock
	Client->>SOAP: GetOrderWithLinkedOrders, IsVersionCurrent, Lock
	SOAP-->>Client: Original data and lock result
	UI->>API: POST GetCreditOrderData (unless handed off)
	API->>Client: SetupCreditOrder
	Client->>SOAP: Original / return / cached lookup reads as needed
	SOAP-->>UI: Mapped working data via API
	Operator->>UI: Select lines, totals, tender, notes, hold
	opt Item / membership / wallet / token entry
		UI->>API: Supporting POST actions / lookup GETs
		API->>SOAP: Item, reason, membership, wallet, ETS operations
		SOAP->>External: Configured integration calls
		SOAP-->>UI: Lookup / validation results via API
	end
	UI->>API: POST CreateManualCreditOrder (four OMS objects)
	API->>Client: Finish and map typed DataSets
	alt Nonarchive
		Client->>SOAP: CreateLinkedOrder (3 byte arrays)
	else Archive
		Client->>SOAP: CreateLinkedOrderFromArchivedOrder (4 arrays)
	end
	SOAP->>Biz: Validate and create
	Biz->>External: UON number GET (SQL counter fallback)
	opt Eligible non-held fulfillment credit
		Biz->>Broker: CWT / Tire message during validation
	end
	Biz->>DB: Ordered identity-propagating save, return activity, notes
	Biz->>Broker: Conditional settlement / Fulfilled / AppleCare
	alt Nonarchive missing-original message and platform enabled
		SOAP->>External: Return Mod XML POST with base64 DataSets
		External-->>SOAP: Created OrderData XML
	end
	SOAP-->>Client: Serialized updated OrderData
	Client->>SOAP: Unlock in finally
	Client-->>API: SourceOrderNumber
	API-->>UI: HTTP 200 creation response
	UI-->>Operator: Created number or generic failure popup
```

## Evidence Limits

This is a source-level call graph, not a captured runtime trace. Conditional paths, cache hits, active flag values, IIS virtual directories, actual service addresses, database state, provider SDK internals and downstream BizTalk settlement behavior are not proven by source alone. All named links resolve to available source, but no build, binary inspection, UI execution, network request or database query was performed. React-specific implementation remains unavailable in the inspected source surface. This document covers the named credit/linked-order workflow and its shared-control dependencies, not unrelated endpoints elsewhere in the solution.