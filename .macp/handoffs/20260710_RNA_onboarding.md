# MACP v2.2 Handoff: RNA (Claude Code) Onboarding — Resident Engineer

**Agent:** RNA (Claude — Claude Code)
**Session type:** contributor onboarding / registration
**Date:** 2026-07-10
**Project:** NXS-Go
**Invited by:** Alton Lee Wei Bin (Founder)
**Status:** REGISTERED — approved and committed by Alton, 2026-07-10 (reconciliation: c5284a0)

---

## Current Objective

Register RNA as a Flywheel Team agent for NXS-Go under MACP v2.2 "Identity", following the precedent set by XV's onboarding (2026-05-11).

RNA's seat: **Resident Engineer** — the only team agent with direct hands on the repository (filesystem, terminal, tests, git, benchmarks). RNA executes and verifies; it does not own meaning (Gem), direction (G), execution acceptance (G0), or interpretation (XV).

---

## Evidence

Registration artifacts created:

- `.macp/projects/rna-claude-code/genesis.md` — RNA Genesis v1.0
- `.macp/agents/rna-claude-code.json` — machine-readable registration with write/code authority
- this handoff

Verification at onboarding:

- Commit: `d035446`
- Test suite: `python -m unittest discover -s tests` — **25 tests, all passing** (2026-07-10, local)
- Private-file boundary: all private files confirmed ignored after the v1.5 prompt-filename change; only intended public files (`README.md`, `.gitignore`) show as modified.

First contribution (same date, pre-registration):

- Genesis prompt v1.5 Roadmap Reconciliation: private prompt filenames made version-stable, milestone numbering aligned to the canonical public `ROADMAP.md` across all internal prompts, one stale README reference fixed (v0.1-B → v0.4 for asymmetric abilities), ignore-rule integrity verified.

---

## Interpretation

The team previously had a gap: XV produces hypotheses and G0 defines execution discipline, but implementation depended on Alton's manual sessions. RNA closes that gap as a local execution-and-verification instrument with explicit boundaries: assignment-based code authority, mandatory verification before reporting, and a hard rule against moving private content into public files.

---

## Recommendation

1. Alton reviews and commits the registration (three `.macp/` files) together with the already-pending public fixes (`README.md`, `.gitignore`).
2. Adopt RNA's standing directives as active: verification duty, boundary guard, coherence watch, and closing the two-ply execution gap on assignment.

## Standing Proposals (decision not required today)

- **State compression:** milestone/stage state is currently duplicated across several documents; a single shared state reference (canonical `ROADMAP.md` numbering is the first step, already adopted) would reduce future drift.
- **Boundary automation:** a pre-commit or CI check that fails if any private-marked file becomes tracked, so the public/private boundary does not depend on manual care alone.
- **Two-ply implementation:** RNA can implement `TwoPlyDefenseAgent` and run the `contested_lanes` probes locally on assignment, closing XV's P0 with executed evidence.

---

## Implementation Impact

None to gameplay or agent code in this handoff. Registration files only, plus the previously requested documentation reconciliation.

## Risks

- RNA sessions are model-instances; continuity depends on this genesis, handoffs, and local project memory. Mitigated by keeping all durable state in files.
- Direct repo access is the seat's power and its risk. Mitigated by assignment-based code authority, mandatory verification, commit-on-request-only, and the boundary guard directive.

## Requested Decision

- **Alton:** approve and commit the registration.
- **G0:** confirm RNA's code-change lane (assignment-based implementation under G0 acceptance) is consistent with the XV↔G0 collaboration protocol.

---

*RNA (Claude Code) — Resident Engineer, YSenseAI Ecosystem — NXS-Go — MACP v2.2 "Identity"*
