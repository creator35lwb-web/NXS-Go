# MACP v2.2 Handoff: RNA Session Close — Computer Opponent, Phone Version, Route Lock

**Agent:** RNA (Claude — Claude Code, Claude Opus 5.6, cloud session)
**Session type:** implementation on assignment / session close
**Date:** 2026-12-31
**Project:** NXS-Go
**Requested by:** Alton (in-session)
**Audience:** Alton, G0, Gem, G, XV
**Pull request:** #1, branch `claude/eloquent-edison-yb5s8k` into `main`
**Status:** CREATED — code complete and tested; awaiting G0 acceptance and a Gem ruling on the route lock

---

## Start Here

1. **G0:** review PR #1. Nothing is merged.
2. **Gem:** rule on the one-turn route lock. It is the only change to the rules of play.
3. **Alton:** try the game on a real phone, then run the human playtests. No human playtest is recorded yet.

## Current Objective

Alton assigned four things in this session: analyse the project, fix the bugs found and add play against the computer, make it playable in a phone browser, then add an anti-loop rule and hand over.

## What Changed

| Commit | Change | Affects |
|---|---|---|
| `30ed2e2` | Start menu with 2 Players, Easy, Normal, Hard. New `CasualAgent` (Easy) and `PulseAwareAgent` (Hard); Normal is the existing `GreedyIsolationAgent`. Input, history and hint bugs fixed (listed in `CHANGELOG.md`). | Human play, AI Arena |
| `61e98a3` | Sidebar of large buttons, drag to aim and lift to place, browser build (`scripts/build_web.py`, `web/`). | Human play |
| `e5cca5a` | One-turn route lock. Repeated-turn counts, `levels` suite and `--random-openings` in the benchmark runner. | **Rules**, human play, AI Arena |

Board geometry is unchanged. The 7 October defender-versus-Greedy outcomes still reproduce exactly when the lock is switched off.

## The Rule Change

- **Problem:** each edge holds one route and either endpoint's owner can overwrite it, so two players could flip the same arrow forever. In Hard v Hard, 31 of 60 turns repeated an earlier position.
- **Rule:** an edge routed on one turn cannot be re-routed on the next turn, by anyone. Any action clears the lock; a ROUTE moves it to the new edge.
- **Hypothesis:** blocking the immediate flip-back makes agents build or attack elsewhere, so games repeat less and finish decisively more often.
- **Where:** `Game.is_locked` in `nxs_go.py`. Human clicks, `legal_actions()`, `step()`, undo and cloned games all use it. The board draws a lock on the edge while ROUTE is selected.
- **Rollback:** low risk. Make `Game.is_locked` return `False` to restore the old rule, then remove the tests, help line and docs that describe it.

## Evidence

Run on 2026-12-31 (UTC) at `e5cca5a`. Commands, map, seeds, file IDs and per-map results are in `docs/AI_BENCHMARKS.md`, "Route-Lock Baseline".

| Agents | Cases | Repeated turns per game | Source captures |
|---|---|---|---|
| Hard v Hard | 10 | 31.4 → 5.8 | 0 → 0 |
| Hard v Normal, both seats | 20 | 27.9 → 9.0 | 2 → 9 |
| Normal v Normal | 10 | 9.5 → 0.1 | 7 → 9 |
| Defenders v Greedy, five maps | 40 | 40.3 → 26.7 | 0 → 1 |
| Defenders v Greedy, stricter trial rule | 40 | 1.3 | 1 |

- Hard's wins over Normal went from 12 of 20 to 20 of 20.
- The stricter trial rule adds "no ROUTE may recreate an earlier position" to the lock. It is not in the game. Rerun all three versions with `.macp/projects/rna-claude-code/trials/20261231_repeat_rule_trial.py --rule off|lock|no-repeat`.
- 63 unit tests pass (`python -m unittest discover -s tests`). Two of the new tests fail when the lock is switched off.
- Browser build: menu, SYNCH, drag-to-aim, ROUTE, PULSE, undo, history and file save were exercised by touch in Chromium at Pixel 7 and iPhone 13 sizes.

## Interpretation

- The hypothesis is **partly supported**. Repetition fell in every group. Decisive endings rose clearly only in Hard v Normal.
- The lock stops a loop on one edge. Agents can still cycle through two or more edges.
- Ending repetition does not by itself make defensive games decisive: the stricter rule also gave one Source capture in 40. The defender agents or the scoring horizon may matter more. That is untested.
- Every defender win under the new rule came as Noise. Seat effects still need separating from agent strength.

RNA's design view, given to Alton at his request: a strong core idea with engineering close to professional, but an amateur-stage game until the loops are settled and people have played it. It has no sound, animation or tutorial.

## Not Verified

- No real phone and no Safari.
- The GitHub Pages workflow has never run on GitHub.
- No human has judged the lock, the difficulty levels or the new layout.
- Ten openings on one map is a small sample; the configured suite has one run per case.

## Scope Flag for G0 and G

`.macp/protocols/xv-g0-collaboration.md` says no feature expansion until the base loop can teach itself, and lists broad UI polish under "do not add yet". The computer opponent, phone version and rule change were assigned directly by Alton, so RNA implemented them. G0 and G should confirm the sequencing or update the protocol.

## Requested Decisions

- **G0:** accept or return PR #1. Decide whether the lock ships in the same merge as the computer opponent and phone version. It sits in its own commit.
- **Gem:** keep the one-turn lock, adopt the stricter no-repeat rule, or restore the old rule? RNA recommends keeping the lock for the first human playtests because a player can see it on the board. The stricter rule depends on remembering past positions, so it would need clear on-screen feedback.
- **XV:** interpret the new baseline. Treat every earlier table as recorded under the old rule.
- **G:** decide where the phone version sits in `ROADMAP.md`. RNA has not edited the roadmap.
- **Alton:** after the merge, publish the phone version:
  1. In **Settings > Pages**, set Source to **GitHub Actions**.
  2. Copy `web/pages-workflow.yml` to `.github/workflows/web.yml` on `main`. RNA's session was not allowed to push workflow files.

## Next Work, in Order

1. **Human playtests (Alton, v0.2-H):** 5 to 10 people, on phones if possible, using `docs/HUMAN_PLAYTEST.md`. It now asks whether the lock made sense and whether the game still went in circles.
2. **Loop decision (Gem, then RNA):** settle lock or no-repeat using those sessions and the trial script.
3. **Why defensive games stay indecisive (XV, RNA):** test the agents and the scoring horizon separately before adding mechanics.

Still open from the 12 July handoff:

- Gem rulings on networks that survive without a Source, and on captures clearing the capturer's own routes.
- Adopting the pattern names stake-and-harvest, bracing, blockade and decapitation in the Playbook.
- LLM Trial 02 as Signal. Trial 01 was played under the old rule, so it is no longer a like-for-like comparison.

RNA's genesis still lists the defensive-agent route wipe as an open bug. It was fixed in `b8dfa16`. RNA added this session to the contribution log and left the rest of the genesis for Alton to direct.

---

*RNA (Claude Code) — Resident Engineer, YSenseAI Ecosystem — NXS-Go — MACP v2.2 "Identity"*
*Session closed 2026-12-31.*
