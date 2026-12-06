# Embedded engineer — session tuning

Use this after a meaningful embedded session to tune skill behavior from real
usage instead of theory. Keep it tiny.

## When to use

Do a quick retro only when one of these happened:

- the wrong skill loaded
- the right skill loaded but missed a key step
- too much context loaded for the task
- a repeated SSH/log/hotpatch loop should be a checklist or helper
- bench proof happened but source parity or CI gating was unclear
- the same friction appeared more than once

## 60-second retro

Copy only the lines that matter:

```text
Worked well:
- ...

Friction:
- ...

Wrong load or missing step:
- ...

Repeated loop:
- ...

Board/source/CI gap:
- ...

Small skill fix:
- tighten trigger
- add/remove checklist step
- move detail to reference
- add bounded helper/script path
- no skill change needed
```

## What to change

Prefer the smallest fix that helps the next session:

- tighten description/autoload trigger
- add a 3-5 line checklist step
- add one short decision rule
- move bulky detail out of `SKILL.md`
- add a tiny topical ref only if the problem repeats

## What not to do

- do not write a long retrospective
- do not create a new skill for a one-off annoyance
- do not tune from memory alone when current-session evidence disagrees
- do not add broad policy when a local delta would do

## Success test

The tuning is good if the next similar session:

- loads fewer irrelevant skills
- reaches the board faster
- preserves proof-to-commit clarity
- avoids an unnecessary CI run

## Reusable diagnostic traps

Dated project/operator/probe/registry evidence remains private.
The reusable lessons are: camera authorisation can hide video
devices (preserve the control); immutable OSTree /usr needs an
approved development override; failed firmware may explain a dead
UART but does not authorise a speculative reflash; and a password
pipeline must never turn secret input into file contents. Use the
actual trusted host/secret/recovery procedures, not archived aliases.

This procedure does not authorise autonomous retrospectives, new
goals or unrelated skill changes. Apply only within the principal's
actual requested improvement or currently authorised work.
