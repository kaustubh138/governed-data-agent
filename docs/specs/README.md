# Piece Specifications

This folder holds one specification for each piece of the product. A specification states what the piece must do, and how that is proved, before any code is written.

**MUST**, **SHOULD** and **MAY** have the meanings given in the [coding standards](../conventions.md#requirement-levels).

## Scope

- Every piece listed in section 8 of the [product specification](../spec.md) MUST have a page here before its code is written.
- Set-up work, such as loading demo data, containers, CI and tools, MUST NOT have one.
- Where a page and the product specification disagree, the product specification applies.

## File Names

A page MUST be named `<stage>.<piece>-<name>.md`, in lower case, with hyphens between words. Example: `1.1-access-control.md`.

## Required Sections

Every page MUST contain these sections, in this order:

| Section | Contents |
|---|---|
| Header | stage, piece, status, approval date, and the pieces it depends on |
| 1. Purpose | what the piece delivers, and why it is needed |
| 2. Scope | what is included, and what is excluded |
| 3. Requirements | numbered `R1`, `R2` and so on, with the product rules each one builds, such as `S7` |
| 4. Design choices | each choice, with its reason |
| 5. Acceptance tests | numbered `T1`, `T2` and so on, each naming the requirement it proves |
| 6. Dependencies | new packages and services |
| 7. Completion | the conditions for calling the piece done |

Every requirement MUST be proved by at least one acceptance test. One that can't be tested automatically MUST say who checks it, and how.

## Status

| Status | Meaning | Code may be written |
|---|---|---|
| **Draft** | The page is being written or changed | No |
| **Approved, not started** | The owner has approved the page | No |
| **Approved, in progress** | The owner has approved the start of work | Yes |
| **Done** | The owner has approved the code, and it is committed | Only through a new draft |

- Only the owner can approve a page or the start of work.
- Changing an approved page MUST return it to **Draft**.
- Only one page SHOULD be **Approved, in progress** at a time.

## Index

| Page | Status |
|---|---|
| 1.1 Access control | Not written |
| 1.2 Schema and definitions | Not written |
| 1.3 SQL step | Not written |
| 1.4 Answer | Not written |
| 1.5 Web page | Not written |
| 1.6 Deployment | Not written |
