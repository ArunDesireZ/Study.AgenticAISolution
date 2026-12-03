---
name: test-driven-development
description: Drives development with tests. Use when implementing any logic,
  fixing any bug, or changing any behaviour. Tailored for a .NET 8 / C# /
  ASP.NET Core MVC / EF Core / Cloud Spanner / Pub/Sub / Fondy / Polly /
  MediatR / Order Management stack using xUnit, Moq, FluentAssertions,
  Testcontainers, and WireMock.Net.
---
 
# Test-Driven Development
 
## Overview
 
Write a failing test before writing the code that makes it pass. For bug fixes,
reproduce the bug with a test before attempting a fix. Tests are proof —
"seems right" is not done.
 
---
 
## When to Use
 
- Implementing any new MediatR handler, validator, repository, or controller action
- Fixing any bug (the Prove-It Pattern)
- Modifying existing behaviour (Polly policy values, Fondy signature logic, etc.)
- Adding edge case handling (null order, duplicate idempotency key, etc.)
- Any change that could break existing test coverage
 
**When NOT to use:** Pure configuration changes, `appsettings.json` updates
with no behavioural impact, or documentation changes.
 
---
 
## Test Framework Conventions
 
| Concern | Library | Notes |
|---|---|---|
| Test framework | xUnit (`[Fact]`, `[Theory]`, `[InlineData]`) | All test projects use xUnit |
| Mocking | Moq (`Mock<T>`, `.Setup()`, `.Returns()`, `.Verify()`) | Never NSubstitute unless already in project |
| Assertions | FluentAssertions (`.Should().Be()`, `.Should().NotBeNull()`) | Never raw `Assert.Equal` |
| Integration tests | `WebApplicationFactory<Program>` + `HttpClient` | No live Spanner or Fondy in CI |
| Spanner emulator | Testcontainers (`SpannerEmulatorContainer`) | Started once per test class via `IAsyncLifetime` |
| HTTP downstream stubs | WireMock.Net (`WireMockServer`) | Used for typed client integration tests |
| Pub/Sub fake | `FakePublisherClient` or MassTransit in-memory test harness | No live GCP project in CI |
| Fondy webhook tests | Build request with valid HMAC-SHA512 using test secret | Test secret in `appsettings.Testing.json` |
 
**Test naming convention:** `MethodName_Scenario_ExpectedResult`
 
```csharp
// Good
Handle_WhenOrderNotFound_ReturnsNotFoundException()
Validate_WhenQuantityIsZero_ReturnsValidationError()
Post_WhenRequestIsValid_ReturnsHttp201WithOrderId()
Validate_WhenSignatureIsTampered_ReturnsFalse()
 
// Bad
Test1()
CreateOrder_Works()
ShouldReturnError()
```
 
**Test file locations:**
- Unit test → `src/<ServiceName>.UnitTests/Features/<FeatureName>/<HandlerName>Tests.cs`
- Integration test → `src/<ServiceName>.IntegrationTests/Controllers/<ControllerName>Tests.cs`
- Validator test → `src/<ServiceName>.UnitTests/Features/<FeatureName>/<ValidatorName>Tests.cs`
 
---
 
## The TDD Cycle
 
```
      RED                   GREEN                REFACTOR
 Write a [Fact]        Write minimum C#       Clean up without
 that fails       ──→  to make it pass  ──→  breaking tests  ──→  (repeat)
      │                      │                     │
      ▼                      ▼                     ▼
  dotnet test           dotnet test            dotnet test
  confirms FAIL         confirms PASS          still PASS
```
 
### Step 1 — RED: Write the Failing Test
 
Write the test first using xUnit + Moq + FluentAssertions.
Run it. Confirm it **FAILS**. Show the failure output.
Do not write implementation code until the test fails.
 
#### MediatR Handler (unit test)
 
```csharp
[Fact]
public async Task Handle_WhenOrderNotFound_ThrowsNotFoundException()
{
    // Arrange
    var orderId = Guid.NewGuid();
    var mockRepo = new Mock<IOrderRepository>();
    mockRepo.Setup(r => r.GetByIdAsync(orderId, It.IsAny<CancellationToken>()))
            .ReturnsAsync((Order?)null);
 
    var handler = new GetOrderQueryHandler(mockRepo.Object, _mapper);
 
    // Act
    var act = async () => await handler.Handle(
        new GetOrderQuery(orderId), CancellationToken.None);
 
    // Assert
    await act.Should().ThrowAsync<NotFoundException>()
             .WithMessage($"Order {orderId} not found.");
}
```
 
#### FluentValidation Validator (unit test)
 
```csharp
[Theory]
[InlineData(0)]
[InlineData(-1)]
[InlineData(1000)]
public void Validate_WhenQuantityIsOutOfRange_ReturnsValidationError(int quantity)
{
    // Arrange
    var validator = new CreateOrderRequestValidator();
    var request = new CreateOrderRequest(
        CustomerId: Guid.NewGuid(),
        DeliveryAddress: "123 Main St",
        Items: [new OrderItemRequest(Guid.NewGuid(), quantity)]);
 
    // Act
    var result = validator.Validate(request);
 
    // Assert
    result.IsValid.Should().BeFalse();
    result.Errors.Should().ContainSingle(e =>
        e.PropertyName == "Items[0].Quantity");
}
```
 
#### Controller — Integration Test via WebApplicationFactory
 
```csharp
[Fact]
public async Task Post_WhenRequestIsValid_ReturnsHttp201WithOrderId()
{
    // Arrange
    var request = new CreateOrderRequest(
        CustomerId: Guid.NewGuid(),
        DeliveryAddress: "123 Main St, Mumbai",
        Items: [new OrderItemRequest(Guid.NewGuid(), 2)]);
 
    // Act
    var response = await _client.PostAsJsonAsync("/api/v1/orders", request);
 
    // Assert
    response.StatusCode.Should().Be(HttpStatusCode.Created);
    var body = await response.Content.ReadFromJsonAsync<OrderResponse>();
    body!.OrderId.Should().NotBeEmpty();
    response.Headers.Location.Should().NotBeNull();
}
 
[Fact]
public async Task Post_WhenDeliveryAddressIsMissing_ReturnsHttp400ProblemDetails()
{
    var request = new CreateOrderRequest(
        CustomerId: Guid.NewGuid(),
        DeliveryAddress: "",   // invalid
        Items: [new OrderItemRequest(Guid.NewGuid(), 1)]);
 
    var response = await _client.PostAsJsonAsync("/api/v1/orders", request);
 
    response.StatusCode.Should().Be(HttpStatusCode.BadRequest);
    var problem = await response.Content.ReadFromJsonAsync<ProblemDetails>();
    problem!.Type.Should().Be("validation-error");
}
```
 
#### Polly Policy Registration (unit test)
 
```csharp
[Fact]
public void Program_RegistersInventoryRetryPolicy()
{
    var policy = _serviceProvider
        .GetRequiredKeyedService<IAsyncPolicy<HttpResponseMessage>>("inventory-retry");
 
    policy.Should().NotBeNull();
}
```
 
#### Fondy Signature Validation (unit test)
 
```csharp
[Fact]
public void Validate_WhenSignatureIsTampered_ReturnsFalse()
{
    var payload = """{"order_id":"abc","amount":"499.98"}""";
    var tamperedSignature = "00000000000000000000000000000000";
 
    var result = FondySignatureValidator.Validate(
        payload, tamperedSignature, _testSecret);
 
    result.Should().BeFalse();
}
 
[Fact]
public void Validate_WhenSignatureIsValid_ReturnsTrue()
{
    var payload = """{"order_id":"abc","amount":"499.98"}""";
    var validSignature = ComputeHmacSha512(payload, _testSecret);
 
    var result = FondySignatureValidator.Validate(
        payload, validSignature, _testSecret);
 
    result.Should().BeTrue();
}
```
 
#### Pub/Sub Publisher (unit test — mock IPublisherClient)
 
```csharp
[Fact]
public async Task Handle_WhenOrderCreated_PublishesOrderCreatedMessage()
{
    // Arrange
    var mockPublisher = new Mock<IPublisherClient>();
    mockPublisher
        .Setup(p => p.PublishAsync(It.IsAny<PubsubMessage>(), default))
        .ReturnsAsync("message-id-123");
 
    var handler = new CreateOrderCommandHandler(_mockRepo.Object, mockPublisher.Object, _mapper);
 
    // Act
    await handler.Handle(new CreateOrderCommand(...), CancellationToken.None);
 
    // Assert
    mockPublisher.Verify(
        p => p.PublishAsync(
            It.Is<PubsubMessage>(m => m.Attributes["eventType"] == "order.created"),
            default),
        Times.Once);
}
```
 
### Step 2 — GREEN: Write Minimum Code
 
Write the minimum C# code to make the test pass.
Do not over-engineer. Run after every change:
 
```bash
dotnet test --filter "FullyQualifiedName~[TestName]" --no-build
```
 
Confirm: **target test PASS, zero regressions** (`dotnet test --no-build`).
 
### Step 3 — REFACTOR: Clean Up
 
With tests green, improve the code. Run `dotnet test --no-build` after every
change. Stay green throughout.
 
Typical refactors in this stack:
- Extract repeated Moq setup into a `private Mock<T> CreateMock()` helper
- Move magic strings to `private const string` or `nameof()`
- Ensure `CancellationToken` is threaded through — not `CancellationToken.None`
  in production code (only in tests)
- Replace `var result = await handler.Handle(...)` + multiple asserts with
  FluentAssertions chained assertions
 
---
 
## The Prove-It Pattern (Bug Fixes)
 
When a bug is reported, **do not start by trying to fix it.**
Start by writing a test that reproduces it.
 
```
Bug report arrives
       │
       ▼
Write a [Fact] that demonstrates the bug
       │
       ▼
dotnet test confirms FAIL  ← bug confirmed
       │
       ▼
Implement the fix
       │
       ▼
dotnet test confirms PASS  ← bug fixed
       │
       ▼
dotnet test (full suite)   ← no regressions
```
 
**Example:**
 
```csharp
// Bug: "Completing an order does not set CompletedAt timestamp"
 
// Step 1: Write the reproduction test (should FAIL)
[Fact]
public async Task CompleteOrder_SetsCompletedAtTimestamp()
{
    var order = await _repository.GetByIdAsync(_existingOrderId, default);
    var completed = await _service.CompleteOrderAsync(order!.OrderId, default);
 
    completed.Status.Should().Be(OrderStatus.Completed);
    completed.CompletedAt.Should().NotBeNull();   // ← FAILS — bug confirmed
}
 
// Step 2: Fix the bug in CompleteOrderAsync
// Step 3: Test PASSES — bug fixed, regression guarded
```
 
---
 
## The Test Pyramid for This Stack
 
```
              ╱╲
             ╱  ╲          Integration Tests (~20%)
            ╱    ╲         WebApplicationFactory + Spanner emulator
           ╱      ╲        + WireMock.Net downstream stubs
          ╱────────╲
         ╱          ╲      Unit Tests (~80%)
        ╱            ╲     Handlers, Validators, Profiles, Policies
       ╱              ╲    xUnit + Moq + FluentAssertions, no I/O
      ╱────────────────╲
```
 
**Decision guide:**
 
| Test type | When to use |
|---|---|
| Unit | Pure logic — handler, validator, AutoMapper profile, Polly registration |
| Integration | Crosses a layer boundary — Controller → Handler → Repository → Spanner emulator |
| WireMock stub | Typed client tests — simulate inventory-service, Fondy responses |
| MassTransit harness | Saga and consumer tests — in-memory transport, no live Pub/Sub |
 
Avoid live Spanner instance, live Fondy API, or live GCP Pub/Sub in CI.
Use Testcontainers, WireMock.Net, and in-memory harnesses instead.
 
---
 
## Writing Good Tests
 
### Test Behaviour, Not Implementation
 
Assert on what the code *does*, not which methods it calls internally.
 
```csharp
// Good — tests observable behaviour
result.Status.Should().Be(OrderStatus.Confirmed);
result.TotalAmount.Should().Be(499.98m);
 
// Bad — tests implementation detail
mockRepo.Verify(r => r.UpdateAsync(It.IsAny<Order>(), default), Times.Once);
// (verify side effects only when the side effect IS the behaviour being tested)
```
 
### Use Arrange-Act-Assert
 
```csharp
[Fact]
public async Task Handle_WhenCustomerHasNoOrders_ReturnsEmptyList()
{
    // Arrange
    var customerId = Guid.NewGuid();
    _mockRepo.Setup(r => r.GetByCustomerIdAsync(customerId, default))
             .ReturnsAsync([]);
 
    // Act
    var result = await _handler.Handle(
        new GetOrdersByCustomerQuery(customerId), default);
 
    // Assert
    result.Should().BeEmpty();
}
```
 
### One Concept Per Test
 
```csharp
// Good — each [Fact] / [Theory] verifies one rule
Validate_WhenDeliveryAddressIsEmpty_ReturnsValidationError()
Validate_WhenDeliveryAddressExceeds500Chars_ReturnsValidationError()
Validate_WhenItemsListIsEmpty_ReturnsValidationError()
Validate_WhenQuantityIsZero_ReturnsValidationError()
```
 
### Mocking Priority Order
 
```
1. Real implementation via Testcontainers (Spanner emulator) — highest confidence
2. WebApplicationFactory with real DI graph — for controller integration tests
3. WireMock.Net stub — for typed client (downstream service) tests
4. Moq Mock<T> — for unit tests isolating a single handler or service
5. In-memory MassTransit harness — for saga and consumer tests
```
 
Use Moq only when the real implementation is too slow (live Spanner) or has
uncontrollable side effects (live Fondy API, live Pub/Sub).
 
---
 
## Test Anti-Patterns to Avoid
 
| Anti-pattern | Problem | Fix |
|---|---|---|
| Testing implementation details | Tests break on refactor even if behaviour is unchanged | Assert on handler output, not on which repo method was called |
| Missing `await` on async assertions | Test passes vacuously | Always `await act.Should().ThrowAsync<T>()` |
| Hardcoded `CancellationToken.None` in production code | Cancellation cannot propagate | Use `ct` parameter; `CancellationToken.None` only in test `Handle()` calls |
| Live Spanner in unit tests | Slow, flaky, requires network | Use Testcontainers emulator or Moq `IOrderRepository` |
| `Mock<T>.Setup` without `ReturnsAsync` | Mock returns `null` silently | Always complete the setup chain |
| No `[Theory]` for boundary values | Edge cases untested | Use `[InlineData]` for min/max/null/empty |
| Snapshot abuse | Large snapshots nobody reviews | Assert on specific properties, not serialised JSON blobs |
 
---
 
## Common Rationalizations
 
| Rationalization | Reality |
|---|---|
| "I'll write tests after the code works" | You won't. And tests written after the fact test implementation, not behaviour. |
| "This handler is too simple to test" | Simple handlers get complex. The test documents the expected behaviour for the next developer. |
| "Tests slow me down" | Tests slow you down now. They speed you up every time you change the Polly policy or refactor the repository. |
| "I tested it manually in Swagger" | Manual testing doesn't persist. Tomorrow's migration might break it silently. |
| "The Fondy webhook test is hard to set up" | Build a `TestWebhookRequestBuilder` helper. Write it once, use it everywhere. |
 
---
 
## Verification
 
After completing any implementation:
 
- [ ] Every new behaviour has a `[Fact]` or `[Theory]`
- [ ] Test names follow `MethodName_Scenario_ExpectedResult`
- [ ] `dotnet test --no-build` — all tests pass
- [ ] Bug fixes include a reproduction test that failed before the fix
- [ ] No tests skipped (`[Fact(Skip = ...)]`) without a linked ticket
- [ ] No live Spanner / Fondy / Pub/Sub endpoints called in CI
- [ ] Moq `.Verify()` used where side effects (publish, charge) are the
      behaviour under test
- [ ] `CancellationToken` parameter used in all `async` handler tests
      (pass `CancellationToken.None` in tests, `ct` in production)
 
 
