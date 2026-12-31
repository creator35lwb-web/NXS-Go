<p align="center">
  <img src="assets/logo.svg" alt="NXS-Go logo" width="520">
</p>

# NXS-Go

NXS-Go is a local-first abstract strategy game about connection, pressure, and isolation.

Play against the computer or a friend on the same machine. Two players build living networks from their Sources. They route pressure through edges, capture weak points, and try to trigger isolation. A branch that loses connection to its Source goes dark.

The board uses a 2.5D depth-field view: the rules remain graph-based, while shadows, perspective lines, and visual layering make network depth easier to read.

Current status: **v0.2 AI Arena experiments**.

Human playtest status: **controlled local hotseat feedback wanted**.

## v0.1 Scope

The first playable prototype focuses on the core loop:

1. **SYNCH**: place a node near your living network.
2. **ROUTE**: direct flow along an edge. A new route is locked for one turn.
3. **PULSE**: resolve route pressure and capture overloaded opponent nodes.
4. **Isolation check**: disconnected branches go dark.

Advanced asymmetry such as Signal Amplify and Noise Ghost Node is intentionally deferred until the base loop is stable.

## Quick Start

Clone the repo:

```powershell
git clone https://github.com/creator35lwb-web/NXS-Go
cd NXS-Go
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the prototype:

```powershell
python nxs_go.py
```

## Play in a Browser

The same game runs in a phone or desktop browser. To publish it on GitHub Pages, do this once:

1. In the repository's **Settings > Pages**, set **Source** to **GitHub Actions**.
2. Copy `web/pages-workflow.yml` to `.github/workflows/web.yml` on `main`.

After that, every push to `main` publishes the game at <https://creator35lwb-web.github.io/NXS-Go/>.

To try it on your own computer, run this and open <http://localhost:8000>:

```powershell
python -m pip install -r web/requirements.txt
python scripts/build_web.py
python -m pygbag --ume_block 0 build/nxs-go
```

The files that get published are in `build/web-site`. Players need an internet connection, because the page loads its Python runtime from `pygame-web.github.io`.

## Controls

Everything works with a mouse or by touch, using the buttons on the right. Drag to aim and let go to act; let go somewhere else to cancel. The PULSE button first shows what would be captured, and a second press fires it.

Keyboard shortcuts:

- `M`: open/close the mode menu (2 Players, or Computer: Easy, Normal, Hard)
- `H`: open/close in-game help
- `E`: open/close event history
- `U`: undo last completed action (against the computer, back to your previous turn)
- `S`: save session history to `history/`
- `1`: select SYNCH
- `2`: select ROUTE
- `3`: select PULSE
- `Space`: execute PULSE
- `[` / `]`: lower/raise 2.5D tilt view
- `R`: restart in the same mode
- `Esc`: quit

With SYNCH selected, the shaded area shows where you can build and the cursor previews the new node. With ROUTE selected, point at an edge to see whether PULSE would capture its target.

PULSE fires only from `Space` or the FIRE PULSE button, never from a click on the board.

## First Play

1. Start the game and choose a mode. Computer: Easy is a good first opponent. The help panel opens automatically.
2. Tap, click, or press `H` to close the help after reading it.
3. Signal starts on the blue Source ring.
4. Choose SYNCH, then pick a spot inside the shaded area to place a connected node.
5. Noise takes the next turn. The computer plays Noise for you and a white ring marks its last move; in 2 Players mode, repeat near the red Source.
6. Choose ROUTE, then pick an edge touching one of your nodes to create an arrow.
7. Press the PULSE button twice, or `Space` once, when you want to resolve pressure.

If a branch loses connection to its Source, it goes dark.

Press `S` any time to save the session history as a Markdown file. The saved history is useful for reviewing how a move created pressure, capture, or isolation.

For a more detailed guide, see `docs/PLAYBOOK.md`.

## Human Playtest

NXS-Go needs human competition feedback before broad AI-agent review.

Run a local hotseat best-of-3 set, then open a GitHub issue with the **Human Playtest Feedback** template.

See `docs/HUMAN_PLAYTEST.md`.

Best feedback includes a saved history file from `history/`, a screenshot of a confusing board state, and whether both players wanted a rematch.

## Winning Pattern

The basic pattern is:

```text
Build from Source -> route pressure into weak nodes -> capture bridges -> trigger blackout
```

The game does not use points yet. For v0.1-A, advantage is shown as network structure:

- live nodes
- routed edges
- whether the Source is still connected

You win by keeping your Source alive while making the opponent's Source/network go dark.

If neither Source is isolated after 60 completed turns, Horizon Scoring awards the game to the structurally stronger living network.

## Test

Run the core logic tests:

```powershell
python -m unittest discover -s tests
```

## AI Arena

NXS-Go includes an early agent-facing environment in `nxs_go_ai.py`.

It exposes legal actions, observations, rewards, and baseline bots so the game can be tested by simple agents before future self-play work.

See `docs/AI_ARENA.md`.

Run a small baseline benchmark:

```powershell
python scripts\benchmark_agents.py --games 5 --max-turns 30
```

Run a focused defense-vs-greedy geometry probe:

```powershell
python scripts\benchmark_agents.py --suite defense --map contested_lanes --games 1 --max-turns 60
```

The current AI task is to decide whether the one-turn route lock is enough. It reduces repeated positions, but defensive agents still go in circles. See the [route-lock baseline](docs/AI_BENCHMARKS.md#route-lock-baseline--31-december-2026-unreleased).

Turn-limit benchmark games include structural score leaders so experiments still produce evidence when no Source is isolated.

Historical matches involving `BridgeGuardAgent`, `CounterRouteAgent`, `TargetedCounterPressureAgent`, or `TacticalDefenseAgent` are confounded: choosing an action could erase live routes for both players. Their old results cannot establish defensive strength, geometry effects, or the need for new mechanics. See the [benchmark validity notice](docs/AI_BENCHMARKS.md#benchmark-validity-notice).

The unreleased implementation now probes connectivity without changing the live game. A [corrected baseline](docs/AI_BENCHMARKS.md#corrected-baseline--7-october-2026-unreleased) records one run per configured matchup and map under the earlier rules, with state-preservation and replay checks. Its outcomes vary by agent, map, and seat; broader comparisons and human playtests are still needed before drawing balance conclusions.

The AI Arena is designed for CPU-first development. Focused benchmarks do not require a GPU.

## Project Docs

- `ROADMAP.md`: milestone direction from v0.1-A to v1.0
- `CONTRIBUTING.md`: contribution guide and design rule
- `SECURITY.md`: local-first security and privacy policy
- `docs/ARCHITECTURE.md`: current code structure and rule boundary
- `docs/AI_ARENA.md`: agent interface and baseline bot direction
- `docs/AI_BENCHMARKS.md`: early baseline-agent results
- `docs/HUMAN_PLAYTEST.md`: local human playtest guide and feedback questions
- `docs/PLAYBOOK.md`: first-game guidance and winning pattern
- `LICENSE`: MIT license

## Current Design Rule

Connection is life.

Isolation is defeat.

## Next Milestone

Playtest **v0.1-A** before adding asymmetric abilities.

Answer these questions first:

- Does SYNCH feel clear?
- Does ROUTE feel like intention?
- Does PULSE explain why nodes change owner?
- Does isolation feel immediate and meaningful?
- Can both players understand why a branch went dark?

Only after those answers are clear should v0.4 add:

- Signal Amplify
- Noise Ghost Node
- stronger visual feedback
