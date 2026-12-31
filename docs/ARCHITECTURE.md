# Architecture

NXS-Go is currently a single-file Pygame prototype with focused unit tests around the core rule logic.

## Runtime

- `nxs_go.py` owns the game loop, rendering, input handling, and game state. `Game` holds the rules and state; `App` holds the start menu and the computer's turns.
- The computer opponent is a built-in agent from `nxs_go_ai.py`. It chooses from a copy of the live game, and `App` then plays that action through the normal rules.
- `nxs_go_ai.py` wraps the same rule engine for agent testing and self-play experiments.
- `scripts/build_web.py` packages the same files for browsers with pygbag. `web/` holds the browser entry point and page additions. `web/pages-workflow.yml` is the GitHub Actions workflow that publishes the result, once copied into `.github/workflows/`.
- `WIDTH`, `HEIGHT`, and `BOARD_*` define board geometry that benchmarks depend on. `SCREEN_*` and `SIDEBAR_WIDTH` only affect the window.
- `scripts/benchmark_agents.py` runs small baseline-agent matchups.
- `requirements.txt` keeps runtime dependencies minimal.
- The game is local-first and does not use network services.

## Core Concepts

- `Node`: a point in the board network. Nodes belong to Signal, Noise, or become dark.
- `Edge`: a relationship between nearby nodes.
- `Route`: directional pressure placed on an edge.
- `Source`: each player's root node. A living network must remain connected to its Source.
- `Isolation`: when a branch loses connection to its Source, it goes dark.

## Test Boundary

`tests/test_nxs_go_logic.py` focuses on deterministic rule behavior:

- source initialization
- SYNCH validity
- node and edge creation
- ROUTE ownership constraints
- PULSE capture behavior
- isolation blackout
- undo
- history export
- AI arena legal actions and bounded baseline matches

`tests/test_nxs_go_app.py` covers overlays, stray input, previews, and the computer opponent.

## Near-Term Direction

Keep the architecture simple until v0.1-A playtesting and v0.2 AI Arena testing prove the rules are understandable and strategically durable. Refactor only when it improves clarity, testability, or contribution safety.
