---
name: 003-usecase-data-mapper
description: 'Step 3 of the Use Case Generation pipeline. Maps each traced use case to the database tables, views, functions, and stored procedures it reads or writes, using repository code and the database document. Use to populate data access and data lifecycle sections.'
user-invocable: false
---

# Use Case Data Mapper

## When to Use
After [002-usecase-flow-tracer](../002-usecase-flow-tracer/SKILL.md), once each use case's call chain reaches repositories.

## Inputs
- Call chains from step 002.
- Repositories under `src/**/Infrastructure/Repositories/` and persistence code under `src/**/Infrastructure/Persistence/`.
- Database document: `docs/{{DatabaseName}}-Database-Document.md` (tables, views, functions, stored procedures with definitions).
  If missing, run the `analyze-database` flow first, or mark data details `Not determined from source`.

## Procedure
1. For each repository method in a use case's chain, identify the access mechanism: stored procedure call
   (`CommandType.StoredProcedure`, `EXEC`, `FromSqlRaw`), inline SQL, EF Core `DbSet` query, or Dapper.
2. Resolve each referenced object (`dbo.ObjectName`) against the database document. For stored procedures/functions, take the
   tables/views they touch from the documented logic.
3. Classify each table access as **Create / Read / Update / Delete** for the use case.
4. Record parameters passed to the procedure/query and map them to request fields (request field -> parameter -> column).
5. Note transaction boundaries, `SaveChanges`/commit points, concurrency tokens, and retry/timeouts if present.
6. Flag data risks relevant to the use case: missing transaction around multi-write, unparameterized SQL, N+1 reads,
   missing index/key on a filtered column (only when evidenced in the database document).

## Output
Per use case: `{ dataAccess: [{ object, type(table|view|sp|fn), operation(C|R|U|D), mappedFields[], file, line }], transactions[], dataRisks[] }`
passed to [004-usecase-doc-generator](../004-usecase-doc-generator/SKILL.md).

## Rules
- Use schema-qualified names (`dbo.TableName`).
- Never invent tables or columns; unresolved objects are listed as `Not determined from source`.
- Read-only: do not connect to or modify the database in this step.
