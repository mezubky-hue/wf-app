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

## This repo's own design choices

- Mechanical cost gate (controls, estimate, headroom), traceability of capacity limits to cited fact numbers, and orphan checks are workflow controls chosen for verifiability.
- The fact cache in `catalog/facts.md` is a convenience; freshness is enforced by date.
