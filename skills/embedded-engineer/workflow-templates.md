# Embedded engineer — workflow templates

Use these short templates during real sessions. Keep them small; fill only what
matters.

For the shared sequence and decision logic, use
the separately qualified collaboration/workflow owner (see
dependency-notes.md#task-scoped-external-guidance). This file is only the compact
fill-in layer.

## Proof ladder

Use the cheapest proof that answers the question:

1. local/static checks
2. bench/runtime proof
3. GitHub CI when the repo has meaningful checks
4. Foundries/OTA proof only when shipped/deployed behavior is the question

Do not skip to a slower proof class unless the cheaper one cannot answer it.

## Remote-debug preflight

- Target: board / host / active image
- Goal: what behavior are we trying to prove or disprove?
- Baseline: known-good state or current suspect state
- Checks: identity, key service/container health, relevant logs/metrics
- Restore path: how to undo the next risky change

## Hotpatch-to-commit checklist

- What changed on the board?
- What files/env/source should reflect that change in git?
- What still differs between board state and tracked source?
- What evidence proved the hotpatch helped?
- Has the source version of the fix been captured before we move to CI?

## CI gate checklist

- What proof class are we in now?
- Do we already have enough bench proof to justify a build?
- Is GitHub CI required for this repo, or only advisory?
- Is the source version of the fix captured locally?
- Is this the smallest Foundries-triggering change path?
- What proof do we still need that only CI/OTA can answer?
- Is the user asking for factory proof now?

## Close-out template

- Target:
- Baseline:
- Change:
- Proof:
- Not proved:
- Restore path:

Optional when useful:

- Board-only deltas still present:
- Source state / commit state:
- Evidence path:
- Next gate:
- Next step:

## Timing review

- Loop used: local / bench / GitHub CI / Foundries
- Expected duration:
- Actual duration:
- Slow step:
- Faster path next time:
