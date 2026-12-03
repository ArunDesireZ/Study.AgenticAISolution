# Feature Specification: [Feature Name]
 
> **Service type:** [Orchestration | Domain]
> **Service name:** [e.g. order-service | order-composite-service-v1]
> **Author:** [Name]
> **Status:** [Draft | In Review | Approved]
> **Last updated:** [Date]
 
---
 
## Overview
 
[One paragraph plain-English description of the feature — what it does,
who uses it, and which service owns it. No implementation detail here.]
 
---
 
## Problem Statement
 
| Field | Detail |
|---|---|
| **User / caller** | [e.g. Order operator, internal inventory-service, Fondy webhook] |
| **What they cannot do today** | [Specific gap] |
| **Business impact of the gap** | [Revenue, ops cost, compliance risk, etc.] |
 
---
 
## Goals
 
- [ ] [Goal 1 — measurable. e.g. "Operator can create an order via POST /api/v1/orders"]
- [ ] [Goal 2]
- [ ] [Goal 3]
 
---
 
## Non-Goals (Out of Scope)
 
- [Explicitly excluded item 1 — e.g. "Order cancellation is not in this version"]
- [Explicitly excluded item 2]
 
---
 
## Success Criteria
 
_Every criterion must be testable. No vague statements._
 
| # | Criterion | How verified |
|---|---|---|
| 1 | API returns HTTP 201 with `orderId` in `< 300 ms p95` | Integration test + load test |
| 2 | Invalid request returns HTTP 400 RFC 7807 `ProblemDetails` | Integration test |
| 3 | Duplicate `idempotencyKey` returns HTTP 200 with original response | Integration test |
| 4 | [Criterion] | [How verified] |
 
---
 
## API Contract
 
### Endpoint
 
```
[HTTP METHOD] /api/v{version:apiVersion}/[controller]/[route]
Example: POST /api/v1/orders
```
 
### Request DTO
 
```csharp
public sealed record [RequestName](
    // [Property] : [type] — [description, validation rule]
    Guid CustomerId,          // Required. Must exist in customer-service.
    string DeliveryAddress,   // Required. Max 500 chars.
    List<OrderItemRequest> Items  // Required. Min 1 item.
);
 
public sealed record OrderItemRequest(
    Guid ProductId,   // Required.
    int Quantity      // Required. Min 1, Max 999.
);
```
 
### Response DTO
 
```csharp
public sealed record [ResponseName](
    Guid OrderId,
    string Status,        // e.g. "Pending", "Confirmed"
    decimal TotalAmount,
    DateTimeOffset CreatedAt
);
```
 
### Error Responses (RFC 7807 ProblemDetails)
 
| HTTP Status | `type` | `title` | Trigger |
|---|---|---|---|
| 400 | `validation-error` | Validation Failed | FluentValidation rule violated |
| 404 | `order-not-found` | Order Not Found | `orderId` does not exist |
| 409 | `duplicate-order` | Duplicate Order | Idempotency key already used |
| 422 | `insufficient-inventory` | Insufficient Inventory | Inventory check failed |
| 502 | `downstream-unavailable` | Downstream Unavailable | Polly circuit open / timeout |
 
### Example Request
 
```json
{
  "customerId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "deliveryAddress": "123 Main St, Mumbai, MH 400001",
  "items": [
    { "productId": "7c9e6679-7425-40de-944b-e07fc1f90ae7", "quantity": 2 }
  ]
}
```
 
### Example Response (HTTP 201)
 
```json
{
  "orderId": "a1b2c3d4-1234-5678-abcd-ef0123456789",
  "status": "Pending",
  "totalAmount": 499.98,
  "createdAt": "2025-06-01T10:30:00Z"
}
```
 
---
 
## Validation Rules
 
_Implemented via FluentValidation `*Validator` class._
 
| Field | Rule | Error message |
|---|---|---|
| `CustomerId` | Required, valid `Guid` | "CustomerId is required." |
| `DeliveryAddress` | Required, max 500 chars | "DeliveryAddress must not exceed 500 characters." |
| `Items` | Required, min 1 element | "At least one order item is required." |
| `Items[].ProductId` | Required, valid `Guid` | "ProductId is required." |
| `Items[].Quantity` | Min 1, max 999 | "Quantity must be between 1 and 999." |
 
---
 
## Error Handling & Resilience
 
### Polly Policies
 
_All downstream HTTP calls must use a named Polly policy registered in
`ResilienceExtensions.cs`. No inline policies._
 
| Downstream | Policy name | Retry | Back-off | Circuit breaker | Timeout |
|---|---|---|---|---|---|
| inventory-service | `inventory-retry` | 3 | Exponential (2s base) | 5 failures / 30s open | 5 000 ms |
| payment-service (Fondy) | `fondy-retry` | 2 | Linear (1s) | 3 failures / 60s open | 10 000 ms |
| notification-service | `notification-retry` | 3 | Exponential (1s base) | 5 failures / 30s open | 3 000 ms |
 
_Remove rows that do not apply. Add rows for each downstream._
 
### Exception Handling
 
| Exception | Behaviour | HTTP response |
|---|---|---|
| `ValidationException` (FluentValidation) | Caught by `ValidationBehaviour<,>` | 400 `ProblemDetails` |
| `NotFoundException` | Caught by global exception middleware | 404 `ProblemDetails` |
| `BrokenCircuitException` (Polly) | Caught by global exception middleware | 502 `ProblemDetails` |
| `TimeoutRejectedException` (Polly) | Caught by global exception middleware | 504 `ProblemDetails` |
 
---
 
## Security
 
| Concern | Detail |
|---|---|
| **Authentication** | JWT Bearer — `[Authorize]` on controller |
| **Authorisation policy** | `[Authorize(Policy = "[PolicyName]")]` — defined in `Program.cs` |
| **PCI-DSS scope** | [In scope / Out of scope] — Fondy handles card capture; no raw card data in this service |
| **Fondy webhook auth** | HMAC-SHA512 signature validated in `FondySignatureValidator` before any payload processing |
| **Sensitive fields in logs** | `CustomerId`, `OrderId` logged; `CardNumber`, `CVV` never logged |
| **Connection strings** | Sourced from `IConfiguration` / GCP Secret Manager; never hardcoded |
 
---
 
## Data Model
 
_Domain service only. Delete this section for orchestration services._
 
### EF Core Entities
 
```csharp
[Table("Orders")]
public class Order
{
    [Key]
    public Guid OrderId { get; set; }           // PK — Guid avoids Spanner hotspot
    public Guid CustomerId { get; set; }
    public string DeliveryAddress { get; set; } = string.Empty;
    public OrderStatus Status { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public ICollection<OrderItem> Items { get; set; } = new List<OrderItem>();
}
 
[Table("OrderItems")]
public class OrderItem
{
    [Key]
    public Guid OrderItemId { get; set; }
    public Guid OrderId { get; set; }           // FK to Orders (interleaved parent)
    public Guid ProductId { get; set; }
    public int Quantity { get; set; }
    public decimal UnitPrice { get; set; }
}
```
 
### Cloud Spanner DDL
 
```sql
CREATE TABLE Orders (
  OrderId          STRING(36)  NOT NULL,
  CustomerId       STRING(36)  NOT NULL,
  DeliveryAddress  STRING(500) NOT NULL,
  Status           STRING(50)  NOT NULL,
  CreatedAt        TIMESTAMP   NOT NULL OPTIONS (allow_commit_timestamp=true)
) PRIMARY KEY (OrderId);
 
CREATE TABLE OrderItems (
  OrderId      STRING(36) NOT NULL,
  OrderItemId  STRING(36) NOT NULL,
  ProductId    STRING(36) NOT NULL,
  Quantity     INT64      NOT NULL,
  UnitPrice    NUMERIC    NOT NULL
) PRIMARY KEY (OrderId, OrderItemId),
  INTERLEAVE IN PARENT Orders ON DELETE CASCADE;
 
CREATE INDEX IX_Orders_CustomerId ON Orders(CustomerId);
```
 
_Replace with actual DDL from SPEC.md data model discussion.
Note any interleaved tables and their parent–child relationship._
 
---
 
## Repository Contract
 
_Domain service only. Delete this section for orchestration services._
 
```csharp
public interface IOrderRepository
{
    Task<Order?> GetByIdAsync(Guid orderId, CancellationToken ct);
    Task<IReadOnlyList<Order>> GetByCustomerIdAsync(Guid customerId, CancellationToken ct);
    Task AddAsync(Order order, CancellationToken ct);
    Task UpdateAsync(Order order, CancellationToken ct);
}
```
 
---
 
## MediatR Commands / Queries
 
_List each command/query and its handler. Both service types may have these._
 
| Type | Class name | Handler | Returns |
|---|---|---|---|
| Command | `CreateOrderCommand` | `CreateOrderCommandHandler` | `OrderResponse` |
| Query | `GetOrderQuery` | `GetOrderQueryHandler` | `OrderResponse?` |
 
---
 
## AutoMapper Mappings
 
_Domain service only. Delete this section for orchestration services._
 
| Source | Destination | Notes |
|---|---|---|
| `Order` → `OrderResponse` | `OrderProfile` | `Items` mapped via nested `OrderItemResponse` |
| `CreateOrderRequest` → `CreateOrderCommand` | `OrderProfile` | Mapped in controller before dispatching |
 
---
 
## Downstream Call Pattern
 
_Orchestration service only. Delete this section for domain services.
This section is the single source of truth for planner and builder._
 
| Downstream | Call type | Polly policy | Failure behaviour |
|---|---|---|---|
| inventory-service | Sequential — result feeds payment call | `inventory-retry` | Return 422 if insufficient stock |
| payment-service (Fondy) | Sequential — after inventory confirmed | `fondy-retry` | Return 502; publish `order.payment-failed` event |
| notification-service | Fire-and-forget via Pub/Sub | N/A | Dead-letter if publish fails |
 
**Pattern:** Sequential `async`/`await` [ or `Task.WhenAll` — state which and why ]
 
**Saga required:** [Yes / No]
If yes — steps and compensating actions:
 
| Step | Action | Compensating action on failure |
|---|---|---|
| 1 | Reserve inventory | Release inventory reservation |
| 2 | Charge via Fondy | Issue Fondy refund |
| 3 | Publish `order.confirmed` to Pub/Sub | Publish `order.cancelled` |
 
---
 
## Fondy Integration
 
_Delete this section if Fondy is not in scope._
 
| Field | Detail |
|---|---|
| **Operation** | [Charge / Refund / Webhook callback] |
| **Idempotency key** | `X-Request-Id` header — value is `orderId` (stable, safe to retry) |
| **Webhook signature** | HMAC-SHA512 — `FondySignatureValidator.Validate(payload, signature, secret)` |
| **Webhook retry** | Fondy retries up to 5× over 24 hours; consumer must be idempotent |
| **PCI-DSS** | Card capture handled by Fondy hosted fields; no card data touches this service |
| **Test secret** | Sourced from `appsettings.Testing.json` — never production secret in tests |
 
---
 
## Pub/Sub Topics & Subscriptions
 
_Delete this section if Pub/Sub is not in scope._
 
| Topic | Subscription | Role | Message schema class | Dead-letter topic | Ack deadline |
|---|---|---|---|---|---|
| `order.created` | `order-created-sub` | Publisher | `OrderCreatedMessage` | `order.created.dlq` | 60s |
| `order.payment-failed` | `order-payment-failed-sub` | Publisher | `OrderPaymentFailedMessage` | `order.payment-failed.dlq` | 60s |
| `inventory.reserved` | `inventory-reserved-sub` | Subscriber | `InventoryReservedMessage` | `inventory.reserved.dlq` | 120s |
 
### Message Schema Example
 
```csharp
public sealed record OrderCreatedMessage(
    Guid OrderId,
    Guid CustomerId,
    string CorrelationId,   // Required on all messages for distributed tracing
    string EventType,       // e.g. "order.created"
    DateTimeOffset OccurredAt
);
```
 
---
 
## Logging & Observability
 
| Concern | Detail |
|---|---|
| **Logger** | `ILogger<T>` — Serilog sink to GCP Cloud Logging |
| **Structured fields** | `OrderId`, `CustomerId`, `CorrelationId`, `RequestDuration` |
| **Trace / correlation** | `CorrelationId` propagated in request header and all Pub/Sub message attributes |
| **Sensitive fields** | Never log `CardNumber`, `CVV`, `FondySecretKey` |
| **Log levels** | `Information` for normal flow; `Warning` for retried calls; `Error` for circuit open / unhandled exceptions |
 
---
 
## Testing Requirements
 
| Type | Framework | Scope | Notes |
|---|---|---|---|
| Unit | xUnit + Moq + FluentAssertions | Handlers, Validators, AutoMapper profiles, Polly policy registration | No I/O |
| Integration | xUnit + `WebApplicationFactory<Program>` + Testcontainers | Controller → Handler → Repository → Spanner emulator | Spanner emulator via Testcontainers |
| Downstream stubs | WireMock.Net | Orchestration service typed client tests | Simulates inventory-service, Fondy |
| Fondy webhook | xUnit | `FondySignatureValidator` — valid and tampered payload | Uses test HMAC secret from `appsettings.Testing.json` |
| Pub/Sub | xUnit + `FakePublisherClient` or MassTransit test harness | Publisher and subscriber handlers | No live GCP project in CI |
 
---
 
## Open Questions
 
_Unresolved decisions that must be answered before planning begins._
 
| # | Question | Impact | Owner | Due |
|---|---|---|---|---|
| 1 | [Question] | [Which section it blocks] | [Name] | [Date] |
 
 
