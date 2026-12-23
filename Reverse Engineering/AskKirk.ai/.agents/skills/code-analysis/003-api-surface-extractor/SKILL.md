---
name: 003-api-surface-extractor
description: 'Step 3 of the Code Analysis pipeline. Extracts HTTP endpoints from ASP.NET controllers in the non-test projects of the inventory. Use when populating the public API surface table for the architecture document.'
user-invocable: false
---

# API Surface Extractor

## When to Use
After [001-repo-scanner](../001-repo-scanner/SKILL.md), when the endpoints table (`{{API_ENDPOINTS_TABLE}}`) needs to be populated.

## Procedure
1. In every non-test project of the inventory, locate classes annotated with `[ApiController]` or inheriting `ControllerBase`, in any folder.
2. Read class-level `[Route(...)]` and action-level `[HttpGet/Post/Put/Delete/Patch]`.
3. Combine route templates, resolve the `[controller]` token, and capture parameters and return types.
4. Record `[Authorize]`/`[AllowAnonymous]`, API-versioning attributes, and every compile-symbol gate (`#if`) around them. For each symbol, check whether the owning project's `DefineConstants` defines it, and report the effective result.
5. Emit a normalized endpoint list: `{ method, route, controller, action, requestType, responseType, authAttributes }`.

## Output
The endpoint list feeding the `{{API_ENDPOINTS_TABLE}}` placeholder.
