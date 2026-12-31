# Changelog

## Unreleased

- **Rule change:** a new route is now locked for one turn, so players can no longer flip the same arrow back and forth forever. The board marks the locked route, and AI agents follow the same rule. Benchmarks recorded before this change used the old rule.
- Added a baseline for the new rule, repeated-turn counts in benchmark output, a `levels` benchmark suite for the computer levels, and `--random-openings`.
- Added a browser version for phones and desktops, with a script to build it and a ready-made workflow for publishing it to GitHub Pages.
- Replaced the top buttons and bottom panel with a sidebar of large buttons, so the whole game can be played by touch. Undo, History, Help, Menu, and Save no longer need a keyboard.
- Moves now happen when the mouse button or finger lifts, so players can drag to aim or cancel.
- ROUTE accepts near misses and previews the arrow's direction before it is placed.
- Bundled the Chakra Petch font (SIL Open Font License) so text fits the same way everywhere.
- Added play against the computer (Easy, Normal, Hard) with a start menu. The computer plays Noise, and a white ring marks its last move.
- Added `CasualAgent` (Easy) and `PulseAwareAgent` (Hard); Normal is the existing `GreedyIsolationAgent`.
- Added a SYNCH reach overlay and a placement preview that says why a position is not allowed.
- Fixed stray board clicks firing PULSE after the previous player pulsed.
- Fixed clicks and action keys reaching the board behind the help and history screens.
- Fixed saved histories losing the opening of long games, and the history screen hiding the newest events.
- Fixed the route hint, which could show "1>1" for a route that would not capture and ignored overwritten routes.
- Fixed overlapping text in the status panel.
- Documented two easily missed rules in the Playbook: each edge holds one route, which either endpoint's owner can overwrite, and new nodes must keep 36 pixels from every living node. Added tests pinning both rules.
- Fixed defensive-agent critical-node analysis to preserve live nodes, edges, and routes while choosing an action; added connectivity and state-preservation regression tests.
- Marked historical BridgeGuard-family benchmarks as confounded by route erasure and suspended affected design conclusions.
- Recorded a corrected 144-case baseline with one run per configured matchup/map, game-state preservation checks, and exact trace replay; separated the diagnostic-only `neutral_bridge` results.
- Added early AI Arena interface in `nxs_go_ai.py`.
- Added baseline agents for random play, source guarding, and greedy isolation.
- Added AI Arena documentation.
- Added tests for legal actions, environment stepping, and bounded baseline matches.
- Added baseline benchmark runner and first benchmark notes.
- Added BridgeGuard benchmark hypothesis and agent.
- Added structural scoring for turn-limit AI benchmark games.
- Added Horizon Scoring as a finite 60-turn game rule.
- Added CounterRoute active-defense hypothesis agent.
- Added Targeted Counter-Pressure hypothesis agent.
- Added 2.5D depth-field board rendering to improve network readability.
- Added adjustable tilt controls and route hover inspection for dense clusters.
- Added AI Arena map variants for geometry/search experiments.
- Added contested-lane, forked-bridge, and center-cross benchmark maps.
- Added a focused benchmark `--suite defense` option.
- Added TacticalDefense one-ply search agent and benchmark notes.
- Optimized AI Arena rollouts by disabling undo/history recording and using lightweight state cloning.
- Added human playtest guide and GitHub playtest feedback issue template.
- Clarified human playtest setup, solo fallback, and feedback checklist.
- Added MACP v2.2 XV <-> G0 collaboration protocol for external AI analysis handoffs.
- Fixed ROUTE so completed games cannot advance beyond horizon scoring.
- Improved dense-board readability with focused route hover, pulse pressure labels, and a game-over overlay.

## v0.1-A Public Baseline

- Added local hotseat Pygame prototype.
- Added Signal vs Noise core loop: SYNCH, ROUTE, PULSE, and isolation.
- Added startup help, event history, undo, and local history export.
- Added unit tests for core rule behavior.
- Added public project docs, roadmap, security policy, and contribution guide.
- Kept private design thesis and agent prompts out of the public repository.
