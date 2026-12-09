# Sub-workflow: UX (detailed UI/UX as text)

Runs inside stage A4 of [`../../WORKFLOW.md`](../../WORKFLOW.md) when `ux-depth: rinci`. It inherits the app's settings, cost mode, and decisions; it adds no stack components and no cost. Artifacts are written in `output-language`; instructions stay English.

## Contract with the parent

- **Prerequisite:** `UX.md` Layar, Aliran, Navigasi are filled first (they stay the single source of screens and flows).
- **Artifacts:** `apps/<slug>/ux/` with `PENGGUNA.md`, `SISTEM.md`, `WIREFRAME.md`, `EVALUASI.md` (copy from [`templates/`](templates/)).
- **Parent gate:** A4 is done only when `check.py app` passes with all four files and every `EVALUASI` check is `lulus`. K2 (operator) accepts the result.
- **Stack link:** components and tokens here describe what the chosen frontend must implement; a component that needs a library not in `STACK.md` goes back to A2 (K1 again if cost changes).

## Stages

| X | Stage | Artifact | Gate (observable) | Verifier |
|---|---|---|---|---|
| X0 | Users and tasks | `PENGGUNA.md` | At most 3 personas; every task cites a persona and known flows; every flow in `UX.md` is covered by a task | script |
| X1 | Design system | `SISTEM.md` | Color tokens with hex; every text and UI color in a contrast pair whose ratio is computed and meets WCAG 2.2; type scale with `badan` at least 16 px; spacing in multiples of 4; breakpoints with the smallest at most 320; components with states, tokens, targets; motion rule | script + operator |
| X2 | Wireframes | `WIREFRAME.md` | One section per screen in `UX.md`: layout block, components, focus order, responsive notes per breakpoint, state table equal to the screen's states with real copy | script + independent |
| X3 | Evaluation | `EVALUASI.md` | E1-E12 all `lulus` with evidence; mechanical checks agree with the computed results | script + independent |
| X4 | Merge | `UX.md`, parent STATE | `check.py app` clean; K2 requested | operator |

Gate failed: fix the cause, never the gate; at most 2 repair rounds, then escalate.

## Rules

- **Contrast is computed, not eyeballed.** Run `python3 scripts/check.py contrast #RRGGBB #RRGGBB`; write the printed ratio. Normal text needs 4.5, large text and UI parts 3 (WCAG 2.2 SC 1.4.3, 1.4.11). Large text: at least 18 pt, or 14 pt bold (about 24 px, or 18.5 px bold).
- **Targets:** interactive components at least `touch-target` CSS px (default 44; WCAG 2.2 AA minimum is 24).
- **Focus:** every interactive component has `normal` and `fokus` states and a visible focus indicator with 3:1 contrast against adjacent colors (SC 2.4.7, 1.4.11); each screen states its focus order.
- **Reflow:** the smallest breakpoint is at most 320 CSS px wide (SC 1.4.10).
- **Motion:** any animation triggered by interaction has a `prefers-reduced-motion` rule (SC 2.3.3, AAA; adopted as this workflow's default).
- **Not color alone:** errors carry text and an icon or label, not only color (SC 1.4.1).
- **Copy is real:** empty and error states contain the actual message text in `output-language`, never placeholders.
- **Wireframes** are text layouts in a fenced block; do not start lines with `|` (tables use it). Use brackets for controls, for example `[ Simpan ]`.
- **Manual checks** (labels, alt text, language, cognitive walkthrough, error not color-only) need the independent verifier or the operator before `lulus`; write what was checked as evidence.

## EVALUASI checks

| ID | Check | Reference | Mechanical |
|---|---|---|---|
| E1 | Text contrast | WCAG 1.4.3 | yes |
| E2 | UI component and focus contrast | WCAG 1.4.11 | yes |
| E3 | Touch target size | WCAG 2.5.8, setting `touch-target` | yes |
| E4 | Visible focus state on interactive components | WCAG 2.4.7 | yes |
| E5 | Form fields have visible labels and instructions | WCAG 3.3.2 | no |
| E6 | Logical focus order per screen | WCAG 2.4.3 | yes (presence) |
| E7 | Errors identified in text, not color alone | WCAG 1.4.1, 3.3.1 | no |
| E8 | Text alternatives for non-text content | WCAG 1.1.1 | no |
| E9 | Reflow at 320 CSS px | WCAG 1.4.10 | yes |
| E10 | Motion can be reduced | WCAG 2.3.3 | yes |
| E11 | Language of the page declared | WCAG 3.1.1 | no |
| E12 | Cognitive walkthrough: every flow finishes without dead ends | heuristic | no |

Mechanical checks are verified against the artifacts; a `lulus` that the computation contradicts is an error. Manual ones rely on evidence and the verifier.

## Report

At most 8 lines: stages done, contrast pairs and lowest ratio, components count, evidence gaps, and the decision requested.
