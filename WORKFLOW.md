# WORKFLOW: App Builder

Input: an operator brief (purpose, fixed choices, deploy target, cost mode). Output: a verified plan and a built, tested, deployed app. Each decision traces to the brief or to a sourced fact; nothing rests on remembered limits.

## Principles

1. **Operator first.** Fixed choices in the brief are kept; conflicts are reported with options, never overridden.
2. **Facts, not examples.** Limits, prices, policies, and commands are fetched from official sources with URL and date ([`AGENTS.md`](AGENTS.md#facts-over-examples)).
3. **Cost is a gate.** The cost mode is enforced mechanically: control per component, capacity headroom, monthly estimate.
4. **Text-first design.** UI/UX is specified as screens, states, flows, and navigation before code.
5. **Traceable.** Flow, API, slice, and gate link to each other; orphans fail the check.
6. **Minimal context, short reports.** Load the current stage's artifact only; report in at most 8 lines.

## Settings and modes

[`config/defaults.md`](config/defaults.md); override per app in the `BRIEF.md` front matter. Cost modes: `zero`, `low`, `full`, `custom` ([`docs/method.md`](docs/method.md#cost-modes)). `mode: checkpoint` (default): the operator decides K1-K3. `mode: auto`: the agent decides K1-K2 inside brief and cost mode, tagged `auto`; K3, cost increases, and all outward actions stay operator-only.

## Stages

| A | Stage | Artifact | Gate (observable) | Verifier | Decision |
|---|---|---|---|---|---|
| A0 | Brief | `BRIEF.md` | Purpose, load assumptions, fixed choices (`lapisan: nama`), open layers, deploy target, limits filled; every gap logged in `CELAH.md` (none `terbuka` above low impact); settings valid; with `brief-depth: rinci` the brief sub-workflow passes (scope, measurable success, assumptions, computed load) | script | - |
| A1 | Facts | `STACK.md` Fakta | Every fact has URL and access date within `fact-max-age-days`, or is marked `belum-terverifikasi`; sign-up facts (`*-signup`) recorded for every free component when `no-card` or `no-phone` is yes | script + independent | - |
| A2 | Stack | `STACK.md` Komponen, Kapasitas, Risiko, Alasan | Fixed choices present; cost mode rules pass; every limit traces to a fact; headroom met | script + operator | K1 |
| A3 | Blueprint | `BLUEPRINT.md` | Multi-file structure; data, API (id, method, auth), secret names only; with `backend-depth: rinci` the backend sub-workflow passes (data model and sizing, API contract, security, evaluation) | script | - |
| A4 | UX text | `UX.md` | Screens with states; flows linked to screens and API; navigation reaches every screen; with `ux-depth: rinci` the UX sub-workflow passes (users, design system with computed contrast, wireframes, evaluation) | script + operator | K2 |
| A5 | Plan | `DEPLOY.md`, `BUILD.md` Irisan | Production environment with sourced commands; rollback; smoke checks; every flow has a slice; with `frontend-depth: rinci` the frontend sub-workflow passes (routes, components, data flow, budgets, evaluation) | script | - |
| A6 | Build | code in the app repo, `BUILD.md` Irisan | Every slice `done` with its test passing | script + independent | - |
| A7 | Verify | `BUILD.md` Gerbang | Gates tes, build, biaya, rahasia, smoke all `lulus` with evidence | script + independent | - |
| A8 | Release | `STATE.md`, `BRIEF.md` status | All stages done; K3 recorded by the operator; deploy only on explicit approval | operator | K3 |

Gate failed: fix the cause; never change the gate. At most 2 repair rounds per gate, then escalate to the operator.

## Decisions (operator)

- **K1** after A2: accept stack, cost, and capacity. Required again if a later change raises cost or replaces a fixed choice.
- **K2** after A4: accept blueprint and UX text.
- **K3** after A7: approve release and deploy (`rilis disetujui`). Always the operator.

## Procedure

- **A0** Create `apps/<slug>/` from [`templates/`](templates/). Ask at most 3 questions about purpose, load, fixed choices, deploy target, and cost mode; anything still unclear follows the gap protocol in [`AGENTS.md`](AGENTS.md) (research facts and practices, ask about intent) and is logged in `CELAH.md`; `BRIEF.md` Terbuka lists only layers left to the agent.
- **A1** For every provider the brief or the agent will use, fetch the official pricing, limits, and policy pages in this run. Copy still-fresh rows from [`catalog/facts.md`](catalog/facts.md) only if their date is within `fact-max-age-days`; re-fetch otherwise. Record unavailable facts as `belum-terverifikasi`. Check terms that affect fit (commercial use, inactivity pause, region) and the sign-up requirements (card, phone) of every free component; candidates that fail `no-card` or `no-phone` are replaced or reported to the operator.
- **A2** Choose components per layer, keeping fixed choices. Answer Kebutuhan for every layer (`ya` or `tidak`, with its origin or reason; one component is fine when one layer is needed). Fill Komponen (plan, cost control, USD per month), Kapasitas (estimated peak versus verified limit), Risiko (including cost traps and unspecified overage behavior), and Alasan (rejected options and why). Run `python3 scripts/check.py app apps/<slug>`.
- **A3** Define the file structure (several files, not a single file), data entities, API endpoints, and secret names.
- **A4** Write UX as text ([`docs/method.md`](docs/method.md#ux-as-text)): screens, states, flows with error paths, navigation, style, accessibility. Choose UI elements from [`catalog/elemen.md`](catalog/elemen.md) (default: no library; operator preferences binding) in `ux/SISTEM.md` Elemen.
- **A5** Write the deploy plan with exact commands copied from official docs or verified with the CLI's help, plus rollback, smoke checks, and cost monitoring. Split flows into slices with tests.
- **A6** Build slice by slice from flows, test first where practical. Commit small. Keep secrets out of the repo. Write the app `README.md` from `templates/README.md`: limits and performance estimate first ("Batasan dan estimasi").
- **A7** Run gates: tes, build, biaya (the app check itself), rahasia, smoke. Record command, result, and evidence.
- **A8** Present the release summary. Only after K3 and explicit approval: deploy, run smoke checks on production, record the result, set `status: rilis`.

## Sub-workflows

A sub-workflow runs inside one parent stage, inherits the app's settings, cost mode, and decisions, writes its artifacts under `apps/<slug>/<name>/`, and its gate becomes part of the parent gate. It adds no stack components or cost; anything that would goes back to A2. Available: **Brief** ([`sub/brief/WORKFLOW.md`](sub/brief/WORKFLOW.md)), enabled by `brief-depth: rinci`, runs inside A0; **UX** ([`sub/ux/WORKFLOW.md`](sub/ux/WORKFLOW.md)), enabled by `ux-depth: rinci`, runs inside A4; **Backend** ([`sub/backend/WORKFLOW.md`](sub/backend/WORKFLOW.md)), enabled by `backend-depth: rinci`, runs inside A3; **Frontend** ([`sub/frontend/WORKFLOW.md`](sub/frontend/WORKFLOW.md)), enabled by `frontend-depth: rinci`, runs inside A5.

## Changes after K1

A new component, a plan change, or a limit change repeats A1-A2 for the affected part and needs K1 again if cost or fixed choices change.

## Done

All stages `done`, K1-K3 recorded, gates `lulus` with evidence, `check.py app` clean as of today. Not a guarantee that the product will succeed.
