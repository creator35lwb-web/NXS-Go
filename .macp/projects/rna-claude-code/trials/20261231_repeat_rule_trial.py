"""Compare anti-loop rules on the defender-versus-Greedy benchmark cases.

    python .macp/projects/rna-claude-code/trials/20261231_repeat_rule_trial.py --rule no-repeat

Rules: "off" (before 31 December 2026), "lock" (the shipped one-turn route lock),
and "no-repeat" (the lock, plus no ROUTE may recreate an earlier position).
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

from benchmark_agents import build_agent, build_matchups
from nxs_go import Game
from nxs_go_ai import MAP_VARIANTS, NXSGoEnv


class NoRepeatEnv(NXSGoEnv):
    seen = frozenset()

    def clone(self):
        env = super().clone()
        env.seen = self.seen
        return env

    def legal_actions(self):
        nodes, routes = self.position_key()
        by_edge = {route[:2]: route for route in routes}

        def is_new(action):
            if action["type"] != "ROUTE":
                return True
            edge = self._edge_by_key(action["a"], action["b"])
            route = (edge.a, edge.b, self.game.current_player, action["from_id"])
            after = {**by_edge, (edge.a, edge.b): route}
            return (nodes, tuple(sorted(after.values()))) not in self.seen

        return [action for action in super().legal_actions() if is_new(action)]


def play(rule, map_variant, signal, noise):
    env = (NoRepeatEnv if rule == "no-repeat" else NXSGoEnv)(map_variant=map_variant)
    env.reset()
    agents = {"Signal": build_agent(signal, 1), "Noise": build_agent(noise, 10000)}
    seen = {env.position_key()}
    repeats = 0
    while not env.game.winner:
        env.seen = frozenset(seen)
        env.step(agents[env.game.current_player].choose_action(env))
        position = env.position_key()
        repeats += position in seen
        seen.add(position)
    return env.game, repeats


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rule", choices=("off", "lock", "no-repeat"), default="lock")
    parser.add_argument("--map", choices=MAP_VARIANTS, action="append")
    args = parser.parse_args()
    if args.rule == "off":
        Game.is_locked = lambda self, edge: False

    total = games = 0
    for map_variant in args.map or MAP_VARIANTS:
        for signal, noise in build_matchups("defense"):
            game, repeats = play(args.rule, map_variant, signal, noise)
            total += repeats
            games += 1
            print(f"{map_variant:16} {signal:>8} v {noise:8} {game.winner:7} "
                  f"{game.winner_reason:17} turns {game.turn_count:2} repeated {repeats}", flush=True)
    print(f"{args.rule}: {games} games, {total / games:.1f} repeated turns per game")


if __name__ == "__main__":
    main()
