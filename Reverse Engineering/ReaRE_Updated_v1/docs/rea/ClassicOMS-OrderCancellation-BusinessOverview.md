# Order Cancellation - Business Overview

Classic OMS | Customer Service And Order Fulfilment

**Feature:** Enable authorized staff to cancel eligible outstanding order quantities, coordinate with fulfilment partners when necessary, and track the resulting business outcome.

**Audience:** Business analysts and product owners

**Reference Basis:** Classic OMS Order Cancellation - Technical Flow, particularly UI Ergonomics And Page Sequence, End-To-End Call Sequences, cancellation rules, operational and financial side effects, and Coverage And Open Questions. This overview reflects available application source as reviewed on 27 October 2026. Neither document establishes live system behavior, deployed business settings, or actual external processing outcomes.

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
  - AC-01: Authorized Access And Restricted Holds
  - AC-02: Full And Partial Quantity Cancellation
  - AC-03: Reasons, Review, And Abort
  - AC-04: Existing Fulfilment Commitments
  - AC-05: Restricted Items And Related Charges
  - AC-06: Supported Vendor Cancellation Request
  - AC-07: Vendor Requiring Manual Follow-Up
  - AC-08: Batch Submission And Result Review
  - AC-09: Stale Information And Repeat Requests
  - AC-10: Conditional Financial Handling
  - AC-11: Uncertain Or Failed Outcomes
  - AC-12: Cancellation History And Notifications
- Appendix 1 - Additional Business Information

## Part A - Common Reference

Shared business facts are stated here. Part B refers to these sections rather than defining a separate set of rules.

### A1. Purpose And Scope

Order Cancellation lets staff stop eligible outstanding purchases, or selected quantities within them, when they should no longer proceed. It supports customer-service requests and operational correction while protecting quantities already shipped, respecting fulfilment commitments, and retaining reasons for the change.

The capability has three materially different outcomes:

- **Cancelled:** The application reports that eligible order or fulfilment quantities have been cancelled. This does not independently confirm that a refund has settled.
- **Cancellation requested:** A supported vendor has been sent a request. The vendor-controlled fulfilment outcome remains pending; request acceptance is not final cancellation.
- **Submitted for batch processing:** Work has been submitted for later processing. Staff must review Batch Processing Results to establish individual outcomes.

The scope includes standard order/line cancellation, advanced cancellation involving associated fulfilment work, and the batch-submission branch. It does not cover return cancellation, reinstating a cancelled order, every automatic cancellation process, or the complete vendor acknowledgement lifecycle.

This document describes reverse-engineered current behavior, not a proposed redesign or an approved cancellation policy. It does not establish a universal customer cancellation deadline or guarantee that every order can be cancelled before delivery.

#### Who Uses It

| User, Application, Or Feature | Business Need | How It Uses The Capability |
| --- | --- | --- |
| Authorized customer-service or order-management staff | Respond to a cancellation need on an existing order | Review Order Master information, select eligible quantities, provide reasons, and confirm the action. |
| Staff using Advanced Cancellation | Coordinate order changes with existing purchase orders or picktickets | Review fulfilment work and request or perform the applicable cancellation. |
| Staff using batch-processing or held-order workflows | Process selected lines and review later outcomes | Submit work and consult Batch Processing Results; permission and eligibility still matter. |
| Fulfilment partners and supported vendors | Determine whether fulfilment can be stopped | Receive cancellation work or a request through the relevant business integration. |
| Customers | Avoid receiving unwanted outstanding purchases and understand the result | Benefit from staff action and eligible communications; direct customer self-service is not established by this operator-flow analysis. |

### A2. Scenario Types And Business Rules

| Scenario | Meaning | Eligibility Or Condition | Business Outcome | See |
| --- | --- | --- | --- | --- |
| Whole-order cancellation | Cancel the remaining eligible portion of an order | Active order and no active fulfilment that blocks the standard whole-order action | Remaining quantities and order status are evaluated for cancellation. | A4, A9 |
| Selected-line or partial cancellation | Stop only selected outstanding quantities | Requested quantity must fit what remains available; fulfilment commitments can further restrict it | Selected quantities are cancelled while other quantities may remain active or shipped. | A5, A9 |
| Advanced cancellation | Coordinate cancellation with existing fulfilment work | Suitable access, current order information, item eligibility, and fulfilment-specific conditions | Direct cancellation, vendor request, manual follow-up, or failure. | A4, A6 |
| Supported-vendor request | Ask a participating vendor to stop fulfilment | Vendor request channel supported and request considered valid | Cancellation requested; final vendor outcome is not established at submission. | A4, A7 |
| Unsupported-vendor case | Cancellation cannot be requested through this channel | Vendor does not support the available request mechanism | Staff are directed to CommerceHub or email; no automated vendor completion is established. | A6 |
| Batch processing | Handle submitted cancellation work later | Selected work is routed to batch processing | Submission acknowledgement followed by operational result review. | A4, A6 |

#### Business Rule Summary

1. **Access is restricted.** Standard initialization checks cancellation permission. Certain holds restrict who may confirm cancellation. Advanced and standalone screens have their own access arrangements; this analysis does not prove that every route applies identical checks.
2. **Use current order information.** The application checks whether the order is locked or has changed. Staff cannot assume an old screen remains valid after another user or process changes the order.
3. **Outstanding quantity matters.** For ordinary positive-quantity purchases, the displayed outstanding quantity is ordered quantity less previously cancelled and shipped quantities. The business calculation also checks recorded order activity before accepting a requested cancellation. Negative-quantity credit documents have separate handling and are not ordinary customer-purchase examples.
4. **Fulfilment can limit cancellation.** A standard whole-order cancellation rejects an order with active fulfilment. Standard line cancellation also protects quantities already committed to active fulfilment, with additional restrictions for some warehouse/depot processes. Advanced cancellation coordinates with fulfilment but does not guarantee every stop request will succeed.
5. **Reasons are controlled.** The quantity editors use active reasons designated for order-line cancellation. A default call-center reason is configurable, and changing the reason requires suitable permission. Standard review expects selected lines to have a reason. Comments can provide additional context.
6. **Some products or groups are excluded.** Configured item restrictions can prevent cancellation and instruct staff to consult the item information or a supervisor. No blanket eligibility rule for all products is inferred.
7. **Related charges are not independent purchases.** Linked fees, add-ons, protection products, and paired optical items have relationship-specific handling. Colorado and other configured state delivery-fee lines cannot simply be cancelled independently in the standard action; related fee adjustments are determined by the applicable merchandise rules.
8. **Review precedes standard submission.** Continue opens a review of selected lines. Confirm submits the cancellation; Abort closes the confirmation without submitting that action.
9. **Read the outcome, not only the success indicator.** Advanced success can mean a vendor request was accepted. Batch acknowledgement only means submission. An empty response can also be interpreted as success in some existing processing paths, so the success message is not an independent reconciliation of every external outcome.
10. **Availability can depend on order ownership.** Enabled migration settings can route eligible orders to the newer Order Platform. The detailed processing of that remote system is not established here.
11. **No fixed cancellation window is established.** Date filters help find orders; a configured age condition in Shop Card processing is a financial condition, not a universal cancellation deadline.

### A3. Dependencies And Related Systems

| System Or Team | Business Responsibility | Information Or Outcome Provided | Dependency Impact |
| --- | --- | --- | --- |
| Classic OMS and order operations | Present the order, evaluate changes, and record results | Order contents, outstanding quantities, holds, cancellation history, and status | Missing or outdated order information prevents a reliable decision. |
| Access administration and business configuration owners | Govern staff access, reasons, item exclusions, and feature availability | Permitted actions and valid business choices | Staff may be unable to proceed or see different available actions. |
| Warehouse, depot, and other fulfilment operations | Manage committed fulfilment and stop eligible work | Purchase-order/pickticket context and stop outcomes | A commitment can block standard cancellation; advanced coordination may be required. |
| Participating vendors and vendor operations | Receive cancellation requests and determine the fulfilment outcome | Request progress and eventual vendor decision | A submitted request may remain pending; unsupported vendors require manual contact. |
| CommerceHub or vendor email channel | Support manual vendor follow-up when the application channel is unavailable | External request or confirmation arranged by staff | Completion through these channels is outside the verified automated flow. |
| Batch-processing operations | Process submitted work and expose results for staff review | Per-work-item outcome through Batch Processing Results | Submission alone does not confirm that all work succeeded. |
| Order Platform | Process eligible orders when migration features are enabled | Cancellation result returned to Classic OMS | Availability and response quality can affect the outcome; remote business rules are not verified here. |
| Inventory and demand management | Adjust applicable available stock and fulfilment demand | Conditional inventory and demand updates | Visibility can lag or require support if follow-up processing fails. |
| Customer communications | Send eligible cancellation-requested or cancellation notices | Customer notification queued under applicable rules | Queuing does not prove receipt or delivery. |
| Payment, Shop Card, and financial operations | Evaluate applicable adjustments, refund preparation, and financial exceptions | Conditional financial work or a hold requiring review | Cancellation is not proof of settled funds or a fixed refund completion time. |

These are conceptual responsibilities, not a confirmed organizational ownership chart. Available features and integrations depend on the order, fulfilment arrangement, staff access, and deployed business settings.

### A4. End-To-End Process Flow

#### A4.1 Business Narrative

##### Standard Cancellation

1. Staff open the order or the relevant cancellation task and review its current contents and status.
2. The application loads candidate lines and checks cancellation access, item restrictions, and whether the order is current and available for change. Independent preparation checks can occur at the same time.
3. Staff select eligible outstanding lines, enter or auto-fill quantities, and choose a permitted reason. The screen applies relationship rules for associated products and charges.
4. Staff continue to a review of the selected lines. A restricted hold can prevent confirmation. Staff can abort this review without submitting the cancellation.
5. On confirmation, the application either processes the direct cancellation or submits work for batch processing. Routing depends on the submitted selection details; even several selected lines from one order can be routed to batch processing.
6. Direct processing rechecks current information and applicable restrictions, records eligible cancellation activities and reasons, updates order and financial information as applicable, and evaluates the resulting order status. Inventory and communication work may also be initiated.
7. Staff receive the returned business result. For batch work, they must consult Batch Processing Results rather than treat the acknowledgement as completion.

##### Advanced Cancellation Involving Fulfilment

1. Staff open Advanced Cancellation from the order context or the common task and identify the order and warehouse when searching.
2. The application displays the order with its fulfilment work, including applicable requested, shipped, and cancelled quantities. Distribution details may be loaded for relevant work.
3. Staff select items, adjust eligible quantities, and supply a reason. The screen performs relevant current-information and item-restriction checks. With no selected positive cancellation quantity, Save reports that there are no changes to save.
4. If direct fulfilment cancellation is applicable, the application coordinates the order and fulfilment changes and returns the resulting message. Different fulfilment systems can impose different restrictions.
5. For a supported vendor, the application records a pending cancellation request, checks whether an equivalent request has already been submitted, sends accepted work onward, and may queue a cancellation-requested notification.
6. For an unsupported vendor, the application directs staff to CommerceHub or email. That instruction does not demonstrate that the vendor has received or accepted a request.
7. Staff distinguish cancelled items from pending requests and manual follow-up. Related fulfilment work, including multiple-box shipments, may require additional coordination; a single initial success is not proof of every subsequent outcome.

**After an uncertain outcome:** the inspected application does not establish a universal automated recovery workflow. Reviewing current order, fulfilment, request, and batch information before resubmitting is a recommended operational safeguard, not a proven automatic action.

#### A4.2 Business Sequence Diagram

```mermaid
sequenceDiagram
    actor Staff as Authorized Staff
    participant OMS as Classic OMS
    participant Platform as Order Platform
    participant Fulfilment as Fulfilment Processing
    participant Vendor as Vendor Request Processing
    participant Batch as Batch Processing
    participant Notices as Customer Communications
    alt Standard cancellation
        Staff->>OMS: Open cancellation and review current order information
        OMS-->>Staff: Eligible lines, outstanding quantities, restrictions, and holds
        Staff->>OMS: Select quantities and reasons, then continue to review
        OMS-->>Staff: Review selected lines
        Staff->>OMS: Confirm cancellation
        OMS->>OMS: Recheck access, order version, and applicable restrictions
        alt Checks pass
            alt Selection is routed for batch processing
                OMS->>Batch: Submit selected cancellation work
                OMS-->>Staff: Submission acknowledged, review results separately
                Staff->>Batch: Review individual processing outcomes later
            else Direct cancellation
                alt Eligible platform-owned line cancellation
                    OMS->>Platform: Request line cancellation
                    Platform-->>OMS: Return platform response, detailed processing is outside this evidence
                else Classic OMS processing
                    OMS->>OMS: Check remaining quantities and fulfilment constraints
                    OMS->>OMS: Record applicable order changes
                end
                opt Cancellation notice is eligible
                    OMS->>Notices: Queue cancellation notice
                end
                OMS-->>Staff: Return cancellation result or failure details
            end
        else A check fails
            OMS-->>Staff: Explain why this request cannot proceed
        end
    else Advanced cancellation with fulfilment work
        Staff->>OMS: Open advanced cancellation and review order and fulfilment work
        OMS-->>Staff: Order items, fulfilment quantities, and applicable restrictions
        Staff->>OMS: Select eligible quantities, provide a reason, and save
        OMS->>OMS: Check current information and selected-item eligibility
        alt Changes are eligible
            alt Supported vendor request
                OMS->>OMS: Record pending request and check for an existing request
                alt Request was already submitted
                    OMS-->>Staff: Report that the request was already submitted
                else New request can be submitted
                    OMS->>Vendor: Queue cancellation request
                    opt Cancellation-requested notice is eligible
                        OMS->>Notices: Queue cancellation-requested notice
                    end
                    OMS-->>Staff: Cancellation requested, vendor outcome remains pending
                end
            else Vendor request is not supported
                alt Manual follow-up is required
                    OMS-->>Staff: Direct staff to CommerceHub or email the vendor
                else Direct fulfilment cancellation applies
                    OMS->>Fulfilment: Attempt applicable fulfilment stop
                    Fulfilment-->>OMS: Return outcome subject to system-specific restrictions
                    OMS->>OMS: Record applicable order and fulfilment results
                    OMS-->>Staff: Return cancellation result or failure details
                end
            end
        else No eligible changes or a check fails
            OMS-->>Staff: Report no changes or explain why cancellation cannot proceed
        end
    end
```

The diagram stops at evidenced business handoffs. It does not assert vendor acceptance, external fulfilment acknowledgement, email delivery, completed batch work, detailed Order Platform processing, or settled refunds.

### A5. Information Involved

#### A5.1 Information Needed And Returned

| Business Step | Information Needed | Information Returned | Business Use |
| --- | --- | --- | --- |
| Identify the order | Existing order reference and applicable warehouse; search context may include date or item criteria | Matching order and candidate cancellation lines | Locate the correct purchase. |
| Establish access and eligibility | Staff permissions, current order information, holds, and item restrictions | Available action or blocking message | Avoid unauthorized or invalid changes. |
| Choose quantities | Selected products and their outstanding quantities | Requested cancellation quantities and related-product implications | Distinguish partial from complete cancellation. |
| Explain the change | Permitted cancellation reason and optional customer-service comments | Reason displayed during review and retained with applicable activity | Support consistent handling and later investigation. |
| Coordinate fulfilment | Associated fulfilment work, vendor participation, prior cancellation requests, and quantities already shipped or cancelled | Direct-stop result, pending vendor request, or manual-contact instruction | Determine whether fulfilment can actually be stopped. |
| Submit batch work | Selected line-level cancellation work | Submission acknowledgement and later results for review | Separate accepted work from completed work. |
| Follow the outcome | Current order/fulfilment state and any relevant financial exception | Updated state, response message, request tracking, or required follow-up | Explain the outcome accurately to the customer. |

#### A5.2 Business Meaning And Transformations

- The application derives outstanding quantity from the ordered, previously cancelled, and shipped quantities. The quantity requested now is a new cancellation amount, not the cumulative quantity already cancelled.
- Advanced cancellation combines order-line information with its fulfilment work. Several fulfilment records can relate to one product line; the classic processing combines applicable quantities while keeping supported-vendor requests separate from immediate cancellation.
- Cancelling a parent product can affect associated fees or services. Selected child quantities may be cleared before processing so that relationship-specific handling controls them, rather than treating each selection as an independent cancellation.
- A partial cancellation can change the remaining business value without making the whole order Cancelled. Previously shipped quantities remain part of the order history.
- A successful supported-vendor request becomes pending cancellation work. It does not become an immediately cancelled order quantity solely because submission succeeded.
- Displayed success, recorded cancellation, queued notifications, and completed financial settlement are separate pieces of information. They should not be used interchangeably.

### A6. Error And Exception Scenarios

| ID | Business Situation | User Or Business Impact | Recovery Or Next Action | See |
| --- | --- | --- | --- | --- |
| E-01 | Staff lack cancellation permission or access to a restricted hold | The relevant action or confirmation is blocked. | Obtain assistance from an authorized role; the required approval hierarchy is not established. | A2 |
| E-02 | The order is locked or information is out of date | The current request cannot safely proceed. | The interface can present lock information and, in some circumstances, an unlock question. Reloading and coordinating with the current owner is recommended; not every conflict offers the same option. | A7 |
| E-03 | No candidate lines or no outstanding eligible quantity | The requested cancellation cannot be established from the available selection. | Verify the order and its latest shipment/cancellation history. A uniform no-results message across all screens is not established. | A5 |
| E-04 | Quantity exceeds what remains cancellable | The business processing rejects the quantity. | Correct the amount against current order and fulfilment information. | A2 |
| E-05 | Active fulfilment prevents standard cancellation | The standard action cannot safely stop the committed quantity. | Evaluate the advanced fulfilment workflow where appropriate; its availability is not a guarantee of success. | A4 |
| E-06 | Product/group restriction or independent state-fee cancellation | The relevant selection is not eligible. | Follow the displayed item guidance or consult a supervisor; do not infer an automatic override. | A2 |
| E-07 | A supported-vendor request has already been submitted | Another request can be rejected as already submitted. | Review the existing request rather than assume it failed because cancellation is not yet complete. | A7 |
| E-08 | The vendor does not support the application request channel | Cancellation is not completed automatically through this channel. | The UI explicitly directs staff to CommerceHub or email to the vendor. | A3 |
| E-09 | Batch submission is accepted but individual outcomes are not yet known | Some or all selected work may still be pending or may fail later. | Review Batch Processing Results. Batch-wide rollback and automatic retry guarantees are unconfirmed. | A4 |
| E-10 | A service failure or connection interruption occurs | The user may not know whether processing began or completed. Some inspected screen failure handlers only record the error. | No universal automatic retry or guaranteed visible recovery message was established. Check current business records before repeating the action; escalate an unresolved outcome. | A7 |
| E-11 | A financial condition prevents automatic Shop Card handling | The order can require a financial hold or review rather than automatic adjustment. | Financial operations should review the applicable payment and hold. Completion time and ownership procedures need confirmation. | A10 |
| E-12 | One part of coordinated fulfilment work succeeds and another fails | The overall result can require reconciliation across affected work. | Review item-level messages and current fulfilment status. A single global rollback across partners is not established. | A9 |
| E-13 | No valid changes were selected in Advanced Cancellation | Save reports that there are no positive-quantity changes to save. | Select eligible work and enter a valid quantity before saving. | A4 |

Recommended actions in this table are identified as guidance where they are not proven automated recovery behavior.

### A7. Duplicate Prevention And Consistency Controls

| Control | Business Behavior | Risk Addressed | See |
| --- | --- | --- | --- |
| Order lock and freshness checks | Check availability for change and whether the order has changed; direct processing rechecks before committing applicable work. | Conflicting edits and decisions based on stale information. | A2, E-02 |
| Remaining-quantity and active-state checks | Consider previous shipment/cancellation activity and current order or line state. | Cancelling more than remains available or repeating work on ineligible states. | A2, E-04 |
| Parent/child and related-fee rules | Coordinate linked products and charges rather than independently accepting every selected amount. | Inconsistent cancellation of dependent lines. | A5 |
| Existing vendor request validation | Reject a new supported-vendor submission when request validation identifies that the selected work was already submitted. | Duplicate pending vendor requests. | E-07 |
| Standard review and Abort | Require a review action before the standard confirmation event; Abort does not submit that action. | Accidental cancellation through this review path. | A4 |
| Local grouped updates | Save related order changes together within the applicable processing unit. | Inconsistent local order records. This does not prove all remote work is atomic. | A9 |
| General repeat-submission guarantee | No universal once-only protection, durable repeat-request safeguard, or safe automatic retry guarantee was established. | Residual risk after double submission, a lost response, or repeated batch submission. | E-09, E-10 |

A lock or a duplicate check in one vendor branch must not be presented as a guarantee that every repeated request is harmless.

### A8. Auditability And Business Tracking

| Business Event | What Is Tracked | Business Purpose | Availability Or Limitation |
| --- | --- | --- | --- |
| Order-line cancellation | Cancellation activity and quantity against the relevant order line | Explain remaining quantity and reconstruct the change | Activity persistence is present in the classic processing path. |
| Reason for cancellation | Reason, optional message, related order/line, and applicable cancellation activity | Support customer-service explanation, reporting, and investigation | Reasons can be associated with individual activity; completeness depends on the actual path and supplied information. |
| Staff attribution | Current user used for creation/modification attribution of reason records | Accountability for recorded changes | Retention duration, audit-report access, and treatment of shared accounts are not established. |
| Pending vendor request | Selected fulfilment work, requested quantity, reason, and request tracking | Distinguish outstanding requests and identify repeat submissions | Final vendor acknowledgement and completion tracking were not fully traced. |
| Batch submission | Cancellation work submitted for later processing | Reconcile individual results through Batch Processing Results | Complete worker history and result-retention policy were not verified. |
| Customer notice | Eligible request or cancellation notification queued for communication | Inform customers of the applicable stage | Delivery, receipt, and notification timing are unverified. |
| Processing failure | Application and processing error recording | Support operational diagnosis | Technical logging is not a substitute for a complete business completion history. |

### A9. Business State Transitions

| Starting State Or Situation | Trigger Or Decision | Resulting State | Business Consequence |
| --- | --- | --- | --- |
| Active order with outstanding eligible quantity | Successful standard whole-order cancellation | Remaining eligible quantities cancelled; order status evaluated | Stops the eligible outstanding purchase, subject to recorded processing outcome. |
| Active line with some quantity to retain | Successful partial cancellation | Some quantity cancelled; remaining quantity continues as applicable | The whole order is not necessarily Cancelled. |
| Active unshipped line with all remaining quantity selected | Successful full remaining-quantity cancellation | Line can become Cancelled | Other order lines may continue independently. |
| Line with shipment history | Cancellation of eligible unshipped remainder | Shipment history retained; final line/order status evaluated | Cancelling the remainder does not reverse a shipment. |
| Supported-vendor fulfilment work | Valid request accepted | Cancellation requested | Await vendor-controlled outcome; this is not final cancellation. |
| Selected batch work | Submission accepted | Awaiting batch outcome | Completion must be determined through result review. |
| Ineligible, locked, or stale selection | Validation fails | No successful cancellation established for that attempt | Resolve the blocking condition before proceeding. |
| Multiple related fulfilment requests | Different processing outcomes | Potentially incomplete coordinated outcome | Review each affected item/request; a shared remote rollback is not established. |

Some existing response paths interpret absent result details as success. Consequently this table describes intended recorded business transitions where processing establishes them; a success message by itself does not independently prove every state change occurred.

### A10. Payment Conditions And Related Business Rules

Cancellation and financial settlement are separate business events. The inspected flow updates applicable order and payment information and contains conditional financial adjustment/refund preparation, particularly for digital-wallet and Shop Card payments. It does not establish that funds are immediately returned when the screen reports success.

- Digital-wallet cancellation can prepare related financial adjustment work after a successful cancellation result.
- Selected-line cancellation includes conditional Shop Card adjustment handling. Whole-order staff cancellation follows different conditions from self-service or fraud-related processing; a uniform automatic Shop Card refund rule is not supported.
- Automatic handling depends on payment type, status, account information, and applicable branch. Some Shop Card arrangements or missing account information can lead to financial holds rather than automatic processing.
- For an older Shop Card payment, a configurable age condition can cause a balance check; a non-positive balance can lead to a hold. The configured threshold is not established here and must not be restated as a universal four-day rule or a cancellation eligibility deadline.
- Related delivery fees, protection products, and other linked charges follow their applicable relationship rules. The source does not support an unconditional promise that every fee is refunded whenever any one item is cancelled.
- A pending vendor request or accepted batch submission is not evidence that a refund has been approved, initiated, or settled for every selected quantity.

Customer refund timing, general card authorization-release policy, settlement service levels, and the exact customer explanation for financial holds require confirmation from payment and business owners.

## Part B - Acceptance Criteria And Scenario Coverage

The following scenarios are **reverse-engineered current behavior**, not formally approved acceptance criteria. They have not been executed. "Source-supported" means the relevant behavior is visible in the reviewed application source; it does not mean a live outcome was verified. Proposed safeguards are explicitly labeled for business approval.

### AC-01: Authorized Access And Restricted Holds

#### Acceptance Criteria - AC-01

**Basis:** Observed behavior in standard initialization and confirmation.

**Given** staff attempt standard cancellation on an existing order

**When** cancellation permission is absent or the review identifies a hold that staff cannot access

**Then** the relevant screen or confirmation prevents proceeding through that path.

#### Scenario Coverage - AC-01

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Permission absent | Staff lack standard cancellation access | The screen initializes | A no-access response blocks entry. | Source-supported |
| Restricted hold | A selected order has an inaccessible hold | Standard review evaluates access | Confirmation is blocked. | Source-supported |
| Every entry route enforces identical checks | Alternative entry routes exist | Access is assessed | Consistent enforcement across every route requires confirmation. | Needs confirmation |

#### Applies From Part A - AC-01

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Permission and holds | Defines the observed gate and its limits | A2, A6 E-01 |

### AC-02: Full And Partial Quantity Cancellation

#### Acceptance Criteria - AC-02

**Basis:** Observed classic business processing.

**Given** an active purchase with eligible outstanding quantity

**When** staff submit a cancellation quantity

**Then** the quantity is checked against current available quantity and applicable fulfilment obligations before cancellation is recorded.

#### Scenario Coverage - AC-02

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Partial cancellation | Four units ordered, one shipped, none previously cancelled, and no blocking fulfilment | One remaining unit is cancelled successfully | Shipment history remains and two units remain uncancelled/unshipped. | Source-supported illustrative arithmetic |
| Quantity too high | Three units remain available | Four units are requested for cancellation | The quantity is rejected. | Source-supported |
| Fully cancelled line | An eligible active unshipped line has all remaining quantity selected | Processing succeeds | The line can become Cancelled; other lines are evaluated separately. | Source-supported |

#### Applies From Part A - AC-02

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Quantity and lifecycle | Defines available quantity and resulting state | A2, A5, A9 |

### AC-03: Reasons, Review, And Abort

#### Acceptance Criteria - AC-03

**Basis:** Observed standard client workflow.

**Given** eligible lines are selected for standard cancellation

**When** staff supply permitted reasons and continue

**Then** the application presents the selected-line review, and cancellation is submitted only if staff confirm that action.

#### Scenario Coverage - AC-03

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Reason choices | The quantity editor is opened | Reasons are loaded | Active cancellation reasons and applicable default/change permissions are used. | Source-supported |
| Abort | The standard confirmation is displayed | Staff select Abort | The confirmation closes without submitting its cancellation event. | Source-supported |
| No advanced changes | No positive-quantity cancellation change is prepared | Staff save in Advanced Cancellation | The screen reports no changes to save. | Source-supported |

#### Applies From Part A - AC-03

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Review and reason controls | Separates selection, review, and submission | A2, A4, A8 |

### AC-04: Existing Fulfilment Commitments

#### Acceptance Criteria - AC-04

**Basis:** Observed classic whole-order and selected-line processing.

**Given** the order has active fulfilment commitments

**When** staff attempt standard cancellation

**Then** the application applies fulfilment restrictions rather than assume all outstanding quantities can be cancelled directly.

#### Scenario Coverage - AC-04

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Whole-order block | The order has an active fulfilment request | Standard whole-order cancellation is processed | Cancellation is rejected through that path. | Source-supported |
| Committed quantity | A line quantity remains allocated to active fulfilment | Standard line cancellation would infringe that commitment | The relevant quantity is blocked. | Source-supported |
| Advanced stop attempt | Eligible associated fulfilment work exists | Advanced cancellation is submitted | The result depends on the fulfilment processor or vendor route; success is not unconditional. | Source-supported boundary; external completion unverified |

#### Applies From Part A - AC-04

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Fulfilment coordination | Distinguishes standard protection from advanced work | A2, A3, A4, A6 E-05 |

### AC-05: Restricted Items And Related Charges

#### Acceptance Criteria - AC-05

**Basis:** Observed item-exclusion and related-product processing.

**Given** selected products are restricted or have associated fees, services, or paired items

**When** cancellation is evaluated

**Then** restrictions and relationships govern the action rather than treating all selected lines independently.

#### Scenario Coverage - AC-05

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Excluded product group | The order contains a configured cancellation exclusion | Standard eligibility is checked | Cancellation is blocked with item/supervisor guidance. | Source-supported |
| Independent delivery fee | A configured state delivery-fee line is targeted independently | Standard direct cancellation checks it | The independent cancellation is rejected. | Source-supported |
| Related protection or paired products | A selected product has governed child or paired lines | The cancellation proceeds | Related handling is applied; exact outcome depends on the product relationship. | Source-supported; complete product policy needs confirmation |

#### Applies From Part A - AC-05

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Eligibility and transformations | Defines related-line handling without a blanket refund promise | A2, A5, A10 |

### AC-06: Supported Vendor Cancellation Request

#### Acceptance Criteria - AC-06

**Basis:** Observed supported-vendor branch and advanced-screen messaging.

**Given** selected fulfilment work belongs to a vendor supported by the request channel

**When** a valid new cancellation request is accepted

**Then** the application records and sends pending cancellation work and reports request submission, not final vendor cancellation.

#### Scenario Coverage - AC-06

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| New request | Supported vendor and valid unsubmitted work | Submission succeeds | A cancellation-requested outcome is returned. | Source-supported |
| Eligible notice | A valid request and applicable communication eligibility | Request work is accepted | A request notification may be queued; delivery is not established. | Source-supported |
| Vendor final decision | A request is pending | A vendor later acts | Timing, acceptance, and the complete follow-up lifecycle require confirmation. | Needs confirmation |

#### Applies From Part A - AC-06

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Pending state | Keeps request acceptance separate from completion and payment | A1, A4, A8, A9, A10 |

### AC-07: Vendor Requiring Manual Follow-Up

#### Acceptance Criteria - AC-07

**Basis:** Observed advanced-screen outcome messaging.

**Given** the vendor does not support the available cancellation-request channel

**When** staff attempt the relevant advanced action

**Then** the screen directs staff to CommerceHub or email rather than establish automated vendor cancellation.

#### Scenario Coverage - AC-07

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Unsupported vendor | Automated vendor request is unavailable | Results are presented | Manual vendor-contact guidance is shown. | Source-supported |
| Mixed selection | Supported vendor, unsupported vendor, and directly cancellable work are represented | The advanced result is returned | Messaging distinguishes submission, manual follow-up, and direct cancellation as applicable. | Source-supported UI behavior; external outcomes unverified |

#### Applies From Part A - AC-07

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Manual handoff | Defines the explicit alternative and its limits | A3, A4, A6 E-08 |

### AC-08: Batch Submission And Result Review

#### Acceptance Criteria - AC-08

**Basis:** Observed batch-submission branch.

**Given** the selection is routed to batch processing

**When** submission returns normally

**Then** the application reports submission and directs staff to Batch Processing Results, without establishing final cancellation of all selected lines.

#### Scenario Coverage - AC-08

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Batch acknowledgement | Eligible work is submitted | The submission completes | The message tells staff to verify results later. | Source-supported |
| Several lines on one order | The submitted order-reference list contains repeated entries for selected lines | Routing evaluates the list | The request can follow batch processing despite one distinct order. | Source-supported |
| Worker failure or repeat | Work has been submitted | A worker fails or submission is repeated | Detailed recovery, duplicate protection, and final outcomes require confirmation. | Needs confirmation |

#### Applies From Part A - AC-08

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Submission status | Defines later review and incomplete guarantees | A1, A4, A6 E-09, A7 |

### AC-09: Stale Information And Repeat Requests

#### Acceptance Criteria - AC-09

**Basis:** Observed current-information checks and vendor-request validation.

**Given** the order has changed, is unavailable for editing, or has a prior supported-vendor request

**When** staff attempt another action

**Then** the applicable check can prevent that action without implying that all forms of repeat submission are harmless.

#### Scenario Coverage - AC-09

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Stale order | Order information changed since it was loaded | Freshness checks run | The action is blocked or prompts conflict handling. | Source-supported |
| Existing vendor request | Validation finds no valid new request for the selected work | Submission is evaluated | An already-submitted message is returned. | Source-supported |
| Lost response and retry | Processing outcome is uncertain | Staff consider submitting again | Review-before-retry is recommended; a general once-only guarantee is not established. | Proposed operational safeguard; approval needed |

#### Applies From Part A - AC-09

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Consistency and duplicate controls | Separates observed checks from residual risks | A6 E-02, E-07, E-10; A7 |

### AC-10: Conditional Financial Handling

#### Acceptance Criteria - AC-10

**Basis:** Observed tender-specific processing, with external financial outcomes unverified.

**Given** cancellation succeeds and the order has payment requiring financial handling

**When** the relevant tender and eligibility conditions are evaluated

**Then** applicable adjustment work or financial exception handling can follow; immediate settled refund is not guaranteed.

#### Scenario Coverage - AC-10

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Digital-wallet payment | The applicable cancellation succeeds | Digital-wallet conditions are met | Related financial adjustment preparation can run. | Source-supported; settlement unverified |
| Shop Card exception | Applicable account information is missing or an age/balance condition fails | Automatic financial handling is evaluated | A financial hold/review can result rather than automatic adjustment. | Source-supported conditional behavior |
| Vendor request only | Vendor cancellation is pending | Staff explain the outcome | Request acceptance alone must not be represented as refund completion. | Evidence limitation; proposed communication criterion |

#### Applies From Part A - AC-10

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Financial rules | Preserves branch-specific conditions and unknown timing | A10, A6 E-11 |

### AC-11: Uncertain Or Failed Outcomes

#### Acceptance Criteria - AC-11

**Basis:** Observed result handling plus an explicitly proposed operational safeguard.

**Given** cancellation processing fails or returns insufficient information

**When** staff assess the result

**Then** explicit failure details are used where supplied, and uncertain outcomes require confirmation rather than an assumed safe repeat.

#### Scenario Coverage - AC-11

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Business failure | Processing returns a failure message | The screen handles that result | The relevant message is presented in the inspected result path. | Source-supported |
| Missing response details | Some existing processing paths return no result details | Legacy result handling evaluates them | Success can be inferred without independent completion proof. | Source-supported limitation |
| Interrupted connection | Staff do not receive a definitive outcome | Recovery is needed | Check current records and escalate before repeating work. | Proposed operational safeguard; approval needed |

#### Applies From Part A - AC-11

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Outcome uncertainty | Defines error visibility and reconciliation limits | A2, A6 E-10, E-12; A7, A9 |

### AC-12: Cancellation History And Notifications

#### Acceptance Criteria - AC-12

**Basis:** Observed classic persistence and conditional communication behavior.

**Given** a cancellation is processed with a reason

**When** applicable order changes are saved

**Then** cancellation activity and related reasons can be retained with staff attribution, and eligible communication can be queued separately.

#### Scenario Coverage - AC-12

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Recorded reason | The relevant reason information is supplied | Classic cancellation is persisted | Reason and order/line relationship are retained, with applicable user attribution. | Source-supported |
| Eligible cancellation email | Communication rules permit the relevant notice | Cancellation processing queues it | Notification work is created; customer receipt remains unverified. | Source-supported |
| Retention and reporting | Historical cancellation information exists | Business users need reporting | Retention, reporting access, and cross-system completeness require confirmation. | Needs confirmation |

#### Applies From Part A - AC-12

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Audit and communication | Distinguishes recorded activity from notification delivery | A3, A8 |

## Appendix 1 - Additional Business Information

### Information Reference

| Business Step | Information Supplied | Information Received | Notes |
| --- | --- | --- | --- |
| Find order | Order reference, warehouse, and applicable search criteria | Order and candidate lines | No universal cancellation age rule is established by search dates. |
| Establish eligibility | Staff access, current information, holds, product restrictions | Allowed action or blocking explanation | Checks differ by entry path and business operation. |
| Prepare cancellation | Product selections, new cancellation quantities, reason, optional comments | Review of intended changes | New quantity is distinct from historical cancelled quantity. |
| Stop or request fulfilment | Relevant fulfilment work and vendor participation | Direct result, pending request, or manual-contact instruction | Request acceptance is not a vendor completion guarantee. |
| Process batch work | Line-level work submitted for later processing | Acknowledgement and results for subsequent review | Acknowledgement is not final cancellation. |
| Review business history | Order/line and applicable request or batch context | Recorded activity, reasons, messages, and status | Audit retention and unified reporting need confirmation. |
| Review payment consequence | Applicable tender and financial condition | Adjustment preparation or a hold/review | No fixed settlement promise is established. |

### Open Questions And Evidence Limitations

1. **Approved policy:** Confirm who may authorize cancellation, which cases need supervisor approval, customer identity-verification requirements, and whether an official cancellation deadline exists. The reviewed implementation does not establish a single universal policy.
2. **Live settings:** Staff permissions, default reasons, item exclusions, payment age thresholds, and Order Platform availability were not checked in a running environment.
3. **Screen consistency:** Legacy standalone and client-based cancellation screens coexist. Complete equivalence of their checks, messages, and recovery behavior is not established. A React cancellation experience was not established.
4. **Search eligibility:** Exact data-store search rules were not fully verified. Empty search results should not be interpreted as proof of successful prior cancellation.
5. **Vendor lifecycle:** Confirm vendor response handling, rejection outcomes, follow-up ownership, promised response times, and how staff distinguish pending from confirmed cancellation. Manual CommerceHub/email completion is outside the traced automation.
6. **Fulfilment variants:** Detailed warehouse/depot-specific physical-stop behavior and complete multiple-box coordination were not verified. Cross-partner all-or-nothing processing must not be assumed.
7. **Batch operations:** Worker execution, repeat protection, failed-work recovery, final-result detail, and retention were not fully traced. The application explicitly requires result review.
8. **Payment outcomes:** Confirm refund/authorization-release rules by tender and cancellation path, financial-hold ownership, settlement timing, and how customers should be informed. Ordinary whole-order staff cancellation must not inherit assumptions from self-service or fraud branches.
9. **Uncertain success:** Some existing paths treat absent result details as success, and vendor-request success may remain pending. A stronger business completion check would need agreement; it is not asserted as existing behavior.
10. **Retries and recovery:** Define operating guidance for interrupted connections and partial outcomes. No general safe-repeat or once-only guarantee was established.
11. **Audit and notices:** Confirm retention periods, business reporting access, notification contents, and delivery assurance. Queued work is not evidence of delivery.
12. **Evidence boundary:** Analysis used available source only. No binaries or assemblies were read; no projects were built; no packages were restored; no applications, tests, live services, databases, or queues were executed or contacted. All acceptance scenarios remain unexecuted and require business review before formal adoption.
