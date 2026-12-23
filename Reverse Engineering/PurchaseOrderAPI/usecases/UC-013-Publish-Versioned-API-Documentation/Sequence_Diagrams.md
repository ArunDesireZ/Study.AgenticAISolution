# NationalBuying-Svc-PurchaseOrder - UC-013 Sequence Diagrams

> Generated on: **2026-10-09 00:00 UTC**

## UC-013: Publish Versioned API Documentation

### Diagram UC-013.1: Documentation served

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Developer or Consumer
    participant UI as Swagger UI (/swagger)
    participant Sw as Swagger middleware
    participant Gen as SwaggerGen (document v1)
    participant F as Operation filters

    Dev->>UI: GET /swagger
    UI->>Sw: GET /swagger/v1/swagger.json
    Sw->>Gen: build document v1 (title, contact, Bearer scheme, tags, XML comments)
    Gen->>F: CustomHeaderFilter then SwaggerDefaultValues for each operation
    F-->>Gen: 6 headers, standard responses, parameter formats
    Gen-->>UI: OpenAPI JSON
    UI-->>Dev: interactive documentation
```

---

### Diagram UC-013.2: Version handling on a request

```mermaid
sequenceDiagram
    actor Client
    participant V as API versioning
    participant Ctl as PurchaseOrdersController (ApiVersion 1.0)
    alt URL contains v1
        Client->>V: GET /api/v1/purchase-orders
        V->>Ctl: version 1.0
        Ctl-->>Client: response with api-supported-versions header
    else version segment not 1.0
        Client->>V: GET /api/v2/purchase-orders
        V-->>Client: error response (version not supported)
    end
```

---

### Diagram UC-013.3: Operation enrichment logic

```mermaid
flowchart TD
    A[Operation] --> B[Add 6 required header parameters]
    B --> C{Response 400, 401, 403, 204, 429, 500 present with content?}
    C -- No --> D[Add default response with JSON example]
    C -- Yes --> E[Keep existing]
    D --> F[Format parameters]
    E --> F
    F --> G{Name ends with id or code?}
    G -- Yes --> H[Add description if empty]
    G -- No --> I[Skip]
    H --> J[Set int32 or decimal format]
    I --> J
```
