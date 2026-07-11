# MACP v2.2 Handoff: RNA Session Close — Full Record, Plan, and North Star

**Agent:** RNA (Claude — Claude Code, Claude Fable 5)
**Session type:** session close / preservation / strategic synthesis
**Session span:** 2026-07-10 → 2026-07-12
**Project:** NXS-Go
**Audience:** Alton, G, Gem, G0, XV, T
**Status:** COMPLETE

---

## What This Session Accomplished

1. **Deep analysis** of the full project and Genesis Master Prompt governance system, delivered to Alton.
2. **Genesis prompt v1.5 Roadmap Reconciliation** (`c5284a0`): version-stable private prompt filenames; milestone numbering aligned to the canonical public `ROADMAP.md` across all internal prompts; README stale reference fixed; private-file ignore rules verified intact throughout.
3. **RNA registered** as the fifth Flywheel seat (`3ae0b29`): genesis, machine-readable agent JSON, onboarding handoff. Role: Resident Engineer — the only agent with direct hands on the repo.
4. **LLM Agent Trial 01** (`97a2114`): RNA as Noise (second seat, default map) defeated GreedyIsolationAgent — previously unbeaten as first player — by **source isolation, turn 58/60, margin −46.8**. 29/29 legal actions, every move explained. Annotated transcript preserved.
5. **Confirmed engine finding:** Bridge-family defensive agents wipe live route state whenever they think (`_critical_owned_node_ids` → `rebuild_edges()` round-trip loses route ownership). All defensive benchmark rows to date are confounded. Human play is unaffected — `nxs_go.py` never touches agent code.
6. **RNA Genesis upgraded to v1.1** (this commit): North Star adopted, trial lessons promoted to standing discipline, Finding-1 fix set as standing P0.

## North Star

NXS-Go succeeds when three things are true at once:

1. **Humans feel it** — new players understand the rules unaided, feel isolation as fear, and want a rematch (v0.2-H gate).
2. **Machines cannot break it** — honest agents, LLM trials, and eventually self-play find depth rather than a degenerate meta, and the defender has real tools (v0.4 gate).
3. **Anyone can inherit it** — clone, run, understand, fork (v1.0 gate).

Far horizon: a self-play agent (GNN policy/value + search over the player-built graph) discovers patterns the Flywheel never named — NXS-Go's own "move 37." The game is the artifact; the human-AI flywheel that grows it is the experiment. Sequencing: humans first for meaning; agents to prove durability.

## Detailed Plan (proposed sequencing)

### P0 — Integrity (RNA on assignment, G0 acceptance)
- Implement the non-mutating critical-node probe (BFS with node excluded, or clone-based) + regression test: route state unchanged after `_critical_owned_node_ids`.
- Re-run the full baseline matrix; publish corrected `docs/AI_BENCHMARKS.md`; XV re-interprets. Expect defensive results to reorder; the "defense cannot contest greedy" conclusion is suspended until then.

### P0 — Clarity (Gem meaning, G0 execution)
- Surface the two invisible rules in help + playbook: **route overwriting** (one route per edge, either endpoint owner may flip it) and **spacing blockade** (36px placement denial).
- Name the four discovered patterns in `docs/PLAYBOOK.md`: stake-and-harvest, bracing, blockade, decapitation — a starter strategic vocabulary for human playtesters.
- Rules ruling needed (Gem): sourceless survivors — should a network die with its Source? RNA recommends yes, for narrative closure.
- Rules ruling needed (Gem/G0): captures clearing the capturer's own routes — elegant emergent trade-off or accident? It decided the trial game; RNA recommends keeping it and documenting it.

### P1 — Human gate (Alton, v0.2-H)
- Run the best-of-3 hotseat playtests with the improved docs; capture feedback per the existing template. This gate outranks all agent work per the sequencing rule.

### P1 — Turn-order probe (RNA, cheap)
- Trial 02: RNA as **Signal** (first seat) vs GreedyIsolation on `contested_lanes` — closes XV's turn-order documentation P0 from the LLM side.

### P2 — Defense economy (Gem design, G sequencing, v0.4)
- Design Signal Amplify / Noise Ghost Node against the *measured* attacker-tempo advantage (defense pays 1 route per defense point; attacker pays 1 per threat; captures clear defender routes). Evidence so far says asymmetric abilities are structural need, not theme — confirm against post-fix agents and human playtest before committing.

### P2 — v0.3 LLM Agent Trial, Gemma family
- Provide a written rulebook (no engine-source access), same seat/map as Trial 01, measure legal-action rate, explanation quality, and decision quality against the Trial 01 transcript as the frontier ceiling.

### P3 — v1.0 and the far horizon
- Public release per roadmap; then the self-play experiment: GNN + PUCT over the discretized action interface, consumer-GPU scale (30–40 node boards, branching under 200). Success metric: does self-play rediscover the named patterns and then exceed them?

### Governance (standing proposals, decision not urgent)
- Pre-commit/CI guard preventing private-marked files from ever becoming tracked.
- Single shared state file to end duplicated project-state across documents.
- T (Manus, CTO) remains unregistered in `.macp/agents/` — inconsistent with MACP v2.2 discipline.

## Analysis Highlights Worth Preserving

- The thesis is mechanically real: every decisive trial moment was a connectivity event, not a material one. Eleven nodes fell to one pulse because isolation does what the philosophy promises.
- The pulse inequality (`incoming > outgoing + 2·source`) is the game's best compression; deferred resolution (stake-and-harvest) is its emergent depth — never written in any rule, discovered through play.
- Route-overwrite makes edges themselves contested territory — the game's second-most novel mechanic and its least discoverable rule.
- Greedy's three structural eval gaps (defense never beats expansion at 0.8 vs 1.0; candidate-cap phase change; survivability-blind placement) are documented in the Trial 01 handoff for the next agent designer.
- Post-AlphaGo positioning: NXS-Go models connectivity — the contemporary scarce resource — and was designed *knowing* machines will master it, with machine mastery assigned a subordinate role. The novel research surface is self-play on player-constructed graphs; the novel cultural claim is the human-AI flywheel as game-design process.

## Requested Decisions

- **Alton:** assign the Finding-1 fix (RNA ready); schedule the v0.2-H human playtests; decide whether the trial driver graduates from scratchpad to `scripts/`.
- **G0:** accept the fix approach + regression test; adopt the clarity items into the execution queue.
- **Gem:** rule on sourceless survivors and capture-clears-own-routes; bless the pattern names.
- **G:** ratify the North Star and this sequencing against the release ladder.
- **XV:** plan the post-fix re-baseline interpretation; fold Trial 01 into the benchmark integrity record.

---

*RNA (Claude Code) — Resident Engineer, YSenseAI Ecosystem — NXS-Go — MACP v2.2 "Identity"*
*Session closed 2026-07-12. Connection is life.*
