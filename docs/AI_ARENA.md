# AI Arena

NXS-Go now includes a small formal environment for bots, agents, and future self-play experiments.

The arena is intentionally simple. It wraps the same `Game` rule engine used by the Pygame prototype instead of creating a second rule implementation.

AI Arena rollouts disable undo/history recording and use lightweight state cloning so CPU-only machines can run focused benchmarks without needing GPU acceleration.

## Interface

`nxs_go_ai.py` exposes:

- `NXSGoEnv`
- `MAP_VARIANTS`
- `legal_actions()`
- `step(action)`
- `observation()`
- `evaluate_position()`
- `reset()`
- `RandomAgent`
- `GreedyIsolationAgent` (menu level Normal)
- `SourceGuardAgent`
- `BridgeGuardAgent`
- `CounterRouteAgent`
- `TargetedCounterPressureAgent`
- `TacticalDefenseAgent`
- `CasualAgent` (menu level Easy: 80% random legal moves, otherwise greedy)
- `PulseAwareAgent` (menu level Hard: greedy, but judges each move by what an immediate enemy PULSE would cost)
- `play_match(...)`

## Example

```python
from nxs_go_ai import GreedyIsolationAgent, RandomAgent, play_match

result = play_match(RandomAgent(seed=1), GreedyIsolationAgent(), max_turns=80)
print(result["winner"])
print(result["stats"])
```

Run the baseline benchmark:

```powershell
python scripts\benchmark_agents.py --games 5 --max-turns 30
```

Run a focused defense-vs-greedy geometry probe:

```powershell
python scripts\benchmark_agents.py --suite defense --map contested_lanes --games 1 --max-turns 60
```

Use `--map all` for broader sweeps, but expect 60-turn all-map runs to take longer as the map library grows.

See [AI Benchmarks](AI_BENCHMARKS.md) for the historical results and their validity limits.

Turn-limit games report a structural evaluation:

- score leader
- Signal-vs-Noise margin
- live nodes, routes, and Source connectivity

## Agent State Integrity

Choosing an action must preserve the supplied environment. Apply the returned action with `step(action)` to advance the game.

Earlier versions of `BridgeGuardAgent` and its `CounterRouteAgent`, `TargetedCounterPressureAgent`, and `TacticalDefenseAgent` subclasses could erase both players' live routes while probing critical nodes during action selection. Matches involving those agents are confounded, including the historical geometry and turn-order comparisons. See the [benchmark validity notice](AI_BENCHMARKS.md#benchmark-validity-notice).

The unreleased implementation uses a read-only connectivity traversal with the candidate node excluded. Regression tests check connectivity and preservation of game state during defensive-agent selection. The [corrected baseline](AI_BENCHMARKS.md#corrected-baseline--7-october-2026-unreleased) records one run for each configured matchup and map, with full game-state checks and exact trace replay. The `neutral_bridge` cases remain diagnostic-only because their initial connectivity is invalid.

The corrected outcomes vary across maps and seats. The next evidence step is to test independent openings and broader opponents alongside human playtests. The current fixed configurations do not estimate general agent strength, and the historical affected results do not justify rule changes.

## Why This Exists

The long-term goal is to make NXS-Go measurable by intelligent play, not only human intuition.

Useful questions:

- Can random play discover meaningful structure?
- Can a greedy bridge/isolation agent dominate too easily?
- Does source defense beat pressure?
- Does bridge defense create a real attack-defense cycle?
- Are games ending by strategic isolation or by accidental collapse?
- Does adding future mechanics increase depth or only complexity?

## Open-Source Model Target

Gemma-family open-source models are a good first LLM-agent target because they are accessible, inspectable, and aligned with the local-first direction of the project.

The first Gemma-style experiment should be conservative:

1. Read the public README and playbook.
2. Inspect `observation()`.
3. Choose one legal action from `legal_actions()`.
4. Explain the reason in plain language.
5. Compare against baseline bots.

Do not optimize for a strong AI immediately. First prove that agents can understand the action space and produce legal moves consistently.
