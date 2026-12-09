# Techniques and sources

Accessed 2026-12-07. Paraphrased; verify at the source.

| Technique | Used in | Point | Source |
|---|---|---|---|
| Cost visibility before choice | A1-A2 | Provider pages state free-tier quotas, paid prices, and sometimes the behavior at a limit; the plan must use these, not memory | https://developers.cloudflare.com/workers/platform/pricing/ |
| Hard-stop versus overage | A2 | Netlify's free plan pauses at its credit limit; other providers throttle or pause on inactivity; Atlas throttles M0 over limits | https://www.netlify.com/pricing/ |
| Throttle at limit | A2 | M0 clusters are throttled over their limits and pause after 30 idle days | https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/ |
| CLI-first deploy | A5 | Wrangler commands and config keys documented per command page | https://developers.cloudflare.com/workers/wrangler/commands/workers/ |

| Sign-up requirement evidence | A1 | Provider pages rarely state phone requirements; explicit statements (for example "no credit card required") and enumerated sign-up procedures are the usable evidence | https://developers.cloudflare.com/fundamentals/account/create-account/ |
| Zero-cost patterns | catalog/stacks.md | Free-tier limits and sign-up facts per provider collected from official pages | https://firebase.google.com/pricing |

| Contrast ratios | UX sub-workflow | Normal text 4.5:1, large text 3:1 (large: 18 pt or 14 pt bold), UI components and focus indicators 3:1; thresholds are not rounded | https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html |
| Non-text contrast | UX sub-workflow | UI components, states, and focus indicators need 3:1 against adjacent colors | https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html |
| Target size | UX sub-workflow | 24 by 24 CSS px at AA, 44 by 44 at the enhanced level (this workflow's default) | https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html |
| Reflow | UX sub-workflow | Content reflows at 320 CSS px width without two-dimensional scrolling | https://www.w3.org/WAI/WCAG22/Understanding/reflow.html |
| Motion from interactions | UX sub-workflow | Interaction-triggered motion can be disabled; `prefers-reduced-motion` is a sufficient technique | https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html |
| Relative luminance | check.py contrast | WCAG 2.2 glossary: coefficients 0.2126, 0.7152, 0.0722 and linearization threshold 0.04045 | https://www.w3.org/TR/WCAG22/ |

| API risks | Backend sub-workflow | OWASP API Security Top 10 2023: ten risks API1-API10, each addressed in `KEAMANAN.md` with the exact title | https://owasp.org/API-Security/editions/2023/en/0x11-t10/ |
| Idempotent methods | Backend sub-workflow | PUT, DELETE, and safe methods are idempotent; POST is not | https://www.rfc-editor.org/rfc/rfc9110.html |
| Rate limiting status | Backend sub-workflow | 429 Too Many Requests; the response may include Retry-After | https://www.rfc-editor.org/rfc/rfc6585.html |

| Core Web Vitals | Frontend sub-workflow | "Good" at the 75th percentile: LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less | https://web.dev/articles/vitals |

## This repo's own design choices

- Mechanical cost gate (controls, estimate, headroom), traceability of capacity limits to cited fact numbers, and orphan checks are workflow controls chosen for verifiability.
- The fact cache in `catalog/facts.md` is a convenience; freshness is enforced by date.
