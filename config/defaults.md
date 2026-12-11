# Defaults

Global settings. Override per app in the `BRIEF.md` front matter (same key). Hard limits in [`../AGENTS.md`](../AGENTS.md) are not settings.

| Key | Default | Options | Effect |
|---|---|---|---|
| output-language | id | code | Language of human-facing artifacts (ISO 639-1); instructions stay English |
| mode | checkpoint | checkpoint, auto | checkpoint: operator decides K1-K3. auto: agent decides K1-K2 inside the brief and cost mode (tagged auto); K3, cost increases, and any outward action stay operator-only |
| cost-mode | zero | zero, low, full, custom | zero: every component costs 0 and cannot bill automatically. low: estimated monthly total at most `budget-usd`. full: no cap, estimate still reported. custom: per-layer rules written in the brief |
| budget-usd | 0 | int 0-100000 | Monthly cap in USD for low and custom; zero uses 0 |
| fact-max-age-days | 30 | int 1-365 | Maximum age of a fact's access date when used |
| headroom | 2 | int 1-100 | Ratio of a verified limit to the estimated peak at or above which README.md reports a metric `aman`; below it the metric is `ketat`, which is disclosed in the README and not blocked (a peak above the limit is still an error unless cost-mode is full) |
| no-card | yes | yes, no | yes: every `gratis` component must cite a sign-up fact with `kartu=tidak` (no credit card needed to sign up) |
| no-phone | yes | yes, no | yes: every `gratis` component must cite a sign-up fact with `hp=tidak` (no phone number needed to sign up) |
| brief-depth | ringkas | ringkas, rinci | ringkas: only `BRIEF.md`. rinci: also the brief sub-workflow in `apps/<slug>/brief/` ([`sub/brief/WORKFLOW.md`](../sub/brief/WORKFLOW.md)): scope, measurable success, assumptions, and a computed load model |
| ux-depth | ringkas | ringkas, rinci | ringkas: only `UX.md` (screens, flows, navigation). rinci: also the UX sub-workflow in `apps/<slug>/ux/` ([`sub/ux/WORKFLOW.md`](../sub/ux/WORKFLOW.md)) |
| backend-depth | ringkas | ringkas, rinci | ringkas: only `BLUEPRINT.md` (data, API, secrets). rinci: also the backend sub-workflow in `apps/<slug>/backend/` ([`sub/backend/WORKFLOW.md`](../sub/backend/WORKFLOW.md)) |
| frontend-depth | ringkas | ringkas, rinci | ringkas: no frontend architecture file. rinci: also the frontend sub-workflow in `apps/<slug>/frontend/` ([`sub/frontend/WORKFLOW.md`](../sub/frontend/WORKFLOW.md)) |
| page-max | 100 | int 1-1000 | Maximum page size of list endpoints in the backend sub-workflow |
| touch-target | 44 | int 24-64 | Minimum size in CSS px of interactive components (WCAG 2.2 AA requires 24; 44 is the enhanced level and this workflow's default) |
