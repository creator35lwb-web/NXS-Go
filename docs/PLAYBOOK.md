# Playbook

NXS-Go is won through connection, pressure, and isolation.

The current board is a 2.5D depth-field view. Nodes and edges still use the same rules, but visual depth helps you read pressure and connection more naturally.

Use `[` and `]` to adjust the tilt view when dense defensive clusters hide bridges. Hover over an edge to highlight its endpoints before routing.

## Goal

Keep your Source alive while causing the opponent's network to lose connection and go dark.

If neither Source falls after 60 completed turns, Horizon Scoring awards the game to the stronger living network.

## First Game

1. Start the game with `python nxs_go.py` and choose a mode.
2. Read the startup help.
3. Press `H` to close the help.
4. Use `1` for SYNCH and place a node near your Source.
5. Use `2` for ROUTE and click a valid edge touching your network.
6. Use `3` or `Space` for PULSE when you want to resolve pressure.
7. Watch for bridges. Capturing a bridge can isolate a whole branch.

## Winning Pattern

```text
Build from Source -> route pressure into weak nodes -> capture bridges -> trigger blackout
```

## What To Notice

- A large network is fragile if it depends on one bridge.
- A route is strongest when it creates pressure on a strategic connection.
- A capture matters most when it changes the shape of the network.
- Isolation is more decisive than raw node count.
- The horizon makes delay costly: if no Source falls, structure decides.
- Dense clusters can hide bridges. Use tilt and hover inspection before choosing ROUTE.

## Three Rules Players Often Miss

### One route per edge

Edges form automatically between any two living nodes within 150 pixels, including your nodes and your opponent's. Each edge holds one route at most. Your ROUTE arrow starts at your end of the edge (if you own both ends, at the end nearer your click), and it replaces whatever route the edge already had, including your opponent's.

That makes an edge between your node and an opponent's node contested ground. PULSE captures a node when its incoming routes outnumber its exits (the routes its owner points out of it), and a Source counts as two extra exits. So overwriting your opponent's arrow on a contested edge swings pressure both ways: your node gains an exit and sheds an incoming route, while their node loses an exit and takes an incoming route.

### A new route is locked for one turn

After you place a route, nobody can change that edge on the next turn. A lock marks it while ROUTE is selected. Any action unlocks it, but if that action is another ROUTE, the newly routed edge is locked instead.

So you cannot flip your opponent's arrow straight back. Answer somewhere else: add an exit to the threatened node, build a second connection, or start a threat of your own.

### Every living node needs space

A new node must land within 150 pixels of one of your living nodes and at least 36 pixels from every living node, yours or your opponent's. Closer placements are rejected with "Too close to an existing node."

So every node you place also claims space. A node dropped into a narrow gap can block your opponent from building there. Nodes that have gone dark no longer claim space.

## Playtest Questions

- Did you understand why a move was legal or illegal?
- Did PULSE explain why ownership changed?
- Did blackout feel connected to your previous choices?
- Did the winner feel clear before the final collapse?
