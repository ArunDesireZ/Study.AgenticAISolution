---
name: 002-db-routine-analyzer
description: 'Step 2 of the Database Analysis pipeline. Extracts custom (user-defined) stored procedures and scalar/table-valued functions via the sqlserver MCP server and summarizes the logic in each. Use after 001-db-schema-extractor, when the stored-procedure/function sections of the DataBase-Document need to be populated.'
user-invocable: false
---

# DB Routine Analyzer

## When to Use
Second step of the Database Analysis Agent pipeline, after [001-db-schema-extractor](../001-db-schema-extractor/SKILL.md) has produced the table/view inventory.

## Tooling
Use the `sqlserver` MCP server (registered in [.vscode/mcp.json](../../../../.vscode/mcp.json), connection constants in [.vscode/database.env](../../../../.vscode/database.env)) `read_query` tool to run metadata queries. If the MCP server is unavailable, fall back to `sqlcmd` in a terminal — see the performance note below.

## Procedure
1. Enumerate custom stored procedures and functions, excluding system/shipped modules:
   ```sql
   SELECT s.name AS schema_name, o.name AS object_name, o.type_desc, m.definition
   FROM sys.sql_modules m
   JOIN sys.objects o ON m.object_id = o.object_id
   JOIN sys.schemas s ON o.schema_id = s.schema_id
   WHERE o.type IN ('P', 'FN', 'IF', 'TF') AND o.is_ms_shipped = 0
   ORDER BY o.type, o.name;
   ```
   (`P` = stored procedure, `FN` = scalar function, `IF` = inline table-valued function, `TF` = multi-statement table-valued function.)

   **Performance note (sqlcmd fallback only):** fetch ALL definitions in a single round trip instead of one query per object. Concatenating `m.definition` with an `N'...'` literal raises a collation-conflict error unless the literal is coerced with `COLLATE DATABASE_DEFAULT` first; once coerced, `STRING_AGG` can safely combine every routine into one delimited blob for a single `sqlcmd -y 0` call:
   ```sql
   SET NOCOUNT ON;
   SELECT STRING_AGG(
       CAST(
           N'=====OBJSTART===== ' + s.name + N'.' + o.name + N' (' + o.type_desc + N') ====='
               COLLATE DATABASE_DEFAULT
           + CHAR(13) + CHAR(10) + m.definition + CHAR(13) + CHAR(10) + N'=====OBJEND====='
       AS NVARCHAR(MAX)),
       CHAR(13) + CHAR(10)
   )
   FROM sys.sql_modules m
   JOIN sys.objects o ON m.object_id = o.object_id
   JOIN sys.schemas s ON o.schema_id = s.schema_id
   WHERE o.type IN ('P','FN','IF','TF') AND o.is_ms_shipped = 0;
   ```
   This avoids spawning one `sqlcmd` process per routine (slow) and avoids the 4000-char `PRINT` truncation limit entirely (no chunking loop needed).
2. For each routine, read the full `CREATE PROCEDURE`/`CREATE FUNCTION` definition text returned in `m.definition`.
3. Summarize the **logic** of each routine in plain language:
   - Input parameters and their purpose.
   - Tables/views read or written (`SELECT`/`INSERT`/`UPDATE`/`DELETE`/`MERGE` targets).
   - Key branching logic (`IF`/`CASE`/filters) and output (result sets, `OUTPUT` parameters, return codes).
4. Cross-reference tables/views touched against the inventory from `001-db-schema-extractor` to confirm they are custom objects (flag any references to objects outside that inventory as `External/Not determined from source`).
5. If a routine's definition cannot be retrieved (e.g. encrypted with `WITH ENCRYPTION`), record `Definition not available (encrypted or inaccessible)`.

## Output
`{ procedures: [{ schema, name, definition, parameters, logicSummary, tablesUsed }], functions: [{ schema, name, type, definition, parameters, logicSummary, tablesUsed }] }` consumed by [003-database-doc-generator](../003-database-doc-generator/SKILL.md).
