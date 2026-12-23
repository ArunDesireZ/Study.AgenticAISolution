---
name: 001-db-schema-extractor
description: 'Step 1 of the Database Analysis pipeline. Connects to the local SQL Server (localdb)\test via the sqlserver MCP server and enumerates custom (user-defined) tables and views with full column definitions. Use as the first step when scanning a database to (re)generate the DataBase-Document.'
user-invocable: false
---

# DB Schema Extractor

## When to Use
First step of the Database Analysis Agent pipeline — run before routine (function/procedure) analysis and before filling the `DataBase-Document` template.

## Tooling
Use the `sqlserver` MCP server (registered in the file `agents.database.mcpConfig`, which loads connection constants from `agents.database.envFile`, package `@executeautomation/database-server`). Relevant tools: `list_tables`, `describe_table`, `read_query`.

## Procedure
0. Context check: write the schema signature and run `python <common.context.script> database check` as described under "Context Memory" in the database agent file (`agents.database.agent.file`). If it prints `STATUS: UNCHANGED`, stop the whole pipeline and reuse the existing document.
1. Call `list_tables` to get the initial table inventory, then confirm scope with `read_query`:
   ```sql
   SELECT TABLE_SCHEMA, TABLE_NAME
   FROM INFORMATION_SCHEMA.TABLES
   WHERE TABLE_TYPE = 'BASE TABLE'
     AND TABLE_SCHEMA NOT IN ('sys', 'INFORMATION_SCHEMA');
   ```
   Exclude any tables owned by `sys`/shipped-extension schemas — only **custom, user-created** tables are in scope.
2. For each custom table, get column definitions via `describe_table` (or `read_query` against `INFORMATION_SCHEMA.COLUMNS`):
   ```sql
   SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE, COLUMN_DEFAULT, CHARACTER_MAXIMUM_LENGTH
   FROM INFORMATION_SCHEMA.COLUMNS
   WHERE TABLE_SCHEMA = @schema AND TABLE_NAME = @table
   ORDER BY ORDINAL_POSITION;
   ```
3. Resolve primary keys / foreign keys per table:
   ```sql
   SELECT kcu.COLUMN_NAME, tc.CONSTRAINT_TYPE
   FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
   JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
     ON tc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
   WHERE tc.TABLE_SCHEMA = @schema AND tc.TABLE_NAME = @table;
   ```
4. Enumerate custom views and their definitions:
   ```sql
   SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.VIEWS;
   SELECT OBJECT_DEFINITION(OBJECT_ID('[schema].[view_name]'));
   ```
5. Infer the **purpose** of each table/view from its name, columns, and any FK relationships to other custom tables (e.g. a `*Header`/`*Detail` pair, lookup tables, audit tables). If purpose cannot be inferred confidently, write `Not determined from source`.

## Output
`{ tables: [{ schema, name, columns: [{name, dataType, nullable, default, length}], primaryKey: [...], foreignKeys: [...], purpose }], views: [{ schema, name, definition, purpose }] }` consumed by `002-db-routine-analyzer` (`agents.database.skills.routineAnalyzer`) and `003-database-doc-generator` (`agents.database.skills.docGenerator`).
