# Method

Rules for A1-A5. Agent-facing; write artifacts in `output-language`.

## Fact protocol

1. Fetch the provider's official pricing, limits, quotas, and terms pages. Prefer docs over marketing pages when they differ; note conflicts.
2. Record one row per fact: `ID | Fakta | Nilai | Sumber | Diakses`. `Nilai` holds plain digits for numbers (no separators); units go in the `Fakta` text.
3. Behavior at a limit matters as much as the limit: hard stop, throttle, pause, or automatic billing. If a page does not say, record that (`belum-dirinci`) and treat it as a risk.
4. Terms that gate use count as facts: commercial use, inactivity pause, regional availability, card required, auto-upgrade.
5. A resource can have several limits on different pages (pricing versus limits or quotas pages). Collect all of them and use the most restrictive one for capacity; record the others.
6. Fresh means access date within `fact-max-age-days`. Stale or unverifiable facts cannot back a cost or capacity claim.

## Sign-up requirements

Settings `no-card` and `no-phone` (default `yes`) apply to every `gratis` component (paid components need a card by nature and are exempt). Each such component cites a sign-up fact `<provider>-signup` whose value is `kartu=<ya|tidak|belum-dirinci>;hp=<ya|tidak|belum-dirinci>`. `tidak` requires an explicit statement or a full sign-up procedure without the item; otherwise `belum-dirinci`, which fails the constraint. Community reports are not official sources and are labeled as such. When the source is silent, the operator can sign up once and confirm: a fact with source `operator-konfirmasi` and a date is accepted for `-signup` facts only, and ages like any fact. Set `no-card: no` or `no-phone: no` in the brief to relax a constraint.

## Cost modes

| Mode | Rule |
|---|---|
| zero | Every component costs 0 USD per month; plans are `gratis` or `mandiri` (self-run, open source, no vendor bill). Every `gratis` component has cost control `batas-keras`, `jeda-otomatis`, or `tanpa-kartu`, each backed by a cited fact |
| low | Sum of USD per month at most `budget-usd`; `gratis` components must have some cost control other than `tidak-ada` |
| full | No cap; the estimate is still reported |
| custom | Per-layer rules written in the brief; `budget-usd` and headroom still apply |

Cost controls: `batas-keras` (service stops at the limit), `jeda-otomatis` (service pauses), `tanpa-kartu` (no payment method on the account and a paid plan needs an explicit operator action), `hanya-peringatan` (alerts only; not enough for zero), `tidak-ada`, `tidak-berlaku` (self-run).

## Capacity

Row: `Metrik | Puncak | Batas | Satuan | Fakta`. `Puncak` is the estimated peak from the brief's load assumptions (state the arithmetic in `Alasan`); `Batas` must equal a number in the cited fact's `Nilai`. `Puncak` above `Batas` is an error (not enforced in `full`). A ratio `Batas / Puncak` below `headroom` is allowed but is disclosed as `ketat` in the app's `README.md`. Use the same unit and period in `Puncak` and `Batas`.

## Stack selection

Per layer (frontend, runtime, data, cache, storage, auth, queue, realtime, ci-cd, observabilitas): keep fixed choices; `Kebutuhan` in `STACK.md` answers each layer `ya` or `tidak` first; a layer answered `tidak` gets no component, and one component is a complete stack when only one layer is needed. For open layers prefer the fewest components that meet the brief, native integrations, and fewer vendors. Compare at least two candidates for each open data or runtime layer in `Alasan` using verified facts only. Examples of providers in any file are illustrations, not a closed list.

## UI elements

[`catalog/elemen.md`](../catalog/elemen.md) lists options per category (css, komponen, ikon, font, interaksi, grafik). Each category has a no-dependency option, which is the default; a library is chosen only from an operator preference, an in-scope item, or a recorded gap, and its facts (delivery, license, maintenance status) are cited from official pages. The choice is written in `ux/SISTEM.md` Elemen and drives the design system tokens.

## App README

At A6 the app gets a `README.md` whose first section is "Batasan dan estimasi": a table with one row per Kapasitas metric (estimated peak, limit, share used, `aman` or `ketat`, what happens past the limit) and an "Estimasi kinerja" section. The numbers are computed from STACK and checked by `check.py`.

## UX as text

- With `ux-depth: rinci`, the detailed [UX sub-workflow](../sub/ux/WORKFLOW.md) adds users and tasks, a design system, wireframes, and an accessibility evaluation; `UX.md` stays the source of screens and flows.
- With `backend-depth: rinci`, the [backend sub-workflow](../sub/backend/WORKFLOW.md) adds a data model with computed sizing, an API contract, and a security matrix; `BLUEPRINT.md` stays the source of ids, methods, paths, auth, entities, and secret names.
- With `frontend-depth: rinci`, the [frontend sub-workflow](../sub/frontend/WORKFLOW.md) maps every screen, state, flow API, and API error code to a route, component, call site, or UI behavior, and sets size and speed budgets.
- With `brief-depth: rinci`, the [brief sub-workflow](../sub/brief/WORKFLOW.md) adds scope, measurable success criteria, assumptions with owners, and a computed load model that `STACK.md` Kapasitas and `backend/DATA.md` must cover.
- **Gaps** (`CELAH.md`): each unclear point is `fakta`, `praktik`, or `niat`. Facts and practices are researched with cited sources; intent is asked, never researched. Defaults are allowed only at low impact and stay `terbuka` until the operator confirms.
- **Screens** (`S1..`): purpose, elements, states. States include at least `normal` and `galat`; add `kosong` and `memuat` where data loads.
- **Flows** (`U1..`): at least 3 steps joined with `->`, the screens involved, the API calls (`A..` or `-`), and the error path.
- **Navigation:** every screen except the entry is the target of some transition.
- **Gaya:** layout, hierarchy, tone, density in a few lines. **Aksesibilitas:** keyboard, contrast, labels, target size.
- Key messages (empty, error, success) are written in `output-language` in the screen's elements.

## Blueprint

Structure is a tree of several files (config, source, assets, migrations, tests), not a single file. Data lists entities, columns, relations, indexes. API rows: `A1..`, method, path, auth (`publik`, `sesi`, `token`, `admin`), input, output, errors. Secrets: names only (`UPPER_SNAKE`), where used, where stored.

## Deploy plan

Environments: `lokal`, `pratinjau` (optional), `produksi`. Each command row cites its source (official docs URL with access date, or `bantuan-cli` if verified with the CLI's help in this run). Also: ordered steps (migrations before code), rollback, at least 3 smoke checks, and cost monitoring (where to watch usage and who acts at what threshold).

## Build and verify

One slice per flow minimum, each with a test. Gates: `tes`, `build`, `biaya` (`python3 scripts/check.py app apps/<slug>`), `rahasia` (no secret in repo; the check scans), `smoke` (against the deployed or preview URL). Evidence is a command result, not a claim.
