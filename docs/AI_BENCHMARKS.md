# AI Benchmarks

This document records a corrected baseline and the historical baseline-agent experiments for NXS-Go.

## Benchmark Validity Notice

**Historical matches involving `BridgeGuardAgent`, `CounterRouteAgent`, `TargetedCounterPressureAgent`, or `TacticalDefenseAgent` are confounded.** Their critical-node probe temporarily removed nodes and rebuilt edges on the live game during action selection, which could erase either player's routes before the selected action was applied.

The affected tables and historical interpretations are retained below, with factual corrections identified where needed. Conclusions about defensive strength, map geometry, turn order, or the need for new mechanics are suspended wherever they depend on those matches. Matchups containing only Random, GreedyIsolation, and SourceGuard do not invoke the affected probe.

The unreleased implementation now computes connectivity with a node excluded without modifying live nodes, edges, or routes. Regression tests cover connectivity and preservation of game state during defensive-agent selection. The corrected baseline below provides new outcomes for the existing configured matchups; it does not validate the old affected trajectories.

Repeating a fixed map with deterministic agents checks repeatability; it does not create independent samples of playing strength. Future comparisons should report both seats, map, game count, engine revision, and whether repetitions produce distinct trajectories.

## Route-Lock Baseline — 31 December 2026 (Unreleased)

**The rules changed.** A new route is now locked for one turn: neither player can re-route that edge on the next turn. Every table below this section was recorded without the lock.

Reason: agents were flipping the same contested route back and forth. A **repeated turn** is one that ends in a position (nodes and routes) already seen in that game.

### Computer levels, varied openings

```powershell
python scripts/benchmark_agents.py --suite levels --games 10 --max-turns 60 --random-openings
```

Each game starts with two random SYNCH moves per side. Both columns use the same ten openings on `default`. Hard is `PulseAwareAgent`, Normal is `GreedyIsolationAgent`, and Easy is `CasualAgent`.

| Matchup | Games | Repeated turns per game, before → after | Source captures, before → after | Stronger level's wins, before → after |
| --- | --- | --- | --- | --- |
| Hard v Hard | 10 | 31.4 → 5.8 | 0 → 0 | – |
| Hard v Normal, both seats | 20 | 27.9 → 9.0 | 2 → 9 | 12 → 20 |
| Normal v Normal | 10 | 9.5 → 0.1 | 7 → 9 | – |
| Normal v Easy, both seats | 20 | 2.1 → 1.1 | 11 → 13 | 16 → 15 |

### Configured suite

```powershell
python scripts/benchmark_agents.py --suite all --map all --games 1 --max-turns 60
```

One run per configuration, 144 cases, on Python 3.13.18, Pygame 2.6.1, Linux, headless. No case hit the runner limit. With the lock switched off, the same code reproduces every defender-versus-Greedy result in the 7 October table.

| Cases (excluding `neutral_bridge`) | Repeated turns per game, before → after | Source captures, before → after |
| --- | --- | --- |
| All 120 | 28.9 → 17.6 | 20 → 20 |
| 40 defender-versus-Greedy | 40.3 → 26.7 | 0 → 1 |

Defender outcomes, **as Signal / as Noise**, in the same format as the table in the next section:

| Map | BridgeGuard | CounterRoute | TargetedCounterPressure | TacticalDefense |
| --- | --- | --- | --- | --- |
| `default` | L / W | L / L | L / L | L / W |
| `wide_sources` | L / W | L / L | L / L | L / W |
| `contested_lanes` | L / W | L / W | L / W | L / W |
| `forked_bridges` | L / L | L / W | L / W | L / W |
| `center_cross` | L / L | L / W | L / L | L / W |
| `neutral_bridge` (diagnostic) | L / W | L / L | L / L | L / W |

Every defender win is as Noise, by horizon scoring. TargetedCounterPressure's loss as Noise on `center_cross` is the only Source capture.

### What this shows, and what it does not

- The lock reduces going in circles. **It does not remove it.** Agents can still cycle through two or more contested edges, and defensive agents do so for almost half of a game.
- A stricter trial rule, where no ROUTE may recreate an earlier position, cut the 40 defender-versus-Greedy cases to 1.3 repeated turns per game. It still produced only one Source capture, so repetition is not the only reason those games are indecisive. It is not in the game. Reproduce it with `.macp/projects/rna-claude-code/trials/20261231_repeat_rule_trial.py --rule no-repeat`.
- Ten openings on one map is a small sample, and the configured suite has one run per case. None of this measures how the rule feels to people.

| File | Git blob ID |
| --- | --- |
| `nxs_go.py` | `cb9e3cbc73cb7f426e99a52af73c57f5627c9b5a` |
| `nxs_go_ai.py` | `72a3b939be0e350999ab9362edd987de6dd3952d` |
| `scripts/benchmark_agents.py` | `ff46b3a13cbdb65f47469d80e7656dbea4f366d5` |

## Corrected Baseline — 7 October 2026 (Unreleased)

**Recorded before the one-turn route lock.** To reproduce these results, check out commit `eb4d0cf`.

This run tested an **unreleased working tree** whose runtime files were then committed unchanged; the git blob IDs below identify that content in any checkout. It covered the runner's 24 existing ordered matchups on six map fixtures, with **one run per configuration**: 144 cases in total. This is the configured suite, not an exhaustive round-robin of every agent pair.

- Signal factory seed: `1`; Noise factory seed: `10000`. Only `RandomAgent` consumes these seeds.
- Runner budget: 60 attempted actions; engine horizon: 60 accepted turns.
- SYNCH action sampling: `synch_angles=8`, `max_synch_actions=24`; the continuous placement space is not exhaustively explored.
- Candidate evaluation caps (`max_evaluated_actions`): 80 for GreedyIsolation, BridgeGuard, CounterRoute, and TargetedCounterPressure; 120 for TacticalDefense; 40 for SourceGuard's GreedyIsolation fallback. These are unequal search budgets.
- Runtime: Python 3.13.7, Pygame 2.6.1, Windows 11, headless SDL display.
- All 144 cases completed and replayed exactly. All 8,039 selected actions passed a full game-state preservation check and were accepted. There were no rejected actions, runner truncations, or replay failures.
- The five non-diagnostic maps contributed 120 cases: 20 source-isolation endings and 100 horizon-scoring endings.
- `neutral_bridge` contributed 24 **diagnostic-only** cases: two source-isolation endings and 22 horizon-scoring endings. Its initial source-disconnected nodes remain unchanged by this fix; exclude these cases from balance conclusions.

The recorded run used a local verification harness around the existing agents and rules to check state preservation and replay every trace. Full traces, source snapshots, and the run manifest remain local and unpublished. The public runner can reproduce the same matchup/map/seed configurations with:

```powershell
python scripts/benchmark_agents.py --suite all --map all --games 1 --max-turns 60
```

That command reports outcomes; it does not perform the additional state-preservation and replay checks.

| Runtime file | Git blob ID | SHA-256 of pre-commit working-tree bytes |
| --- | --- | --- |
| `nxs_go.py` | `3088fcd895b6fda6bf7e619a42e13dcccdfe45b9` | `03681c89f9b5210a9ff27f1b0362b0fb0e2e9520b1b040056c44f923e6e45d95` |
| `nxs_go_ai.py` | `24116eff0cc3e5966f35fb14ff182a66ba271063` | `15151702b273d80eda23829d03f3fd923f2266adf756f4f97deafb9abec26406` |

To verify, run `git hash-object nxs_go.py nxs_go_ai.py` on a checkout of the commit that added this section. The SHA-256 values cover the working-tree bytes the run executed, which mixed CRLF and LF line endings. Git normalizes line endings on commit, so a checkout will not reproduce those values; the blob IDs are the reproducible identifiers. Python executes both forms identically.

### Defender versus GreedyIsolation outcomes

Each cell gives the defender's outcome **as Signal / as Noise**: **W** means the defender won; **L** means GreedyIsolation won. Each entry is one fixed configuration, not an estimated win rate. All 48 defender-versus-Greedy cases, including the diagnostic map, ended by horizon scoring at turn 60.

| Map | BridgeGuard | CounterRoute | TargetedCounterPressure | TacticalDefense |
| --- | --- | --- | --- | --- |
| `default` | L / W | L / L | L / L | L / W |
| `wide_sources` | L / W | L / L | L / L | L / W |
| `contested_lanes` | W / W | L / L | L / W | L / L |
| `forked_bridges` | L / L | L / L | L / W | L / L |
| `center_cross` | L / L | L / W | L / L | L / W |

Diagnostic outcomes, excluded from strategy comparisons:

| Diagnostic map | BridgeGuard | CounterRoute | TargetedCounterPressure | TacticalDefense |
| --- | --- | --- | --- | --- |
| `neutral_bridge` | L / W | L / L | L / L | L / W |

BridgeGuard won both seats on `contested_lanes` in these fixed runs, while TacticalDefense lost both seats there. On `default`, both won as Noise and lost as Signal. These differences make map and seat explicit comparison variables; they do not establish a universal defender ranking or game balance. No defender-versus-Greedy win in this run was a source-isolation win. Broader opponents, independent openings, and human playtests remain necessary before changing rules based on agent strength.

## Running Benchmarks

The benchmark runner is intentionally small:

```powershell
python scripts\benchmark_agents.py --games 5 --max-turns 30
```

The AI Arena is optimized for CPU-only development: benchmark rollouts disable undo/history recording and clone only the state needed by agents.

Use `--map` to run geometry variants:

```powershell
python scripts\benchmark_agents.py --suite defense --map contested_lanes --games 1 --max-turns 60
```

Current map variants:

- `default`: current baseline.
- `wide_sources`: Sources start farther apart.
- `neutral_bridge`: seeded middle bridge structure for early interaction; **diagnostic only**, because its initial position includes source-disconnected nodes. Exclude it from balance conclusions until the starting geometry is reviewed.
- `contested_lanes`: two offset center lanes that give both sides early bridge pressure.
- `forked_bridges`: split source branches that test whether redundant paths improve defense.
- `center_cross`: crossed center pressure shape that tests route readability and bridge contention.

Use `--map all` for broader sweeps, but 60-turn runs across every map can take several minutes because defensive games often reach horizon scoring.

For games that hit the turn limit, the runner reports structural score leaders and Signal-vs-Noise margin so a draw-like result still carries evidence.

When the built-in horizon is reached, the runner also reports `winner_reasons` so source-isolation wins can be separated from horizon-scoring wins.

## Baseline Agents

- `RandomAgent`: chooses any legal action randomly.
- `GreedyIsolationAgent`: evaluates bounded candidate actions and prefers immediate reward plus bridge pressure.
- `SourceGuardAgent`: expands near its own Source first, then falls back to greedy play.
- `BridgeGuardAgent`: evaluates candidate actions around critical owned bridges and pressured friendly nodes.
- `CounterRouteAgent`: extends BridgeGuard by prioritizing routes outward from pressured owned nodes.
- `TargetedCounterPressureAgent`: routes into opponent nodes that are generating pressure.
- `TacticalDefenseAgent`: adds one-ply capture, pressure, and connectivity detection on top of bridge defense.

## First Baseline Run

Command:

```powershell
python scripts\benchmark_agents.py --games 5 --max-turns 30
```

Result summary:

| Matchup | Result |
| --- | --- |
| Random Signal vs Greedy Noise | 5/5 reached turn limit |
| Greedy Signal vs Random Noise | 5/5 reached turn limit |
| Guard Signal vs Greedy Noise | Noise won 5/5, average 28 turns |
| Greedy Signal vs Guard Noise | Signal won 5/5, average 29 turns |
| Random Signal vs Guard Noise | 5/5 reached turn limit |
| Guard Signal vs Random Noise | 5/5 reached turn limit |

## Interpretation

This does not prove the game is solved.

It does show an early pressure signal:

- Source-only expansion is too passive against greedy isolation pressure.
- Random play rarely finishes within 30 turns.
- Greedy pressure can convert advantage, but the current benchmark is still small.

## Next Questions

- Does greedy isolation still dominate at 60-100 turns?
- Does first-player order matter?
- Are wins caused by strategic bridge pressure or by predictable source-guard weakness?
- Does a stronger defensive bot close the gap?
- Do future asymmetric mechanics increase strategic depth or only patch a weak baseline?

## BridgeGuard Hypothesis

Hypothesis:

> If NXS-Go has a healthy core attack-defense cycle, a bridge-aware defender should perform better than passive source guarding against greedy isolation.

Falsification signal:

- If `BridgeGuardAgent` still loses consistently to `GreedyIsolationAgent`, the core may need richer defensive tools, larger topology, or carefully scoped asymmetry.

Support signal:

- If `BridgeGuardAgent` contests or reverses greedy pressure, the current core already contains meaningful tactical depth.

## BridgeGuard Probe

Command:

```powershell
python scripts\benchmark_agents.py --games 3 --max-turns 30
```

BridgeGuard-specific result summary:

| Matchup | Result |
| --- | --- |
| Bridge Signal vs Greedy Noise | 3/3 reached turn limit |
| Greedy Signal vs Bridge Noise | 3/3 reached turn limit |
| Bridge Signal vs Guard Noise | 3/3 reached turn limit |
| Guard Signal vs Bridge Noise | 3/3 reached turn limit |

Early interpretation:

- Bridge-aware defense stopped the greedy isolation agent from producing the quick 28-29 turn wins it found against passive SourceGuard.
- This supports, but does not prove, the attack-defense cycle hypothesis.
- The next probe should extend turn limits and add final-position evaluation so turn-limit games can still be scored meaningfully.

## Structural Scoring

Turn-limit games are scored by a lightweight structural evaluator:

- live node advantage
- route advantage
- Source connectivity

The score is not a replacement for winning by Source isolation. It is a diagnostic tool for experiments.

## Structural Scoring Probe

Command:

```powershell
python scripts\benchmark_agents.py --games 3 --max-turns 30
```

BridgeGuard-specific score summary:

| Matchup | Winner result | Score leader | Average Signal margin |
| --- | --- | --- | --- |
| Bridge Signal vs Greedy Noise | 3/3 reached turn limit | Noise 3/3 | -10.8 |
| Greedy Signal vs Bridge Noise | 3/3 reached turn limit | Signal 3/3 | 9.2 |
| Bridge Signal vs Guard Noise | 3/3 reached turn limit | Noise 3/3 | -27.2 |
| Guard Signal vs Bridge Noise | 3/3 reached turn limit | Signal 3/3 | 27.2 |

Updated interpretation:

- BridgeGuard delays greedy isolation but appears structurally behind after 30 turns.
- The defense is not yet strong enough; it is buying time, not reversing pressure.
- The next useful hypothesis is a **CounterRoute** defender that actively routes out of threatened bridges instead of only reinforcing topology.

## Horizon Scoring Probe

Command:

```powershell
python scripts\benchmark_agents.py --games 2 --max-turns 60
```

Horizon scoring result summary:

| Matchup | Winners | Winner reason | Average Signal margin |
| --- | --- | --- | --- |
| Random Signal vs Greedy Noise | Noise 2/2 | source isolation | -27.6 |
| Greedy Signal vs Random Noise | Signal 2/2 | source isolation | 35.4 |
| Guard Signal vs Greedy Noise | Noise 2/2 | source isolation | -8.0 |
| Greedy Signal vs Guard Noise | Signal 2/2 | source isolation | 10.0 |
| Random Signal vs Guard Noise | Noise 2/2 | horizon scoring | -22.2 |
| Guard Signal vs Random Noise | Signal 2/2 | horizon scoring | 22.2 |
| Bridge Signal vs Greedy Noise | Noise 2/2 | horizon scoring | -10.8 |
| Greedy Signal vs Bridge Noise | Signal 2/2 | horizon scoring | 9.2 |

Interpretation:

- Horizon Scoring successfully converts unresolved games into decisions.
- Greedy still beats BridgeGuard structurally at the horizon.
- The next defensive hypothesis remains CounterRoute: the defender must actively route pressure away from weak bridges.

## CounterRoute Hypothesis

Hypothesis:

> A defender that actively routes outward from pressured nodes should perform better than one that only preserves bridge topology.

Falsification signal:

- If `CounterRouteAgent` still loses structurally to `GreedyIsolationAgent` at the horizon, the current defensive action language may be too weak.

Support signal:

- If `CounterRouteAgent` closes the margin or wins against `GreedyIsolationAgent`, then defense can be active inside the current rules.

## CounterRoute Probe

Command:

```powershell
python scripts\benchmark_agents.py --games 2 --max-turns 60
```

CounterRoute-specific result summary:

| Matchup | Winners | Winner reason | Average Signal margin |
| --- | --- | --- | --- |
| Counter Signal vs Greedy Noise | Noise 2/2 | horizon scoring | -12.8 |
| Greedy Signal vs Counter Noise | Signal 2/2 | horizon scoring | 11.2 |
| Counter Signal vs Bridge Noise | Noise 2/2 | horizon scoring | -2.8 |
| Bridge Signal vs Counter Noise | Signal 2/2 | horizon scoring | 2.8 |

Interpretation:

- CounterRoute did not beat GreedyIsolation.
- In this probe, CounterRoute performed slightly worse than BridgeGuard against GreedyIsolation.
- CounterRoute and BridgeGuard are close against each other.
- Active routing needs sharper pressure logic; simply routing outward is not enough.

Next hypothesis:

> A useful defender may need to route specifically into opponent pressure sources, not merely route out of threatened nodes.

## Targeted Counter-Pressure Hypothesis

Hypothesis:

> Defense improves when it contests the opponent's pressure source instead of only protecting or escaping threatened nodes.

Falsification signal:

- If `TargetedCounterPressureAgent` does not improve against `GreedyIsolationAgent`, the route action may not currently provide enough defensive leverage.

Support signal:

- If it closes the Greedy margin or beats BridgeGuard/CounterRoute, targeted defensive pressure is a promising core tactic.

## Targeted Counter-Pressure Probe

Command:

```powershell
python scripts\benchmark_agents.py --games 2 --max-turns 60
```

Targeted-specific result summary:

| Matchup | Winners | Winner reason | Average Signal margin |
| --- | --- | --- | --- |
| Targeted Signal vs Greedy Noise | Noise 2/2 | horizon scoring | -12.8 |
| Greedy Signal vs Targeted Noise | Signal 2/2 | horizon scoring | 11.2 |
| Targeted Signal vs Bridge Noise | Noise 2/2 | horizon scoring | -2.8 |
| Bridge Signal vs Targeted Noise | Signal 2/2 | horizon scoring | 2.8 |
| Targeted Signal vs Counter Noise | Noise 2/2 | horizon scoring | -2.0 |
| Counter Signal vs Targeted Noise | Noise 2/2 | horizon scoring | -2.0 |

Interpretation:

- Targeted Counter-Pressure did not improve against GreedyIsolation.
- Its results matched CounterRoute against Greedy and BridgeGuard in this probe.
- The current board/action geometry may not expose enough usable counter-pressure routes.

Design implication:

> The core may need either better defensive route incentives or a future lightweight defensive mechanic. Do not add that mechanic yet; first test whether action selection can be improved without changing rules.

## Geometry Variant Probe

Command:

```powershell
python scripts\benchmark_agents.py --map all --games 1 --max-turns 60
```

Defensive-vs-Greedy result summary:

| Map | Matchup | Winner | Reason | Signal margin |
| --- | --- | --- | --- | --- |
| default | Bridge Signal vs Greedy Noise | Noise | horizon scoring | -10.8 |
| default | Counter Signal vs Greedy Noise | Noise | horizon scoring | -12.8 |
| default | Targeted Signal vs Greedy Noise | Noise | horizon scoring | -12.8 |
| wide_sources | Bridge Signal vs Greedy Noise | Noise | horizon scoring | -12.8 |
| wide_sources | Counter Signal vs Greedy Noise | Noise | horizon scoring | -12.8 |
| wide_sources | Targeted Signal vs Greedy Noise | Noise | horizon scoring | -12.8 |
| neutral_bridge | Bridge Signal vs Greedy Noise | Noise | horizon scoring | -10.8 |
| neutral_bridge | Counter Signal vs Greedy Noise | Noise | horizon scoring | -12.8 |
| neutral_bridge | Targeted Signal vs Greedy Noise | Noise | horizon scoring | -12.8 |

Interpretation:

- The initial map variants did not meaningfully improve defensive outcomes against GreedyIsolation.
- Wide source spacing did not help defense in this one-game probe.
- The seeded middle bridge did not create enough defensive leverage.

Next geometry/search question:

> Do we need richer benchmark maps with contested neutral-like bridge lanes, or is the current route/defense action space too weak?

## Contested Geometry Probe

Change:

- Added richer benchmark maps:
  - `contested_lanes`
  - `forked_bridges`
  - `center_cross`
- Added `--suite defense` to the benchmark runner for focused defensive probes.

Original command, as recorded (kept for provenance; as written, Python stops it with a syntax error):

```powershell
python -c "from nxs_go_ai import BridgeGuardAgent, CounterRouteAgent, TargetedCounterPressureAgent, GreedyIsolationAgent, play_match; maps=('contested_lanes','forked_bridges','center_cross'); agents=(('bridge',BridgeGuardAgent),('counter',CounterRouteAgent),('targeted',TargetedCounterPressureAgent));\
for m in maps:\
    print('MAP',m);\
    for name,cls in agents:\
        r=play_match(cls(), GreedyIsolationAgent(), max_turns=60, map_variant=m); print(name,'vs greedy','winner=',r['winner'],'reason=',r['winner_reason'],'turns=',r['turns'],'margin=',r['evaluation']['margin'])"
```

Commands to rerun these maps with the current runner (includes all defensive agents and both seats):

```powershell
python scripts/benchmark_agents.py --suite defense --map contested_lanes --games 1 --max-turns 60
python scripts/benchmark_agents.py --suite defense --map forked_bridges --games 1 --max-turns 60
python scripts/benchmark_agents.py --suite defense --map center_cross --games 1 --max-turns 60
```

Result summary:

| Map | Bridge vs Greedy | Counter vs Greedy | Targeted vs Greedy |
| --- | --- | --- | --- |
| `contested_lanes` | Noise by horizon, margin -0.8 | Noise by horizon, margin -4.8 | Noise by horizon, margin -0.8 |
| `forked_bridges` | Noise by horizon, margin -8.4 | Noise by horizon, margin -13.6 | Noise by horizon, margin -8.4 |
| `center_cross` | Noise by horizon, margin -8.4 | Noise by horizon, margin -6.8 | Noise by horizon, margin -8.4 |

Interpretation:

- `contested_lanes` materially reduced GreedyIsolation's structural margin against BridgeGuard and TargetedCounterPressure.
- Greedy still won by horizon scoring, but the margin moved from roughly -10.8/-12.8 on baseline maps to -0.8 on the best contested-lane cases.
- This suggests defensive weakness is at least partly geometry/search dependent.
- `forked_bridges` and `center_cross` did not improve defense enough in this probe.

Next search question:

> Can a one-ply capture/pressure detector convert the near-even `contested_lanes` positions into actual defensive wins without adding new rules?

## Tactical Defense Probe

Hypothesis:

> A one-ply tactical detector can convert near-even defensive positions into wins by noticing immediate captures, pressure targets, and Source-connectivity swings.

Implementation:

- Added `TacticalDefenseAgent`.
- Added the agent to the focused `--suite defense` benchmark.
- The agent scores:
  - immediate structural reward
  - owned Source connectivity
  - enemy Source connectivity
  - live-node swing
  - immediate capture targets
  - opponent immediate capture targets
  - pressured friendly nodes

Original command, as recorded (kept for provenance; as written, Python stops it with a syntax error):

```powershell
python -c "from nxs_go_ai import TacticalDefenseAgent, GreedyIsolationAgent, play_match; maps=('contested_lanes','forked_bridges','center_cross');\
for m in maps:\
    r=play_match(TacticalDefenseAgent(),GreedyIsolationAgent(),max_turns=60,map_variant=m); print(m,'tactical vs greedy','winner=',r['winner'],'reason=',r['winner_reason'],'turns=',r['turns'],'margin=',r['evaluation']['margin']);\
    r=play_match(GreedyIsolationAgent(),TacticalDefenseAgent(),max_turns=60,map_variant=m); print(m,'greedy vs tactical','winner=',r['winner'],'reason=',r['winner_reason'],'turns=',r['turns'],'margin=',r['evaluation']['margin'])"
```

Commands to rerun these maps with the current runner (includes other defensive agents as well as TacticalDefense):

```powershell
python scripts/benchmark_agents.py --suite defense --map contested_lanes --games 1 --max-turns 60
python scripts/benchmark_agents.py --suite defense --map forked_bridges --games 1 --max-turns 60
python scripts/benchmark_agents.py --suite defense --map center_cross --games 1 --max-turns 60
```

Result summary:

| Map | Tactical vs Greedy | Greedy vs Tactical |
| --- | --- | --- |
| `contested_lanes` | Noise by horizon, margin -0.8 | Signal by horizon, margin 1.2 |
| `forked_bridges` | Noise by horizon, margin -6.4 | Noise by horizon, margin -9.2 |
| `center_cross` | Noise by horizon, margin -0.8 | Noise by horizon, margin -9.2 |

Corrected reading of the historical table (all rows remain confounded):

- Tactical did not win either seat on `contested_lanes`.
- The table records Tactical wins as Noise on `forked_bridges` and `center_cross`; the earlier prose incorrectly described these as failures to win.
- When Tactical played Signal on `center_cross`, the recorded margin was -0.8 versus the earlier Bridge/Targeted -8.4.
- These entries describe the recorded outcomes only. The route-state mutation prevents them from establishing agent strength or a turn-order effect.

Design implication:

> Search helps, but one-ply tactical awareness is not enough. The next evidence gate should test either deeper search or a minimal defensive rule, with human readability checked in parallel.

## XV CIO Live Benchmark — May 11, 2026

> **Amended 7 October 2026, after the route-state fix.** Three passages in this section were corrected. The "Critical finding" paragraph is now a historical observation, because the earlier Tactical Defense table already recorded Noise-seat wins. The margin reduction was recalculated from 87% to 92.6%. The geometry conclusion and the recommendation to make `contested_lanes` the default benchmark map were withdrawn, because both compared results involve the affected probe. The original wording is preserved in git history at commit `24aa4ff`.

Command:

```powershell
python scripts/benchmark_agents.py --games 3 --max-turns 60
```

New finding not previously documented:

| Matchup | Winner | Avg Turns | Avg Margin | Reason |
| --- | --- | --- | --- | --- |
| Tactical Signal vs Greedy Noise | Noise | 60.0 | -1.2 | horizon scoring |
| **Greedy Signal vs Tactical Noise** | **Noise** | **60.0** | **-9.2** | **horizon scoring** |
| Tactical Signal vs Bridge Noise | Signal | 60.0 | +28.0 | horizon scoring |
| Bridge Signal vs Tactical Noise | Noise | 60.0 | -32.0 | horizon scoring |

**Historical observation:** This run recorded a `TacticalDefenseAgent` win as Noise against `GreedyIsolationAgent` as Signal, with a margin of -9.2 in favour of Noise. The earlier Tactical Defense table also records Noise wins on other maps. These affected results require a corrected rerun before strategic interpretation.

This result is asymmetric — TacticalDefense does not beat Greedy when playing as Signal (first player). This suggests:

1. Turn order (first vs second player) materially affects the attack-defense balance.
2. One-ply tactical search is sufficient for second-player defensive wins but not first-player wins.
3. Before adding asymmetric abilities, test whether a two-ply or MCTS agent can produce first-player defensive wins.

**Contested lanes defense suite (games=2, max-turns=60):**

| Matchup | Winner | Avg Margin |
| --- | --- | --- |
| Bridge vs Greedy (contested_lanes) | Noise | -0.8 |
| Greedy vs Bridge (contested_lanes) | Signal | +1.2 |
| Tactical vs Greedy (contested_lanes) | Noise | -0.8 |
| Greedy vs Tactical (contested_lanes) | Signal | +1.2 |

The historical margins changed from -10.8 (default) to -0.8 on `contested_lanes`, a **92.6% reduction in absolute margin** (correcting the earlier 87% calculation). Both comparisons involve the affected defensive probe, so this arithmetic does not establish a geometry benefit or justify changing the default benchmark map.

**XV Recommendation:** Test two-ply search agent on `contested_lanes` before adding Signal Amplify (v0.4). The attack-defense cycle may be solvable within the current rule set at greater search depth.

*Benchmarks run by XV (Perplexity CIO) — MACP v2.2 "Identity" — 2026-05-11*
