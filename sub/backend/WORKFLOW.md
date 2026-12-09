# Sub-workflow: Backend (API contract, data, security)

Runs inside stage A3 of [`../../WORKFLOW.md`](../../WORKFLOW.md) when `backend-depth: rinci`. It inherits the app's settings, cost mode, and decisions; it adds no stack components and no cost. Artifacts are written in `output-language`; instructions stay English.

## Contract with the parent

- **Prerequisite:** `STACK.md` is accepted (K1) and `BLUEPRINT.md` Struktur, Data, API, Rahasia are filled first; they stay the single source of endpoint id, method, path, auth, entities, and secret names. The backend files add detail and must agree with them.
- **Artifacts:** `apps/<slug>/backend/` with `DATA.md`, `API.md`, `KEAMANAN.md`, `EVALUASI.md` (copy from [`templates/`](templates/)).
- **Parent gate:** A3 is done only when `check.py app` passes with all four files and every `EVALUASI` check is `lulus`.
- **Stack link:** a mechanism that needs a component, plan, or capacity not in `STACK.md` (a rate limiter that stores counters, a queue, a cache) goes back to A2 and needs K1 again if cost changes. Counters and logs written to a store count against that store's limits in `Kapasitas`.
- **UX link:** every endpoint is used by a flow in `UX.md`, and every API a flow cites exists here.

## Stages

| B | Stage | Artifact | Gate (observable) | Verifier |
|---|---|---|---|---|
| B0 | Data model | `DATA.md` Kolom, Kunci | Entities, columns, and indexes equal `BLUEPRINT.md` Data; every entity has a primary key; relations resolve to a primary key | script |
| B1 | Sizing and migration | `DATA.md` Ukuran, Migrasi, Cadangan | Estimated MB computed from rows and bytes per row; total at most the `Kapasitas` peak in MB; migration files exist in the structure with a way back; backup and restore described | script + independent |
| B2 | API contract | `API.md` Kontrak, Masukan | One row per endpoint; idempotency matches the method; rate limit on every endpoint; list endpoints paged within `page-max`; error codes complete and equal to `BLUEPRINT.md`; every input bounded | script |
| B3 | Security | `KEAMANAN.md` | Roles, access matrix, object checks, OWASP API Top 10 2023 each addressed, policy, secrets with rotation, logging | script + independent |
| B4 | Evaluation | `EVALUASI.md` | B1-B12 all `lulus` with evidence | script + independent |
| B5 | Merge | parent STATE | `check.py app` clean; A3 marked done | operator |

Gate failed: fix the cause, never the gate; at most 2 repair rounds, then escalate.

## Rules

- **One source per fact.** Endpoint id, method, path, auth, and the error list live in `BLUEPRINT.md`; `API.md` must not contradict them. Roles live only in `KEAMANAN.md`.
- **Methods:** `GET`, `PUT`, and `DELETE` are idempotent (RFC 9110 section 9.2.2). `POST` is not: mark it `tidak`, or `kunci` when the client sends an idempotency key you honor. `PATCH` is not defined idempotent: state which it is.
- **Errors:** 401 when auth is not `publik`; 403 when there is more than one role; 404 when the path has a parameter; 400 when the endpoint takes input; 429 on every endpoint (RFC 6585 section 4; the response may carry `Retry-After`); 500 always. Codes in `API.md` equal the `BLUEPRINT.md` Galat list.
- **Bounded input:** every text field has `maks <n>`; every integer has `min..maks`; list endpoints return at most `page-max` items per page.
- **Object-level checks:** an endpoint with a path parameter and auth other than `publik` states how ownership or access to that object is checked. "All objects belong to one tenant" is a valid answer only when stated.
- **Secrets:** names only; names in `KEAMANAN.md` equal `BLUEPRINT.md` Rahasia; every secret has a rotation plan. No wildcard CORS when any endpoint is not `publik`.
- **Threat coverage:** all ten OWASP API Security Top 10 2023 risks appear with a status and a control of at least six words. A risk may be `tidak-berlaku` only with the reason stated, and never API1 or API2 when an endpoint needs them, API4 or API9 at all, or API5 when there is more than one role.
- **Manual checks** (B12 failure behavior and logging, the quality of every control text) need the independent verifier or the operator before `lulus`.

## EVALUASI checks

| ID | Check | Reference | Mechanical |
|---|---|---|---|
| B1 | API contract matches BLUEPRINT (ids, errors) | consistency | yes |
| B2 | Authentication, roles, and function-level access covered | OWASP API2, API5 | yes |
| B3 | Object-level authorization stated per parameterized endpoint | OWASP API1 | yes |
| B4 | Input validated and bounded | OWASP API3 | yes |
| B5 | Resource consumption limited: rate and page size | OWASP API4 | yes |
| B6 | Error contract complete | RFC 6585 | yes |
| B7 | Method semantics and idempotency | RFC 9110 | yes |
| B8 | Data model integrity: keys, relations, indexes | consistency | yes |
| B9 | Data size within capacity from A2 | `STACK.md` Kapasitas | yes |
| B10 | Secrets, CORS, transport, limiter component | OWASP API8 | yes |
| B11 | Migration with way back and backup described | presence only | yes (presence) |
| B12 | Behavior at limits and logging reviewed | `STACK.md` Risiko | no |

Mechanical checks are verified against the artifacts; a `lulus` that the computation contradicts is an error. B11 only proves the text exists; a restore test belongs to A7. Manual ones rely on evidence and the verifier.

## Report

At most 8 lines: stages done, endpoint count, estimated MB versus capacity, OWASP risks marked `tidak-berlaku` with reasons, evidence gaps, and the decision requested.
