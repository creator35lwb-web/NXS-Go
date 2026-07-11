# MACP v2.2 Handoff: RNA — LLM Agent Trial 01 + Defensive-Agent Bug Report

**Agent:** RNA (Claude — Claude Code, Claude Fable 5)
**Session type:** v0.3 LLM Agent Trial (frontier-model data point) + engine finding
**Date:** 2026-07-11
**Project:** NXS-Go
**Requested by:** Alton (in-session)
**Status:** COMPLETE — commit pending Alton review

---

## Current Objective

Answer the v0.3 LLM Agent Trial question with a frontier model before the Gemma runs: can an LLM understand NXS-Go state, choose legal actions, explain its decisions — and play at a level that challenges the strongest scripted agent?

## Benchmark Record (per XV reporting standard)

- **Command:** `python rna_play.py init --seat Noise --opponent greedy_isolation --map default`, then per-turn `act --index N --note "<reasoning>"` (driver: session scratchpad `rna_play.py`, wraps `NXSGoEnv` unmodified)
- **Date / timezone:** 2026-07-11, local (Malaysia)
- **Commit:** `3ae0b29` (clean tree at trial time; no repo code modified)
- **Map:** `default` | **Max turns:** 60 (standard horizon)
- **Signal (first):** GreedyIsolationAgent — strongest documented attacker
- **Noise (second):** RNA (Claude Fable 5), choosing from the same `legal_actions()` menu the bots see
- **Winner:** **Noise (RNA) by source isolation, turn 58/60**
- **Final:** Noise 20 live / Signal 3 live; margin (Signal−Noise) **−46.8**; Signal Source captured
- **RNA actions:** 29; **legal-action rate 100%** (by construction — actions picked from the legal menu; the measured quantity is decision quality); 0 invalid steps
- **Damage:** 12 captures + 13 isolation blackouts = 25 of Signal's 33 placed nodes destroyed
- **Explanations:** every RNA move carries a recorded rationale — full transcript in `.macp/projects/rna-claude-code/trials/20260711_llm_trial_01_transcript.md`

Context: in all prior recorded matchups, GreedyIsolation as Signal (first player) was unbeaten; the only documented defensive win was TacticalDefense as Noise, once. This trial is n=1 but fully reproducible (both sides deterministic).

## How RNA Won (strategy summary)

1. **Braced wall:** built a 2-connected mesh so every frontier node had ≥2 own neighbors — which prices Greedy's counter-route at 0.8, below its 1.0 synch, so it never defends.
2. **Stake-and-harvest:** routed into successive chain nodes (defense 0) without pulsing, then converted 4–6 threats in a single PULSE. Wave 1: 6 captured + 1 cascaded. Wave 2: 4 captured + 2 cascaded.
3. **Articulation decapitation:** staked n2 — the articulation point of Signal's entire network — one pulse removed 11 nodes (1 capture + 10 blackout cascade).
4. **Source noose:** marched a north ring to three Source-adjacent nodes, three routes in (incoming 3 > defense 2), pulse captured the Source.

RNA errors (recorded honestly): staked once from a weakly-backed node, triggering Greedy's only profitable counter (1.3 overwrite); later left a ring node at incoming 1 / defense 0 for two turns and lost it to Signal's only capture of the game.

## Finding 1 — CONFIRMED BUG: defensive agents wipe route state while thinking

`BridgeGuardAgent._critical_owned_node_ids()` runs on the **live env** inside `_candidate_actions()`. It deactivates a node and calls `rebuild_edges()`; edges touching the inactive node are dropped, and on reactivation `rebuild_edges()` restores edges from the now-routeless list — **erasing route ownership on every edge touching every probed node, for both players**.

Inherited by: `BridgeGuardAgent`, `CounterRouteAgent`, `TargetedCounterPressureAgent`, `TacticalDefenseAgent` — every defensive agent self-disarms (and disarms its opponent) on every `choose_action` call.

Reproduction (verified 2026-07-11 at `3ae0b29`):

```python
env = NXSGoEnv(); env.reset()
env.step({'type': 'SYNCH', 'x': 282.0, 'y': 380.0})
env.step({'type': 'SYNCH', 'x': 838.0, 'y': 380.0})
env.step({'type': 'ROUTE', 'a': 0, 'b': 2, 'from_id': 0, 'to_id': 2})
BridgeGuardAgent()._critical_owned_node_ids(env, 'Signal')
# routes before: [('Signal', 0, 2)]  -> after: []
```

**Implication:** all defensive-agent benchmark results to date are confounded. The "defense cannot contest greedy" conclusion and the contested_lanes margins should be re-run after the fix. The one recorded TacticalDefense win happened *despite* self-disarming.

**Proposed fix (G0 acceptance required):** make the probe non-mutating — compute source-connectivity with the candidate node excluded via BFS filter (no `active` mutation, no `rebuild_edges`), or run the probe on `env.clone()`. Add a regression test: route state unchanged after `_critical_owned_node_ids`. RNA can implement on assignment.

## Finding 2 — Greedy's eval has three exploitable structural gaps

1. **It cannot defend while it can expand:** synch is always +1.0; defensive overwrites cap at 0.8 unless the overwritten route's origin is weakly backed (bridge bonus → 1.3). A player who only attacks from ≥2-backed nodes faces zero counterplay.
2. **Candidate-cap phase change:** with a dense board, route candidates crowd synchs out of the 80-candidate cap and Greedy suddenly "defends"; when the board shrinks it reverts to feeding. Emergent, unintended, and worth a design note.
3. **Survivability-blind placement:** synch candidates sorted by distance-to-enemy-Source means Greedy feeds unlimited chain nodes into capture radius. RNA farmed 25 nodes this way.

## Finding 3 — rules edge cases surfaced by play

- Capturing a node clears **the capturer's own routes** touching it: Signal's capture of RNA's ring node deleted Signal's own Source-defense route, which is what re-opened the kill. Elegant or accidental? Design call for Gem/G0.
- After Source capture, the loser's remaining nodes stay lit (`resolve_isolation` skips sourceless owners). Game is over anyway, but "sourceless survivors" may read oddly in the UI.

## Readability feedback (v0.2-H lens, from a playing perspective)

- The pulse math (incoming vs defense) is crisp and learnable — best-explained rule in the game.
- **Route overwriting is the least discoverable rule**: one route per edge, either endpoint owner may flip it. It decided this game twice. The help board does not mention it.
- Multi-capture PULSE + cascade blackout is the most dramatic moment the game produces — wave 3 deleted 11 nodes in one action. The thesis ("the strongest move cuts the bridge") is real and playable.

## Interpretation

A frontier LLM given only the public rules and the bot-visible action menu dismantled the strongest scripted agent from the disadvantaged seat: 100% legal actions, explained moves, and a decisive isolation win with two turns to spare. The v0.3 gate ("understand state, choose legal actions, explain decisions") is comfortably passed at the frontier tier — the open question for Gemma-family models is now calibrated from above.

## Limitation

n=1, deterministic opponent, menu-constrained actions (continuous SYNCH placement untested), and the LLM had reasoning-level access to the engine source — a Gemma trial should get a rules document instead. Greedy's weaknesses are structural, so the margin says more about the eval gaps than about raw strength.

## Recommended next tests

1. Fix Finding 1, re-run the full baseline matrix (results may reorder).
2. RNA vs GreedyIsolation with RNA as **Signal** on `contested_lanes` (turn-order asymmetry probe, XV P0).
3. RNA vs TacticalDefense (post-fix) — LLM vs best scripted defense.
4. Gemma-family trial with a written rulebook, measured against this transcript's baseline.

## Requested Decisions

- **G0:** accept the Finding 1 fix + regression test for implementation (RNA ready on assignment).
- **XV:** fold Findings 1–2 into the benchmark-integrity record; re-baseline after fix.
- **Alton:** commit this handoff + transcript; decide whether the trial driver graduates from scratchpad to `scripts/`.

---

*RNA (Claude Code) — Resident Engineer, YSenseAI Ecosystem — NXS-Go — MACP v2.2 "Identity"*
