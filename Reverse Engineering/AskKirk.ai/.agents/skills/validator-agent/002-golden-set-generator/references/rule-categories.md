# Rule Categories for Endpoint Golden Set Rules

Use the categories that apply to the endpoint, in this order. Skip a category with nothing in code; do not invent one.

1. **Route and versioning**: HTTP method, full route, API version, route constants, content types.
2. **Authentication and authorization**: scheme, `[Authorize]`/`[AllowAnonymous]`, roles/policies/scopes, token source and validation.
3. **Required headers and filters**: custom header filter, correlation or client headers, behavior when missing or invalid.
4. **Request parameters**: route, query and body parameters; required vs optional; types, formats, defaults, paging, sorting, filtering; validation and the response when invalid.
5. **Business logic**: Application service behavior, branching, result mapping, `Result` model usage, enum meanings.
6. **Data access**: repository method, EF Core or SQL/stored procedure used, filters applied, tables or views read, transactions.
7. **Response shape**: success status code, response model fields, empty-result behavior, pagination metadata.
8. **Error handling**: every status code the endpoint can return, error keys/messages (error-key and constants classes found in code), exception handling, not-found and bad-request conditions.
9. **Cross-cutting**: logging, caching, Swagger/OpenAPI metadata, performance or limits set in code.

Rule quality checks:
- One intent per rule; every `then` bullet is verifiable against a user story sentence.
- Wording uses "shall"; names, status codes and messages are copied from code exactly.
- Statements that rely on unseen code or external systems are tagged `(Confirm)` and listed in `open_items`.
