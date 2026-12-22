---
name: 003-database-doc-generator
description: 'Step 3 (final) of the Database Analysis pipeline. Fills the DataBase-Document template and writes the file `agents.database.output`. Use as the final step after 001-db-schema-extractor and 002-db-routine-analyzer have produced their outputs.'
user-invocable: false
---

# Database Doc Generator

## When to Use
Final step of the Database Analysis Agent pipeline, once the table/view inventory and routine logic summaries are available.

## Inputs
- Template: [DataBase-Document.md](./assets/DataBase-Document.md)
- Table/view inventory from `001-db-schema-extractor` (`agents.database.skills.schemaExtractor`)
- Procedure/function logic from `002-db-routine-analyzer` (`agents.database.skills.routineAnalyzer`)

## Placeholder Map
| Placeholder | Source |
|---|---|
| `{{DATABASE_NAME}}` | `DB_DATABASE` value in `agents.database.envFile`, read at run time |
| `{{SERVER_NAME}}` | `DB_SERVER` value in `agents.database.envFile`, read at run time |
| `{{GENERATED_ON}}` | Current timestamp (`yyyy-MM-dd HH:mm`) |
| `{{OVERVIEW}}` | 1-2 paragraph summary: counts of custom tables/views/functions/procedures found |
| `{{TABLE_SCHEMA}}` | Per-table subsection: name, purpose, and a Markdown column-definition table (Column \| Data Type \| Nullable \| Default \| Key) |
| `{{VIEW_SCHEMA}}` | Per-view subsection: name, purpose, and the view's SQL definition in a ```sql fenced block |
| `{{FUNCTION_LOGIC}}` | Per-function subsection: name, parameters, plain-language logic summary, and the SQL definition in a ```sql fenced block |
| `{{STORED_PROCEDURE_LOGIC}}` | Per-procedure subsection: name, parameters, plain-language logic summary, tables used, and the SQL definition in a ```sql fenced block |
| `{{ENTITY_RELATIONSHIP_DIAGRAM}}` | Mermaid `erDiagram` built from primary/foreign keys discovered in `001-db-schema-extractor` |
| `{{RISKS_AND_RECOMMENDATIONS}}` | Concrete findings: missing keys/indexes, encrypted routines, naming inconsistencies, orphaned objects |

## Procedure
1. Read [DataBase-Document.md](./assets/DataBase-Document.md).
2. For each custom table, render a subsection with its purpose and a column-definition table; mark primary/foreign key columns in the `Key` column.
3. For each custom view, render its purpose plus the full `CREATE VIEW` definition.
4. For each custom function and stored procedure, render its logic summary plus the full definition, grouped under Functions / Stored Procedures respectively.
5. Build the entity-relationship diagram from discovered foreign keys; if none exist, write `No foreign key relationships found between custom tables.`
6. Substitute every placeholder; write `Not determined from source` if unknown.
7. Write the result to `agents.database.output`, where `{{DatabaseName}}` is the database name connected to (the `DB_DATABASE` value in `agents.database.envFile`, resolved at run time).
8. Run `python <common.context.script> database update` to append the change log to the document and rewrite the database context file.