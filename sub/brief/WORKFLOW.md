# Sub-workflow: Brief (scope, success, computed load)

Runs inside stage A0 of [`../../WORKFLOW.md`](../../WORKFLOW.md) when `brief-depth: rinci`. The brief is the foundation: every later number and choice traces to it. This sub-workflow turns the free-text brief into scope, measurable success criteria, assumptions with owners, and a load model that is computed, so that capacity in `STACK.md` and data size in `backend/DATA.md` can be checked against it instead of being guessed. Artifacts are written in `output-language`; instructions stay English. It adds no stack components and no cost.

## Contract with the parent

- **Artifacts:** `apps/<slug>/brief/` with `LINGKUP.md`, `BEBAN.md`, `EVALUASI.md` (copy from [`templates/`](templates/)); `BRIEF.md` stays the entry point and keeps its sections.
- **Parent gate:** A0 is done only when `check.py app` passes with all three files and every `EVALUASI` check is `lulus`. The operator confirms the open assumptions (R10).
- **Downstream links:** once they exist, `STACK.md` Kapasitas Puncak must be at least the computed load, and `backend/DATA.md` rows and bytes must cover the computed data growth. A later stage that contradicts the brief is an error, or a change to the brief with the operator's decision.

## Stages

| R | Stage | Artifact | Gate (observable) | Verifier |
|---|---|---|---|---|
| R0 | Users and scope | `LINGKUP.md` Pengguna, Lingkup | User ids with counts; scope items in, out, or later, with a reason for every out and later item | script + operator |
| R1 | Success and constraints | `LINGKUP.md` Keberhasilan, Kendala, Asumsi | At least 2 measurable criteria (number, unit, how to measure); a cost constraint naming the cost mode; every assumption has impact, who verifies, and status; none `terbuka` with impact `tinggi` | script + operator |
| R2 | Load model | `BEBAN.md` | Parameters, actions, and totals; stated totals equal the computed ones; users match `BRIEF.md` and `LINGKUP.md` | script |
| R3 | Capacity link | `BEBAN.md` Turunan | Each derived metric names a `STACK.md` Kapasitas row; when A2 exists, its Puncak is at least the computed load | script |
| R4 | Evaluation | `EVALUASI.md` | R1-R10 all `lulus` with evidence | script + independent |
| R5 | Merge | parent STATE | `check.py app` clean; A0 marked done | operator |

Gate failed: fix the cause, never the gate; at most 2 repair rounds, then escalate.

## Rules

- **Computed load.** For each metric: `users x sum(per-user per day x column of the action) x peak factor` (rounded up). New rows per day use no peak factor. Data size in MB is `new rows per day x bytes per row x 365 x years / 1e6`. Parameters are the operator's numbers or reference an assumption id; the arithmetic is the validator's.
- **Capacity link:** the Turunan row names an exact Kapasitas `Metrik`; its unit must be `permintaan/hari` (requests), `baris/hari` (rows read or written), or a size unit (MB, GB, MiB, GiB). Every Kapasitas row with such a unit must appear in Turunan.
- **Data link:** `backend/DATA.md` rows (sum of Baris puncak) must be at least the new rows over the horizon, and bytes per row at least the parameter.
- **Scope:** at least one item in and one out; each item `masuk`, `keluar`, or `nanti`. Out-of-scope items are written down on purpose, to stop silent growth. (Heuristic of this workflow, not a standard.)
- **Success criteria** are numbers with units and a way to measure. "Fast" is not a criterion; "list opens in at most 2 seconds on a mid-range phone, measured in A7" is.
- **Assumptions:** `Dampak` is `rendah`, `sedang`, or `tinggi`; `Verifikasi` is `operator`, `riset`, or `uji`; `Status` is `terbuka` or `terkonfirmasi`. A `tinggi` assumption must be confirmed before A0 is done.
- **Cost constraint:** a `biaya` row in Kendala names the effective cost mode (`zero`, `low`, `full`, or `custom`) so the brief and the settings cannot drift apart.
- **Manual checks:** R8 (fixed choices plausible for the load), R9 (an independent reader can restate purpose and scope), R10 (operator confirmed the assumptions) need the independent verifier or the operator before `lulus`.

## EVALUASI checks

| ID | Check | Reference | Mechanical |
|---|---|---|---|
| R1 | Users consistent across BRIEF, LINGKUP, and BEBAN | consistency | yes |
| R2 | Scope has in and out items with reasons | heuristic | yes |
| R3 | Success criteria measurable | heuristic | yes |
| R4 | Constraints and assumptions complete; cost constraint matches the cost mode | consistency | yes |
| R5 | Load totals equal their computed values | arithmetic | yes |
| R6 | Capacity in STACK at least the computed load | `STACK.md` Kapasitas | yes |
| R7 | Data size and rows in backend DATA cover the growth | `backend/DATA.md` | yes |
| R8 | Fixed choices plausible for the load | manual | no |
| R9 | An independent reader restates purpose and scope correctly | manual | no |
| R10 | Operator confirmed the assumptions | manual | no |

## Report

At most 8 lines: stages done, users, computed load per day versus capacity, open assumptions with impact, evidence gaps, and the decision requested.
