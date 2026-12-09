# Create A Credit Order - Business Overview

Classic OMS | Customer-service credits linked to an original order

**Feature:** Enable an authorized operator to prepare, review, and create a credit
against an existing order while retaining its item, payment, note, and return relationships.

**Audience:** Business analysts and product owners

**Reference Basis:** The archived technical reports *Classic OMS Credit and Linked
Order Flow* and *Classic OMS and SkyNet Endpoint Flows*, particularly their UI
sequence, business rules, linked-order creation, payment, and error-handling sections.
The current credit setup and access-check source was also consulted. The current
standard technical-flow report was unavailable; the archived reports are supporting
analysis, not confirmation of deployed behavior. This overview was prepared by
source-only inspection on 27 October 2026. No binary analysis, builds, application
execution, tests, or live-system access were performed.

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
  - AC-01: Start An Eligible Credit
  - AC-02: Select Items And Reasons
  - AC-03: Review Amounts And Allocate Payments
  - AC-04: Create The Linked Credit
  - AC-05: Handle An Order Platform Original
  - AC-06: Create A Credit From An Archived Order
  - AC-07: Apply A Hold
  - AC-08: Cancel Or Resolve An Uncertain Outcome
- Appendix 1 - Additional Business Information

## Part A - Common Reference

Shared business facts are stated once here. Part B refers to the applicable
sections instead of repeating them.

### A1. Purpose And Scope

The capability lets an authorized customer-service operator issue a credit in the
context of an existing order. It brings together the original purchase, previous
credit and recharge activity, the items being credited, payment allocations, and
supporting notes so the operator can review the adjustment before creating it.

The user-facing credit wizard and the underlying linked-order creation are two
parts of the same journey, not two independent business requests. The resulting
credit has its own order number and remains related to the original order. Where
a return is supplied, the credit also records the relevant return relationship.

This overview covers the credit journey, including archived originals and
conditional Order Platform processing. Other uses of linked-order processing,
such as exchanges, recharges, and ordinary new purchases, are outside this scope.
It does not establish eligibility for a particular partner or sales channel.

Creating the credit does **not** by itself establish that the member has received
funds, settlement has completed, or a confirmation email has been delivered.

#### Who Uses It

| User, Application, Or Feature | Business Need | How It Uses The Capability |
| --- | --- | --- |
| Authorized customer-service operator | Correct or credit an existing purchase | Starts from order details, order history, or a linked-order/return context and completes the wizard. |
| Authorized approving operator or manager | Control exceptions to standard credit limits | Uses permission-based adjustments and override controls where applicable. |
| Classic OMS order and return features | Keep related transactions understandable | Retain original-order, credit, item, note, and return associations. |
| Financial processing | Carry the created credit into subsequent financial handling | Receives eligible follow-on work; final refund and settlement outcomes are outside the creation confirmation. |

The member is the beneficiary of the credit. The examined journey does not show
the member directly operating this wizard.

### A2. Scenario Types And Business Rules

| Scenario | Meaning | Eligibility Or Condition | Business Outcome | See |
| --- | --- | --- | --- | --- |
| Credit an existing order | Prepare a credit from a selected original purchase | Operator permission and original-order eligibility checks | A working credit linked to the original | A4.1 |
| Credit in a return context | Use an existing return as supporting context | Return details are supplied and usable | Credited items remain associated with the return | A5 |
| Credit an archived order | Use an older original retained in archive storage | The original is available through the archive journey | Separate archive-aware creation processing | A4.1, A7 |
| Credit an Order Platform original | Handle an original outside the Classic order store | Integration is enabled and the specific missing-original condition is encountered | Conditional handoff to Order Platform creation | A3, A6 |
| Hold a credit | Create the credit with a selected hold | A permitted hold is selected | Some normal follow-on processing is deferred | A9, A10 |

#### Business Rule Summary

- The operator needs permission to create credits. Price changes, additional
  non-original items, tender changes, and exceptional amount adjustments have
  separate permission controls; access to the wizard is not blanket approval.
- The original order must exist. Cancelled orders, existing credit orders, and
  special two-percent re-ring originals are rejected by the credit eligibility check.
- For a nonarchived original, a current-information check and editing lock help
  prevent work against an out-of-date or concurrently controlled order.
- Original item shipment history matters to credit eligibility. Return-based
  quantities take account of shipped, recharged, and already returned quantities;
  permitted return types depend on business configuration.
- Item-entry reasons are limited to active reasons approved for credit use.
  Increasing a unit price beyond the original requires the relevant permission.
- The examined browser journey excludes retail-delivery-fee lines from the
  original-item selection. This does not establish a universal policy covering
  every way a credit could be submitted.
- Original amounts, prior allocations, coupons, tender policy, and warehouse
  rules constrain payment allocation. The detailed distinctions are in A10.
- The final saved credit retains its original-order relationships and recalculated
  amounts. A success message requires a returned new order number.

### A3. Dependencies And Related Systems

| System Or Team | Business Responsibility | Information Or Outcome Provided | Dependency Impact |
| --- | --- | --- | --- |
| Classic OMS | Operator journey and order management | Original purchase, linked activity, credit creation and tracking | Missing information or save failures can prevent completion. |
| Order Platform | Orders and related information managed outside Classic OMS | Conditional original-order retrieval and credit creation | Availability and enablement determine whether that processing path can succeed. |
| Item and reference-data services | Authoritative item and policy information | Descriptions, prices, tax context, reason codes, tender and hold choices | Missing or unusable data can block a selection or review. |
| Membership services | Member information used during review and payment checks | Member details, expiry-related information and validation results | Failure can interrupt review or leave checks unresolved. |
| Payment-entry and wallet services | Payment details and stored-value checks | Secure payment-entry sessions and wallet information where required | Payment entry or validation may fail independently of order creation. |
| Return management | Return context and credit associations | Return items, quantities, and credited-return activity | Return-related credits require usable corresponding information. |
| Order-number allocation | Identify a newly created transaction | New order number, with a Classic allocation fallback in the examined path | Failure to allocate or return a number can prevent confirmation. |
| Financial, communication and specialist downstream processing | Act on eligible created-credit events | Subsequent financial work, conditional email, and product-specific actions | Creation confirmation does not prove these activities completed. |

Integration enablement, warehouse policy, operator privileges, and payment-provider
selection affect which branches are available. Their live settings were not checked.
Order Platform handling is a conditional route, not a universal backup for any failure.

### A4. End-To-End Process Flow

#### A4.1 Business Narrative

1. **Start from the original transaction.** The operator chooses to create a
   credit from an order-related view, optionally with a return as context.
2. **Check access and eligibility.** The system checks permission and the original
   order. For nonarchived orders it also checks that the information is current
   and attempts to obtain editing control. A denial or conflict must be resolved
   before the normal journey can continue.
3. **Prepare the credit.** The credit wizard opens for the selected order. It
   loads the original and related activity, prepares working credit information,
   and brings in return context when supplied. These working changes are not
   yet a saved credit.
4. **Select or adjust items.** The operator selects original lines or permitted
   customer-service items, enters quantities and reasons, and adds supporting
   notes. Item and reason lookups occur as needed, not necessarily on every visit.
5. **Review totals.** The operator reviews credit amounts and any permitted
   adjustments before proceeding to payment allocation.
6. **Allocate payments.** In View/Add Payment Information, the operator allocates
   the credit across eligible tenders. New payment entry, coupon notes, membership
   checks, and wallet checks occur when the selected tender requires them.
7. **Review the completed request.** The final review shows the assembled item,
   member, payment and related information. The operator can select a permitted
   hold. Reaching this screen is not evidence that the credit has been saved.
8. **Create the linked credit.** On final submission, the system saves the linked
   credit, notes and applicable return activity. An archived original uses its
   archive-aware path. For a nonarchived original missing from Classic storage,
   a narrowly defined condition can direct creation to Order Platform when enabled.
9. **Return the result.** A new order number produces the creation confirmation.
   A missing number or submission error produces a failure indication; in some
   failure cases an order may nevertheless already exist. Verify the outcome
   before retrying an uncertain submission.
10. **Continue follow-on processing.** Eligible non-held credits proceed to later
    financial processing. Notifications and product-specific actions depend on
    their own rules. A hold does not suspend every possible downstream action.

The operator can cancel an incomplete wizard. Confirmed cancellation closes the
window and requests release of editing control; it is not a cancellation of an
already created credit. Successful release is not established by the window closing.

#### A4.2 Business Sequence Diagram

```mermaid
sequenceDiagram
  actor Operator
  participant Wizard as Credit wizard
  participant OMS as Classic order processing
  participant Support as Supporting business services
    participant Platform as Order Platform
  participant Finance as Financial processing

  Operator->>Wizard: Start a credit for an original order
  Wizard->>OMS: Check permission and original-order eligibility
  OMS->>OMS: Retrieve original and linked-order context
  Note over OMS,Platform: Original-order reads may include Order Platform when enabled
  opt Eligible nonarchived original
    OMS->>OMS: Check current information and obtain editing control
  end
  OMS-->>Wizard: Eligibility and editing-check result

  alt Permission, eligibility or editing checks fail
    Wizard-->>Operator: Explain the denial or conflict
  else Checks permit the credit journey
    Wizard->>OMS: Prepare working credit and optional return context
    OMS-->>Wizard: Original information and unsaved credit
    Wizard-->>Operator: Display credit item selection
    Operator->>Wizard: Select items, quantities, reasons and notes
    opt Additional item or reason information is needed
      Wizard->>Support: Obtain permitted item and reason information
      Support-->>Wizard: Details or lookup failure
    end
    Operator->>Wizard: Review totals and allocate eligible payments
    opt Member, wallet or new-payment information is needed
      Wizard->>Support: Request information or payment checks
      Support-->>Wizard: Details, validation result or service failure
    end
    Note over Operator,Wizard: Resolve required information and validation issues before final submission

    alt Operator abandons the incomplete credit
      Operator->>Wizard: Confirm cancellation
      Wizard->>OMS: Request release of editing control
      Wizard-->>Operator: Close without a creation confirmation
      Note over Wizard,OMS: Closing does not confirm that editing control was released
    else Operator completes review and submits
      Operator->>Wizard: Review items, payments and hold selection
      Operator->>Wizard: Create the credit
      Wizard->>OMS: Submit credit, notes and applicable return information

      alt Original is archived
        OMS->>OMS: Attempt archive-aware linked-credit creation
        Note over OMS,Platform: No equivalent platform fallback is established for this path
      else Original uses the standard creation path
        OMS->>OMS: Attempt Classic linked-credit creation first
        opt Specific missing-original failure and integration enabled
          OMS->>Platform: Request credit creation using the original submission
          Platform-->>OMS: Created credit details or failure
        end
            end

      opt Classic creation reaches the normal financial handoff without a hold
        OMS->>Finance: Request subsequent financial processing
      end
      Note over OMS,Finance: A request can precede final save completion and is not settlement confirmation
      OMS->>OMS: Attempt editing-control cleanup after submission

      alt New credit number returns without a reported error
        OMS-->>Wizard: New credit order number
        Wizard-->>Operator: Confirm credit creation
        Note over Operator,Finance: Refund settlement and notification delivery remain separate outcomes
      else Error, missing number or interrupted response
        OMS-->>Wizard: Error or incomplete result if a response is available
        Wizard-->>Operator: Show failure or an uncertain outcome
        Note over Operator,OMS: Verify whether the credit exists before resubmitting
      end
        end
    end
```

The operator is the authorized customer-service user. Supporting business services
represent conditional item, reason, member and payment lookups; not every request
uses every service. The diagram summarizes business handoffs rather than individual
service calls. It does not claim that every validation failure is handled uniformly.

Classic creation is attempted before the narrowly defined Order Platform fallback.
Unrelated failures do not qualify for that fallback, and the platform's internal
financial processing is not established here. The financial handoff shown belongs
to the examined Classic creation path and occurs before the creation result reaches
the operator; it need not complete, or be reversed automatically after a later error.
Holds suppress that normal handoff, not every possible downstream action. A cleanup
failure can also cause an error after a credit was saved, so an error is not proof
that no credit exists.

### A5. Information Involved

#### A5.1 Information Needed And Returned

| Business Step | Information Needed | Information Returned | Business Use |
| --- | --- | --- | --- |
| Start and eligibility | Selected original order and operator identity/permissions | Original context, permission result and editing-conflict information | Decide whether credit preparation may proceed. |
| Return-based setup | Associated return, where applicable | Return items, quantities and original associations | Keep the credit connected to the return. |
| Item selection | Item, warehouse, quantities, reasons and prior activity | Eligible item details, price/tax context and credit working amounts | Prepare an explainable adjustment. |
| Totals and payment | Proposed amounts and selected tenders | Reviewed totals and permitted allocations | Align the requested credit with payment rules. |
| Member and wallet checks | Relevant membership and wallet information | Member details and validation warnings | Support tender-specific decisions. |
| Final submission | Reviewed credit, original relationship, notes, return context and any hold | New credit order number on success | Identify and track the created credit. |

#### A5.2 Business Meaning And Transformations

Original information is reused to prepare a new linked credit; the original
purchase is not simply replaced. Previous credits, recharges, returns, and tender
allocations supply context for the proposed amounts. The system recalculates
credit totals and associates new notes and return activity with the created record.

The user-visible result identifies the new credit. It is not a settlement receipt
or evidence that the member's bank or wallet has completed the refund.

### A6. Error And Exception Scenarios

| ID | Business Situation | User Or Business Impact | Recovery Or Next Action | See |
| --- | --- | --- | --- | --- |
| E-01 | Operator lacks access, or the original is ineligible | Normal credit preparation cannot proceed. | Resolve permission or choose an eligible original; do not assume an override is available. | A2 |
| E-02 | Original information changed or another operator controls editing | Work cannot safely proceed against the selected version. | Resolve the conflict and reload current information before continuing. | A7 |
| E-03 | Required item, return or member information is missing or unavailable | Selection or review can fail; a friendly not-found explanation is not guaranteed. | Confirm the underlying information and dependency availability. Exact recovery varies. | A3, A5 |
| E-04 | Payment-entry or validation service fails | A required payment step may not complete. | Resolve the payment issue; payment failure is distinct from a saved-credit outcome. | A10 |
| E-05 | Original is not available in Classic storage | Credit creation may use the conditional Order Platform path. | That route requires integration enablement and the specific supported condition; other failures are not automatically rerouted. | A3, A4 |
| E-06 | Submission times out, returns no new number, or loses the result | The operator may see failure without knowing whether creation completed. | Recommended operational action: search for the resulting credit and reconcile its outcome before resubmitting. | A7 |
| E-07 | Editing-control cleanup fails after a save | A credit may exist even though the operator receives an error. | Verify creation separately from cleanup before another submission. | A7 |
| E-08 | Later financial work or email has not completed | A created credit may not yet be settled or communicated. | Check the relevant downstream process; do not use the creation popup as proof of completion. | A9, A10 |

The recommended verification steps are operational guidance, not a claim that the
wizard automatically performs reconciliation or guarantees a safe retry.

### A7. Duplicate Prevention And Consistency Controls

| Control | Business Behavior | Risk Addressed | See |
| --- | --- | --- | --- |
| Current-information and editing checks | Nonarchived original orders are checked before credit preparation. | Concurrent or stale editing | A2 |
| Original and item relationships | The created credit refers back to the original and credited lines. | Untraceable or invalid adjustments | A5 |
| Prior activity and amount controls | Previous credits, recharges, returns and allocations inform proposed amounts. | Inconsistent quantity or financial allocation | A2, A10 |
| Submission duplicate protection | No guaranteed duplicate-submission protection was established in the reviewed journey. | Repeating a submission after an uncertain result | A6 |

An editing lock is not proof that repeated final submissions cannot create
duplicates. Archived originals do not use the same initial editing lock. A retry
or fallback also does not, by itself, guarantee duplicate prevention.

### A8. Auditability And Business Tracking

| Business Event | What Is Tracked | Business Purpose | Availability Or Limitation |
| --- | --- | --- | --- |
| Linked credit creation | New order number and original-order relationships | Find and explain the adjustment | Confirmation depends on a returned number; an error does not conclusively establish that nothing was saved. |
| Notes saved with the credit | Operator-entered context and related note information | Explain the reason and supporting context | Notes staged in the wizard are not equivalent to saved notes. |
| Credit associated with a return | Related return and credited-line activity | Trace return-to-credit handling | Applies when return information is supplied. |
| Processing and communication requests | Follow-on financial or notification intent | Support operational follow-up | A queued request is not proof of settlement or delivery. |

The available evidence does not establish a complete business audit report,
retention period, access policy, or that every change has an immutable history.

### A9. Business State Transitions

These are observable business stages, not a confirmed catalogue of official
order-status labels or permitted lifecycle transitions.

| Starting State Or Situation | Trigger Or Decision | Resulting State | Business Consequence |
| --- | --- | --- | --- |
| Original selected | Access and eligibility checks pass | Credit under preparation | Operator can assemble the adjustment. |
| Credit under preparation | Operator reaches final review | Ready for submission | Still not a saved credit. |
| Credit under preparation | Operator confirms cancellation | Wizard closed | Editing-control release is requested; no create confirmation is produced by cancellation. |
| Submitted credit | Save succeeds and a new number is returned | Created linked credit | New transaction can be identified. |
| Created credit with a hold | Hold applies | Held credit | Normal fulfillment-related financial progression is suppressed on the examined path; some other actions may still occur. |
| Created eligible credit without a hold | Follow-on work is requested | Awaiting subsequent financial handling | Not evidence of a completed member refund. |
| Submitted credit | Timeout, error or missing result | Uncertain outcome | Check for an existing credit before repeating the request. |

### A10. Payment Conditions And Related Business Rules

- Credit allocation follows eligible tenders and warehouse-specific policy.
  Payment changes and certain exceptional changes require separate permissions.
- Coupon credits are constrained by the original coupon amount. Other tender
  allocations can also be limited by original amounts and existing allocations.
  The deferred-payment tender has its own remaining-original-amount check.
- Coupon-related notes can be prepared where required by the selected payment.
  Secure new-payment entry is conditional, not a required step for every credit.
- Membership and wallet stored-value limits are separate checks. The archived
  analysis identifies inconsistent behavior when a wallet balance cannot be
  obtained; a passing result must not be presented as a verified fail-safe guarantee.
- A hold suppresses normal follow-on financial work in the examined creation
  branch, but does not stop every action. Some tender-specific and product-service
  work can still be requested; exact downstream effects require confirmation.
- Immediate real-time credit refund is disabled in the source behavior described
  by the technical report. Credit creation and later refund settlement must remain
  separate business milestones.
- Email eligibility depends on recipient, tender, reason, item and communication
  rules. An email is not guaranteed for every credit, and a request is not delivery.

## Part B - Acceptance Criteria And Scenario Coverage

The following criteria summarize reverse-engineered behavior from the available
source and archived technical analysis. They are **not** formally approved business
requirements, executed test results, or confirmation of live configuration.

### AC-01: Start An Eligible Credit

#### AC-01 Acceptance Criteria

**Basis:** Observed implementation behavior, not runtime-tested.

**Given** an operator selects an original order,

**When** credit creation is requested,

**Then** permission, original-order eligibility and applicable editing checks
determine whether the normal wizard journey can proceed.

#### AC-01 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Eligible original | Authorized operator and eligible original | Start the credit | Prepare the working credit. | Source-supported |
| Ineligible original | Cancelled original, existing credit, or excluded re-ring original | Start the credit | Report an eligibility problem. | Archived analysis; eligibility source identified |
| Editing conflict | Nonarchived original has a version or editing conflict | Access is checked | Report the conflict rather than continue the normal launch. | Archived analysis; access delegation verified |

#### AC-01 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Permission and eligibility | Gate the operator journey | A2 |
| Editing consistency | Distinguish current orders from archive handling | A7 |

### AC-02: Select Items And Reasons

#### AC-02 Acceptance Criteria

**Basis:** Behavior recorded in the archived technical analysis.

**Given** a working credit with original and optional return context,

**When** the operator selects or edits credit lines,

**Then** relevant item, shipment, return, reason and permission rules guide the selection.

#### AC-02 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Return-based credit | Associated return information exists | Prepare the credit | Preserve relevant original and return relationships. | Source-supported setup |
| Above-original unit price | Operator requests an exceptional price | Edit the line | Require the applicable permission and confirmation behavior. | Archived analysis |
| Reason selection | Credit reasons are loaded | Choose a reason | Offer active reasons approved for credit use. | Archived analysis |

#### AC-02 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Selection rules | Constrain items, reasons and adjustments | A2 |
| Information relationships | Preserve original and return meaning | A5 |

### AC-03: Review Amounts And Allocate Payments

#### AC-03 Acceptance Criteria

**Basis:** Behavior recorded in the archived technical analysis.

**Given** credit lines and totals have been prepared,

**When** the operator proceeds through payment and final review,

**Then** eligible allocation rules and any required payment, member or wallet checks apply.

#### AC-03 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Coupon allocation | Original coupon context exists | Allocate coupon credit | Apply the original-coupon constraint. | Archived analysis |
| New payment entry | Selected tender needs secure entry | Add the payment | Obtain the required payment-entry information or report failure. | Archived analysis |
| Wallet check failure | Balance information cannot be reliably obtained | Validate the wallet | Do not assume the observed result guarantees a safe balance decision. | Known evidence limitation; business policy requires confirmation |

#### AC-03 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Payment policy | Distinguish tender rules and checks | A10 |
| Dependency failure | Keep payment failure separate from creation | A6 |

### AC-04: Create The Linked Credit

#### AC-04 Acceptance Criteria

**Basis:** Source-supported setup and archived submission analysis.

**Given** the operator has completed the credit and final review,

**When** the operator submits the request,

**Then** successful creation returns a new credit order number and retains the
original and applicable return/note relationships, without implying completed settlement.

#### AC-04 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Creation succeeds | Eligible assembled credit | Submit | Show confirmation with the returned new order number. | Archived analysis |
| No number returned | Submission result lacks a new number | Display the result | Show a failure indication; investigate the actual outcome. | Archived analysis |
| Financial completion | A creation number is available | Interpret the result | Treat creation and settlement as separate milestones. | Archived analysis |

#### AC-04 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Submission | Convert reviewed work into a linked credit | A4 |
| Tracking and settlement | Identify the credit without overstating financial completion | A8, A10 |

### AC-05: Handle An Order Platform Original

#### AC-05 Acceptance Criteria

**Basis:** Behavior recorded in the archived technical analysis; live enablement unknown.

**Given** the original is managed outside the Classic order store,

**When** the specific supported missing-original condition occurs during standard creation,

**Then** an enabled integration can hand off credit creation to Order Platform.

#### AC-05 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Conditional handoff | Integration enabled and supported condition | Classic creation cannot find the original | Attempt Order Platform creation. | Archived analysis |
| Other failure | Different failure or disabled integration | Creation fails | Do not assume a platform retry is available. | Archived analysis |

#### AC-05 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Enablement and routing | Restrict the alternative to supported conditions | A3 |
| Failure impact | Preserve the distinction from a universal recovery route | A6 |

### AC-06: Create A Credit From An Archived Order

#### AC-06 Acceptance Criteria

**Basis:** Behavior recorded in the archived technical analysis.

**Given** the original order is available through archive handling,

**When** the operator prepares and submits its credit,

**Then** archive-aware creation uses the available original context rather than
assuming identical editing and recovery behavior to the current-order journey.

#### AC-06 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Archived original | Original is available in archive context | Create the credit | Use the archive-aware creation path. | Archived analysis |
| Editing control | Original is archived | Prepare the credit | Do not assume the normal initial current-order lock is taken. | Archived analysis |

#### AC-06 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Process variation | Identify archive-specific handling | A4 |
| Control limitations | Avoid claiming identical protection across paths | A7 |

### AC-07: Apply A Hold

#### AC-07 Acceptance Criteria

**Basis:** Behavior recorded in the archived technical analysis.

**Given** a permitted hold is selected before submission,

**When** the credit is created,

**Then** the held credit does not follow the same normal financial progression
as an eligible non-held credit, although other conditional actions may still occur.

#### AC-07 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Held credit | Hold selected | Save succeeds | Suppress normal follow-on progression on the examined branch. | Archived analysis |
| Other downstream actions | Held credit with applicable product or tender conditions | Process the credit | Do not assume that all downstream activity is stopped. | Archived analysis; complete business impact unconfirmed |

#### AC-07 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| State meaning | Distinguish created from financially progressed | A9 |
| Financial conditions | Limit the interpretation of a hold | A10 |

### AC-08: Cancel Or Resolve An Uncertain Outcome

#### AC-08 Acceptance Criteria

**Basis:** Archived behavior plus explicitly identified operational guidance.

**Given** an incomplete wizard or a submission whose outcome is uncertain,

**When** the operator cancels or considers submitting again,

**Then** distinguish abandoning working changes from cancelling a saved credit;
verify uncertain creation before retrying as an operational precaution.

#### AC-08 Scenario Coverage

| Scenario | Given | When | Then | Evidence Status |
| --- | --- | --- | --- | --- |
| Cancel working credit | Wizard incomplete | Confirm close | Close and request editing-control release; do not treat it as saved-credit cancellation. | Archived analysis |
| Timeout or lost response | Creation outcome uncertain | Consider retry | Check for an existing credit first. | Operational recommendation, not guaranteed automated behavior |
| Cleanup error | Save may already have succeeded | Error is displayed | Reconcile the created credit independently of editing cleanup. | Archived analysis |

#### AC-08 Applies From Part A

| Aspect | Application To This Scenario | See |
| --- | --- | --- |
| Errors and recovery | Identify uncertainty rather than promise rollback | A6 |
| Duplicate risk | Avoid treating retry as guaranteed safe | A7 |

## Appendix 1 - Additional Business Information

### Information Reference

| Business Step | Information Supplied | Information Received | Notes |
| --- | --- | --- | --- |
| Identify original | Order selected by the operator | Purchase and related transaction context | Channel-specific eligibility was not established. |
| Prepare credit | Items, quantities, reasons, amounts and notes | Working credit totals and associations | Working information is not proof of persistence. |
| Allocate payment | Tender selections and relevant member/payment information | Permitted allocations and validation results | Some checks depend on external availability and policy. |
| Confirm creation | Final reviewed credit and any selected hold | New credit order number on ordinary success | Refund settlement and notification delivery are separate outcomes. |

### Open Questions And Evidence Limitations

- The overview reuses archived technical analysis because the current standard
  report was unavailable. Current credit initialization and access delegation were
  checked directly; the full archived downstream analysis was not independently
  repeated for this document.
- Which partner, channel, return-type and warehouse policies are enabled in the
  target environment, and who owns confirmation of those policies?
- What is the approved operational procedure for an uncertain creation result,
  and what evidence should an operator check before retrying?
- What business response is required when wallet or membership validation is
  unavailable, and does the current behavior satisfy that policy?
- Which financial and product-service actions can still occur while a credit is
  held, and how should operators explain that distinction?
- What are the official lifecycle statuses, hold-release responsibilities,
  settlement timelines, and member communication commitments?
- Complete audit history, retention, technical message delivery guarantees and
  payment-provider internals were not established. Some follow-on activity may
  already have been requested when creation later reports failure; do not assume
  that every failure reverses every downstream effect.
- No live configuration, service availability, member refund, settlement result,
  or email delivery was verified. The scenarios above require business review
  before use as approved acceptance criteria.
