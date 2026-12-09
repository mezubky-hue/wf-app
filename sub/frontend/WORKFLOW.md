# Sub-workflow: Frontend (architecture of the client)

Runs inside stage A5 of [`../../WORKFLOW.md`](../../WORKFLOW.md) when `frontend-depth: rinci`. It inherits the app's settings, cost mode, and decisions; it adds no stack components and no cost. Artifacts are written in `output-language`; instructions stay English.

## Why separate from UX and backend

The UX sub-workflow says what the user sees (design system, wireframes); the backend sub-workflow says what the server does. This one fixes how the client is built from them: routes, components per screen and state, data flow, client state, error behavior, and size and speed budgets, so that no screen, state, API, or error code is left without an owner.

## Contract with the parent

- **Prerequisite:** `UX.md` (A4) and `BLUEPRINT.md` (A3) are done; with the UX sub-workflow, `ux/SISTEM.md` Komponen is the design component list.
- **Artifacts:** `apps/<slug>/frontend/` with `ARSITEKTUR.md` and `EVALUASI.md` (copy from [`templates/`](templates/)).
- **Parent gate:** A5 is done only when `check.py app` passes with both files and every `EVALUASI` check is `lulus`.
- **Stack link:** a framework, library, or service not in `STACK.md` goes back to A2 (K1 again if cost changes). Polling adds requests to the runtime: it is counted against `Kapasitas`.

## Stages

| F | Stage | Artifact | Gate (observable) | Verifier |
|---|---|---|---|---|
| F0 | Routes and components | `ARSITEKTUR.md` Rute, Komponen | Every UX screen has exactly one route; components exist in the structure; the union of component states per screen equals the screen's UX states; every interactive design component is used | script |
| F1 | Data flow and state | `ARSITEKTUR.md` Data, Status, Galat | Every flow API is called from a screen of that flow; cache and polling valid; polling load fits capacity with headroom; client state placed; every API error code has a UI behavior on a screen with an error state | script + independent |
| F2 | Budgets | `ARSITEKTUR.md` Aset, Anggaran, Dukungan | Asset files exist in the structure and sum to at most the asset budget; performance budgets at most the "good" thresholds; support targets with a test method | script + independent |
| F3 | Evaluation | `EVALUASI.md` | F1-F10 all `lulus` with evidence | script + independent |
| F4 | Merge | parent STATE | `check.py app` clean; A5 marked done | operator |

Gate failed: fix the cause, never the gate; at most 2 repair rounds, then escalate.

## Rules

- **One owner per item.** Each UX screen has one route; each state of a screen is rendered by at least one component; each flow API has a call site; each API error code has a UI behavior.
- **Routes:** start with `/`; a screen whose data rows use an API that is not `publik` is `sesi`.
- **Cache and triggers:** `Pemicu` is `muat`, `aksi`, or `interval:<n>detik` (n at least 10, GET APIs only). `Cache` is `tidak`, `sesi`, or `waktu:<n>detik`; only GET APIs may be cached.
- **Polling load (computed):** requests per day = users x 28800 / n for each interval row (assumes 8 active hours per user per day); `(peak + polling) x headroom` must stay within the limit of the `permintaan/hari` row in `Kapasitas`. Users come from the `pengguna:` line of `BRIEF.md` Beban.
- **Client state:** credentials are kept in `memori` or `cookie`; `penyimpanan-lokal` for a credential needs a reason of at least 8 words (readable by any script on the page). An app with a non-public API has a credential row.
- **Errors:** every code in the BLUEPRINT API error lists has a row naming the screen and what the user sees and can do; the screen has an `galat` state.
- **Budgets:** `lcp` at most 2500 ms, `inp` at most 200 ms, `cls` at most 0.1 (Core Web Vitals "good" at the 75th percentile, web.dev). Asset sizes are in kB after compression and sum to at most the `aset-total` budget set by the operator.
- **Measured, not claimed:** budgets are targets until A7 measures them on a real device; the validator checks only that they are stated and within the thresholds.
- **Manual checks** (F10: browser support reviewed and a measurement plan) need the independent verifier or the operator before `lulus`.

## EVALUASI checks

| ID | Check | Reference | Mechanical |
|---|---|---|---|
| F1 | One route per screen; access matches API auth | consistency | yes |
| F2 | Components cover every screen state and exist in the structure | consistency | yes |
| F3 | Every flow API has a call site on a screen of that flow | consistency | yes |
| F4 | Cache and polling valid; polling load within capacity | `STACK.md` Kapasitas | yes |
| F5 | Asset files within the asset budget | budget | yes |
| F6 | Performance budgets within Core Web Vitals "good" | web.dev | yes |
| F7 | Client state placement; credential storage justified | OWASP API2 | yes |
| F8 | Every interactive design component is used | `ux/SISTEM.md` | yes |
| F9 | Every API error code has a UI behavior | consistency | yes |
| F10 | Browser support reviewed; measurement plan for A7 | manual | no |

## Report

At most 8 lines: stages done, routes and components count, polling load versus capacity, asset total versus budget, evidence gaps, and the decision requested.
