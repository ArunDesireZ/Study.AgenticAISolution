# Manual Order Creation - Business Overview

Classic OMS | Operator-entered orders and holiday spreadsheet imports

**Feature:** Allow authorized staff to prepare, review, and create one manual order, either by entering its details in the wizard or importing a holiday spreadsheet for multiple shipments.

**Audience:** Business analysts and product owners

**Reference Basis:** *Classic OMS Order Creation - Technical Flow*, particularly UI Ergonomics And Page Sequence, End-To-End Call Sequences, and Coverage And Open Questions. This overview reflects available application source as reviewed on 27 October 2026. It does not establish live system behavior, deployed business settings, or actual external processing outcomes.

## Contents

- Part A - Common Reference
  - A1. Purpose And Scope
  - A2. Scenario Types And Business Rules
  - A3. Dependencies And Related Systems
  - A4. End-To-End Process Flow
  - A5. Information Involved
  - A6. Error And Exception Scenarios
  - A7. Duplicate Prevention And Consistency Controls
  - A8. Auditability And Business Tracking
  - A9. Business State Transitions
  - A10. Payment Conditions And Related Business Rules
- Part B - Acceptance Criteria And Scenario Coverage
  - AC-01: Create A Single Manual Order
  - AC-02: Prepare A Multi-Shipment Order From A Holiday Spreadsheet
  - AC-03: Review And Submit The Prepared Order
  - AC-04: Handle Inventory And Creation Outcomes
  - AC-05: Apply Holds And Continue Order Processing
- Appendix 1 - Additional Business Information

## Part A - Common Reference

Shared business facts are stated once here. Part B refers to the applicable sections instead of repeating them.

### A1. Purpose And Scope

Manual Order Creation lets authorized staff assemble a new order when it must be entered through Classic OMS. The wizard brings together membership, products, shipment destinations, billing, payment, notes, and optional holds, then submits one reviewed order for creation.

Two distinct preparation routes are evidenced:

- **Single manual order:** Staff enter the order details directly in the manual-order wizard.
- **Holiday spreadsheet multi-shipment order:** Staff import one holiday spreadsheet containing a billing profile and multiple item/recipient shipment details. The import prepares one order containing multiple shipments; it does not create one independent order per spreadsheet row.

Both routes share the later wizard review, payment, notes, and final creation action. The spreadsheet upload itself is not a completed order. General-purpose multi-order batch creation was not established by the reviewed source.

This overview covers the operator-facing manual order journey and the specialized holiday spreadsheet route. It does not cover order updates, cloning, credit/exchange/recharge creation, other automated imports, or general batch processing. A returned order number confirms creation as represented to the wizard; it does not prove that downstream fulfilment, payment settlement, or customer email has completed.

#### Who Uses It

| User, Application, Or Feature | Business Need | How It Uses The Capability |
| --- | --- | --- |
| Authorized order-management staff | Create a new order that must be entered manually | Enter member, item, shipment, billing, payment, and note information, review it, and submit. |
| Staff authorized for holiday spreadsheet import | Prepare a holiday order with many item or recipient rows | Upload and validate a spreadsheet, review the resulting multi-shipment working order, then complete the standard wizard. |
| Inventory and order operations | Reserve stock and continue eligible orders through fulfilment processing | Receive eligible order work after creation, subject to inventory and hold conditions. |
| Customer communications | Send eligible order confirmation messages | Receive a queued confirmation request when applicable; queueing does not prove delivery. |
| Customers and recipients | Receive the ordered goods at the intended destinations | Benefit from order and shipment details entered by staff. |

### A2. Scenario Types And Business Rules

| Scenario | Meaning | Eligibility Or Condition | Business Outcome | See |
| --- | --- | --- | --- | --- |
| Single manual order | Staff enter one order directly in the wizard | Manual-order access and valid required order information | One order is submitted for creation | A4.1 |
| Holiday spreadsheet import | Prepare one order from a spreadsheet with multiple item and shipment rows | Separate import access, supported spreadsheet format, valid billing/shipment information, and configured item limit | One working order with multiple shipments is prepared for the common wizard | A4.1 |
| Inventory reservation | Reserve eligible stock before Classic OMS saves the order | Item, warehouse, quantity, inventory policy, and any authorized override | Successful reservation allows the Classic save path to continue | A3, A6 |
| Order Platform creation | Route an eligible standard order through the Order Platform integration | Relevant integration feature is enabled | The returned order result is used when it contains a usable order number; otherwise some responses fall back to Classic processing | A3, A6 |
| Held order | Create an order with a selected or automatically applied hold | Applicable hold rules, address validation, payment condition, or operator selection | Order can be saved while ordinary downstream processing is deferred | A6, A9, A10 |

#### Business Rule Summary

1. **Access is restricted.** Ordinary manual order creation and holiday spreadsheet import use separate permissions. Access to one route must not be assumed to grant the other.
2. **The spreadsheet route is specialized.** It accepts one `.xls` file, a selected warehouse, and a standard or express shipping choice. It prepares multiple shipments within one order, not multiple independent orders.
3. **Spreadsheet size is bounded.** The source contains a default item-count threshold of 199; a business setting can override it. The live configured limit was not checked.
4. **Spreadsheet data is validated before continuing.** Billing, shipment, item, destination, tax setup, and other required information is checked. Invalid rows or items that cannot be added are reported and block progression in the observed client behavior.
5. **The wizard has a shared review and submit stage.** A prepared working order is not saved until staff complete the later wizard and choose Create Order.
6. **Inventory affects the Classic save route.** Eligible item quantities are reserved before Classic persistence. An incomplete reservation can return no order number and prevent the Classic save. Some inventory overrides are permission-dependent; they are not a universal bypass.
7. **Platform routing is conditional.** Standard orders can use the Order Platform when the integration is enabled. The detailed platform behavior is outside the available source boundary, and not every platform error triggers Classic fallback.
8. **Holds can defer follow-on work.** Invalid address handling can create a hold when the applicable setting is enabled. Payment conditions can also add holds. In the reviewed Classic path, an order on hold does not receive the ordinary imported-processing request or the same confirmation-email queueing behavior.
9. **Creation, processing, and communication are different outcomes.** A returned order number identifies the created order. It does not establish shipment completion, settlement, or email delivery.
10. **No safe repeat-submission guarantee was established.** After an uncertain response, verify whether an order exists before submitting again; this is operational guidance, not an automatic system safeguard.

### A3. Dependencies And Related Systems

| System Or Team | Business Responsibility | Information Or Outcome Provided | Dependency Impact |
| --- | --- | --- | --- |
| Classic OMS | Prepare, save, identify, and track the manual order | Working order, order number, shipment, payment, note, and hold information | Incomplete or invalid order information can prevent creation. |
| Item and shipping reference services | Establish item eligibility and available shipping choices | Item details, price/tax context, warehouse, shipping methods, and restrictions | Missing item or shipping data can block import or wizard progression. |
| Inventory services | Reserve eligible quantities and update inventory systems | Reservation results and conditional inventory updates | Insufficient or unavailable inventory can prevent the Classic creation path or require an authorized override. |
| Address validation | Check bill-to and shipment destinations | Validation outcome for addresses | Invalid addresses can require correction or an applicable hold. |
| Order Platform | Create eligible standard orders outside the Classic save route | Order creation response | Availability and feature enablement affect which processing path is used. Detailed platform rules are not established here. |
| Payment and tokenization services | Support tender entry and applicable authorization/payment checks | Payment-entry results and tender-related information | A payment issue may block a step or result in an order hold; final settlement is separate. |
| Order processing operations | Continue eligible created orders | Processing request for orders not held | Queueing does not prove fulfilment completion. |
| Customer communications | Prepare eligible order confirmation messages | Confirmation request queued for an available email address | Queueing does not prove delivery or receipt. |

These are conceptual dependencies, not a confirmed ownership chart. Service availability, active settings, and actual external outcomes were not checked.

### A4. End-To-End Process Flow

#### A4.1 Business Narrative

##### Single Manual Order

1. Staff open the manual-order wizard with the required access. Classic OMS prepares an unsaved order for the selected warehouse.
2. Staff enter or confirm membership details, select items and quantities, and provide shipment, gift-message, and billing information as applicable.
3. Staff review totals, allocate payment, add notes, and select any permitted hold. Wizard controls and access rules can constrain the available changes.
4. Staff review the assembled order and choose Create Order. The system applies relevant address and payment hold rules and attempts the applicable order-creation route.
5. When creation succeeds and the system returns an order number, the wizard confirms the new order. Missing order number or an exception is shown as an error; it may require operational verification before a retry.
6. Eligible orders without a hold can be queued for subsequent order processing. Confirmation communication may also be queued when applicable.

##### Holiday Spreadsheet Multi-Shipment Order

1. Staff open the spreadsheet-import route with its separate access, select a warehouse and standard or express shipping, and upload one `.xls` file.
2. Classic OMS checks the spreadsheet structure and required billing and shipment information. The source has a default item limit of 199, subject to the live business setting.
3. The system checks items, tax and shipping data, destination restrictions, address information, and inventory. It maps valid rows into one order with multiple recipient shipments.
4. If validation or item-addition errors are returned, staff are shown the errors and cannot continue from the import step. The file must be corrected and imported again.
5. A successful import displays a bill-to and shipment summary and enables the wizard to continue. This indicates that a working order was prepared, not that it was created.
6. Staff continue through the common membership, review, payment, notes, final review, and Create Order stages. The single order save, inventory, hold, and downstream rules then apply.

#### A4.2 Business Sequence Diagram

```mermaid
sequenceDiagram
    actor Staff as Authorized Staff
    participant Wizard as Order Wizard
    participant OMS as Classic OMS
    participant Platform as Order Platform
    participant Inventory as Inventory Services
    participant Operations as Order Processing
    participant Notices as Customer Communications
    alt Single manual order
        Staff->>Wizard: Enter one order and its shipment details
        Wizard->>OMS: Prepare the working order
    else Holiday spreadsheet multi-shipment order
        Staff->>Wizard: Select warehouse and shipping, then upload one spreadsheet
        Wizard->>OMS: Validate spreadsheet and prepare one multi-shipment order
        alt Spreadsheet or item validation fails
            OMS-->>Wizard: Return validation errors and block continuation
            Wizard-->>Staff: Show errors for correction
        else Import is valid
            OMS-->>Wizard: Return working order and shipment summary
            Wizard-->>Staff: Allow continuation to the common order steps
        end
    end
    Staff->>Wizard: Review details, allocate payment, add notes, and choose holds
    Staff->>Wizard: Submit Create Order
    Wizard->>OMS: Submit the reviewed order
    alt Order Platform route is enabled
        OMS->>Platform: Request standard order creation
        Platform-->>OMS: Return order creation result
        opt Result has no usable order number and fallback applies
            OMS->>Inventory: Reserve eligible item quantities
            Inventory-->>OMS: Return reservation results
            OMS->>OMS: Save order through Classic processing when reservation succeeds
        end
    else Classic creation route
        OMS->>Inventory: Reserve eligible item quantities
        Inventory-->>OMS: Return reservation results
        OMS->>OMS: Save order when reservation succeeds
    end
    alt Order is created without a hold
        OMS->>Operations: Queue eligible order for processing
        opt Confirmation is eligible
            OMS->>Notices: Queue order confirmation
        end
    else Order is held or creation did not complete
        OMS-->>Wizard: Return hold or creation outcome
    end
    OMS-->>Wizard: Return an order number when available
    Wizard-->>Staff: Confirm creation only when an order number is returned
```

The diagram presents the business handoffs, not a guarantee of external completion. Platform internals, inventory-service failure details, order processing, settlement, and email delivery are not fully established by the available source.

### A5. Information Involved

#### A5.1 Information Needed And Returned

| Business Step | Information Needed | Information Returned | Business Use |
| --- | --- | --- | --- |
| Start the order | Operator access, warehouse, and applicable order route | Working order and available controls | Determine whether staff can prepare an order. |
| Enter a single order | Membership, item and quantity, billing, shipment, payment, and optional notes | Item details, totals, validation feedback, and review information | Assemble one order for review. |
| Import a holiday order | Spreadsheet, warehouse, shipping choice, billing profile, recipient, item and quantity details | Validation messages, mapped working order, billing summary, and shipment count | Prepare a multi-shipment order without creating it yet. |
| Review and submit | Completed working order, payment allocation, notes, and any hold selection | Creation result and, on success, order number | Confirm whether Classic OMS returned a created-order identifier. |
| Follow the order | Order number and current hold/processing information | Order record and applicable downstream processing state | Track subsequent work without treating creation as fulfilment completion. |

#### A5.2 Business Meaning And Transformations

- Ordinary entry and spreadsheet import both produce a working manual order that is reviewed and submitted once.
- Spreadsheet detail rows become order items and shipment-recipient groups. They do not each become separate orders.
- Item totals and shipping choices are combined with warehouse, destination, address, and inventory context before final submission.
- Address validation and payment rules can change the order's hold state before it is saved.
- An order number, an inventory reservation result, an order-processing request, a queued confirmation, and settled payment are separate business facts.

### A6. Error And Exception Scenarios

| ID | Business Situation | User Or Business Impact | Recovery Or Next Action | See |
| --- | --- | --- | --- | --- |
| E-01 | Staff lack access to ordinary order creation or spreadsheet import | The corresponding route is unavailable. | Request the appropriate permission; access to one route does not establish access to the other. | A2 |
| E-02 | Spreadsheet type, layout, required fields, or item limit is invalid | The import cannot produce a usable working order. | Correct the spreadsheet and upload it again. The active item limit must be confirmed from deployed settings. | A2, A4.1 |
| E-03 | A spreadsheet item is not found, is unsupported, lacks required tax setup, or cannot ship to a destination | The affected import reports an error and blocks continuation. | Correct item or destination details and retry the import; exact correction ownership is not established. | A4.1, A5 |
| E-04 | Address validation fails | The order may be blocked or placed on hold depending on the applicable setting and route. | Correct the address or follow the hold/review process configured for the order. | A2, A9 |
| E-05 | Inventory cannot be reserved | The Classic save path may return no order number and the order is not confirmed as created. | Check current inventory and any permitted override before trying again. Do not treat an empty confirmation as a completed order. | A2, A7 |
| E-06 | Order Platform returns no usable creation result | The system can fall back to Classic for applicable responses; selected timeouts and server errors can instead surface as errors. | Verify the order state before repeating an uncertain submission. | A2, A7 |
| E-07 | No order number is returned or final submission errors | Staff do not have a creation confirmation; underlying outcome may need reconciliation. | Search for the order before retrying. This is recommended operational guidance, not an automatic duplicate check. | A7, A9 |
| E-08 | Payment information is invalid or a payment condition requires a hold | The order may not follow the expected payment path or may be held. | Resolve the payment issue or route the order for appropriate review. Financial settlement timing is not established. | A10 |
| E-09 | Downstream processing or email has not completed | A created order may not yet be processed or communicated. | Check the relevant operational or communications status; creation confirmation is not proof of completion. | A3, A9 |

### A7. Duplicate Prevention And Consistency Controls

| Control | Business Behavior | Risk Addressed | See |
| --- | --- | --- | --- |
| Separate route permissions | Ordinary creation and spreadsheet import have distinct access checks. | Unauthorized order creation through a different entry route. | A2 |
| Import validation | Required spreadsheet information, item support, and item-count threshold are checked before continuation. | Creating an order from malformed or incomplete import data. | A4.1, A6 |
| Shared final review | Both preparation routes continue to the same review and explicit Create Order action. | Confusing a working draft or successful import with a saved order. | A4 |
| Inventory reservation | The Classic route checks reservation outcomes before persistence. | Saving a Classic manual order when required inventory reservation did not succeed. | A2, A6 |
| Repeat-submission protection | No universal once-only submission guarantee or safe automatic retry was established. | Duplicate creation after an interrupted or ambiguous response. | E-07 |

### A8. Auditability And Business Tracking

| Business Event | What Is Tracked | Business Purpose | Availability Or Limitation |
| --- | --- | --- | --- |
| Manual order creation | Order number, order details, item quantities, shipment groups, payments, and applicable holds | Identify and manage the created transaction | Creation record is evidenced; reporting access and retention are not assessed. |
| Order notes | Notes submitted with the order | Preserve relevant staff-entered context | Incomplete blank notes are removed before save in the inspected path. |
| Holiday import preparation | Billing summary, shipment count, and returned validation errors | Let staff review what the spreadsheet produced | Import preparation does not create an order; a complete durable import audit was not established. |
| Inventory reservation | Reservation result associated with eligible order lines | Show whether the Classic save path can proceed | Detailed inventory history and reconciliation behavior were not expanded. |
| Downstream work and confirmation | Processing request and eligible confirmation queue request | Continue order handling and communication | Queue acceptance does not prove processing or delivery. |

### A9. Business State Transitions

| Starting State Or Situation | Trigger Or Decision | Resulting State | Business Consequence |
| --- | --- | --- | --- |
| No order entered | Staff start the wizard | Unsaved working order | Details can be reviewed and changed; no order number exists yet. |
| Holiday spreadsheet selected | Validation succeeds | Unsaved multi-shipment working order | Staff continue in the common wizard; the order is not yet created. |
| Spreadsheet or item validation fails | Required data is missing or invalid | Import remains blocked | Staff must correct the file before continuing. |
| Reviewed order submitted | Platform returns a usable result or Classic reservation/save succeeds | Created order with returned order number | Staff can identify the order; downstream work remains separate. |
| Created order has a hold | Applicable hold is present | Created but held order | The ordinary imported-processing request and confirmation queue may be suppressed in the Classic path. |
| Creation result is missing or an error is returned | Submission or dependency outcome is uncertain | Outcome not confirmed to staff | Verify current order state before resubmitting. |

The available source does not establish a complete lifecycle for fulfilment, payment settlement, or communication delivery.

### A10. Payment Conditions And Related Business Rules

Payment is entered and reviewed within the common wizard. Tender availability and payment-entry behavior depend on operator permission, warehouse, and applicable payment services. Some payment actions can perform tokenization or authorization-related checks; the complete provider behavior is outside this scope.

Before final save, the order flow can apply a no-payment hold when an active no-payment tender exists. A non-credit tender can also require a hold unless the operator has the relevant bypass access. Address validation may create a hold under a configured rule. In the inspected Classic path, orders with a hold do not receive the ordinary imported-processing request; an eligible order confirmation is also not queued by that branch.

Order creation is not proof of payment settlement, refund, or completion of any later financial processing. Exact tender eligibility, hold policy, and provider outcomes require confirmation from deployed business configuration and payment operations.

## Part B - Acceptance Criteria And Scenario Coverage

The criteria below describe reverse-engineered behavior from available source. They are not verified test results or formally approved business policy. Operational recommendations are guidance, not claims about automatic system controls.

### AC-01: Create A Single Manual Order

#### Acceptance Criteria: Single Manual Order

**Basis:** Observed behavior; business approval is needed for policy beyond the implemented access and validation rules.

**Given** an operator has manual-order access and required order details are available

**When** the operator completes the wizard and submits Create Order

**Then** the system confirms creation only when it returns an order number

#### Scenario Coverage: Single Manual Order

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Standard order entry | Authorized operator and required details | Complete wizard and submit | Order creation is attempted and a returned order number is shown | Observed in source |
| Missing access | Operator lacks manual-order permission | Open the standard route | Access is denied | Observed in source; live permissions not checked |

#### Applies From Part A: Single Manual Order

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Entry and submission | One working order goes through common review and final creation | A2, A4 |
| Confirmation | A returned order number is the creation confirmation | A5, A9 |

### AC-02: Prepare A Multi-Shipment Order From A Holiday Spreadsheet

#### Acceptance Criteria: Holiday Spreadsheet

**Basis:** Observed behavior; this is a specialized holiday import, not a general multi-order batch capability.

**Given** an operator has spreadsheet-import access and a supported spreadsheet within the configured item limit

**When** the operator selects warehouse and shipping and uploads the file

**Then** valid rows prepare one multi-shipment working order for later wizard review; invalid data blocks continuation

#### Scenario Coverage: Holiday Spreadsheet

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Valid holiday spreadsheet | Required billing, item, and recipient details are valid | Upload and validate | One working order with multiple shipments is prepared and summarized | Observed in source |
| Missing or invalid spreadsheet information | Required fields or rows fail validation | Upload and validate | Errors are returned and the operator cannot continue | Observed in source |
| Item exceeds configured limit | Spreadsheet item count is over the deployed maximum | Upload and validate | Import is rejected; actual deployed maximum must be confirmed | Default 199 observed; live setting unverified |
| Unsupported item or destination | Item, tax, shipping, or destination check fails | Import rows are processed | An error is reported and the import does not enable continuation | Observed in source |

#### Applies From Part A: Holiday Spreadsheet

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Bulk distinction | Spreadsheet rows become shipments within one order, not independent orders | A1, A2, A4 |
| Error handling | Import errors are separate from final order-save errors | A6, A9 |

### AC-03: Review And Submit The Prepared Order

#### Acceptance Criteria: Shared Submission

**Basis:** Observed behavior.

**Given** a working order was prepared through either supported route

**When** staff complete membership, review, payment, and notes and choose Create Order

**Then** both routes use the common final order-creation process

#### Scenario Coverage: Shared Submission

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Single-entry order | Wizard contains one manually prepared order | Complete review and submit | Shared manual-order save is called | Observed in source |
| Holiday-import order | Wizard contains one imported multi-shipment working order | Complete the same later steps and submit | The same single-order save is called | Observed in source |

#### Applies From Part A: Shared Submission

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Shared process | Preparation differs; final review and save are shared | A4 |
| Payment and holds | Tender, address, and hold conditions can affect the final route | A2, A10 |

### AC-04: Handle Inventory And Creation Outcomes

#### Acceptance Criteria: Inventory And Result

**Basis:** Observed behavior; retry recommendations require operational confirmation.

**Given** a reviewed standard order is submitted

**When** inventory reservation or the applicable order-creation route returns an outcome

**Then** the operator receives a creation confirmation only when an order number is returned

#### Scenario Coverage: Inventory And Result

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Classic inventory reservation succeeds | Eligible quantities can be reserved | Submit through Classic processing | Order save can continue | Observed in source |
| Classic inventory reservation is incomplete | One or more eligible quantities are not fully reserved | Submit through Classic processing | The save path returns without a confirmed order number | Observed in source |
| Order Platform returns a usable number | Platform route is enabled for the order | Submit | Returned order result is used | Observed at integration boundary; remote rules unknown |
| Submission has an uncertain result | No order number or an error is received | Consider retrying | Verify order existence first; no automatic once-only control is established | Guidance; retry safety unconfirmed |

#### Applies From Part A: Inventory And Result

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Inventory and routing | Reservation and platform feature conditions affect creation | A2, A3, A6 |
| Duplicate prevention | No general safe retry guarantee is established | A7, A9 |

### AC-05: Apply Holds And Continue Order Processing

#### Acceptance Criteria: Holds And Processing

**Basis:** Observed behavior; deployed hold configuration and operational policy require confirmation.

**Given** a hold is selected or an applicable address/payment rule adds a hold

**When** the order is saved

**Then** the order may be created while ordinary downstream processing and confirmation queueing are deferred in the inspected Classic path

#### Scenario Coverage: Holds And Processing

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Order has no hold | Creation succeeds and no hold applies | Save completes | Eligible order processing and confirmation requests may be queued | Observed, conditional |
| Order has a hold | A selected or rule-driven hold is present | Save completes | Ordinary imported-processing and confirmation queueing are suppressed in the inspected Classic path | Observed, subject to route/configuration |
| Invalid bill-to address | Address validation fails and the applicable setting is enabled | Submit order | An address-related hold may be applied | Observed, setting value unverified |

#### Applies From Part A: Holds And Processing

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Business state | Created orders can be held rather than following the ordinary processing path | A9 |
| Payment and address conditions | Some conditions cause holds before or during save | A6, A10 |

## Appendix 1 - Additional Business Information

### Information Reference

| Business Step | Information Supplied | Information Received | Notes |
| --- | --- | --- | --- |
| Start order | Warehouse and route access | Empty working order and available choices | Access and configuration are deployment-dependent. |
| Enter one order | Member, item, quantity, billing, shipment, payment, note, and hold details | Validation and review totals | One manual order is prepared. |
| Holiday import | One spreadsheet, warehouse, shipping choice, billing, item, and recipient details | Validation messages, working order, and shipment summary | Import prepares a single multi-shipment order; the configured limit must be confirmed. |
| Final submit | Reviewed working order and payment/hold choices | Order number or an error/incomplete result | An error should not automatically be interpreted as proof no order exists. |
| Post-creation | Order identity and applicable hold state | Processing or confirmation queue state | Queue acceptance is not final fulfilment or delivery. |

### Open Questions And Evidence Limitations

- Confirm whether business owners consider Holiday Import the intended bulk order-creation capability. The inspected source supports multiple shipments in one order, not a batch of independent orders.
- Confirm the deployed holiday-import item limit and whether spreadsheet template requirements have changed.
- Confirm how staff should reconcile an order when submission returns no order number or an interrupted error, and what checks must occur before retrying.
- Confirm active Order Platform routing, inventory override policy, hold configuration, payment behavior, and confirmation-email policy with the responsible business owners.
- Source inspection did not establish live permissions, external acknowledgements, downstream fulfilment completion, final payment settlement, or email delivery. No binaries/DLLs, builds, tests, or runtime processing were used.
