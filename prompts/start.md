# Prompts

Passive templates: an agent runs one only when the operator sends it.

## Build an app

```text
Build an app with this repo. Read AGENTS.md, then WORKFLOW.md. Work on ONE app only.

Purpose and users: [...]
Load (users, requests per day, data size): [...]
Fixed choices (layer: name; any layer, optional): [...]
Open layers (agent proposes): [...]
UI/UX wishes (screens, flows, style): [...]
Deploy target and method: [...]
Cost mode: zero | low | full | custom   Budget USD/month: [...]
Sign-up: no credit card yes|no, no phone number yes|no
Unclear points: research facts and best practices with sources, ask me about my intent, never assume silently (gap protocol)
Brief depth: ringkas | rinci (detailed brief sub-workflow: scope, success criteria, computed load)
UX depth: ringkas | rinci (detailed UX sub-workflow)
Backend depth: ringkas | rinci (detailed backend sub-workflow); page size cap (default 100)
Frontend depth: ringkas | rinci (detailed frontend sub-workflow)
UI element preferences (css, komponen, ikon, font, interaksi, grafik; optional, default is no library): [...]
Must / must not: [...]
Mode: checkpoint | auto
Stop at: next decision point
```

## Continue

```text
Continue apps/[slug]. Read STATE.md, run the next stage up to the nearest decision point. My decision: [...]
```

## Refresh facts

```text
Re-verify the facts in apps/[slug]/STACK.md against the official sources, update values and dates, re-run check.py app, and report what changed and whether any cost, capacity, or fixed choice is affected.
```
