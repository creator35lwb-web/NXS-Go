"""Connectivity and decision-state regressions for the built-in policies."""

import copy
from functools import partial
import unittest

import nxs_go_ai
from nxs_go import Game, PLAYER_NOISE, PLAYER_SIGNAL
from nxs_go_ai import (
    BridgeGuardAgent,
    CasualAgent,
    CounterRouteAgent,
    GreedyIsolationAgent,
    NXSGoEnv,
    PulseAwareAgent,
    RandomAgent,
    SourceGuardAgent,
    TacticalDefenseAgent,
    TargetedCounterPressureAgent,
)


AGENT_FACTORIES = {
    RandomAgent: partial(RandomAgent, seed=7),
    GreedyIsolationAgent: GreedyIsolationAgent,
    SourceGuardAgent: SourceGuardAgent,
    BridgeGuardAgent: BridgeGuardAgent,
    CounterRouteAgent: CounterRouteAgent,
    TargetedCounterPressureAgent: TargetedCounterPressureAgent,
    TacticalDefenseAgent: TacticalDefenseAgent,
    CasualAgent: partial(CasualAgent, seed=7),
    PulseAwareAgent: PulseAwareAgent,
}


class AgentStateIntegrityTests(unittest.TestCase):
    def routed_env(self):
        env = NXSGoEnv()
        game = env.game
        game.add_node(280, 380, PLAYER_SIGNAL)
        game.add_node(430, 380, PLAYER_SIGNAL)
        game.add_node(840, 380, PLAYER_NOISE)
        game.add_node(710, 380, PLAYER_NOISE)
        game.add_node(580, 380, PLAYER_NOISE)
        # Include an opposing route on the contested edge, so probing Signal's
        # nodes must preserve both friendly routes and incoming enemy pressure.
        for edge in game.edges:
            first = game.node_by_id(edge.a)
            second = game.node_by_id(edge.b)
            origin = second if first.owner != second.owner else first
            edge.route_owner = origin.owner
            edge.from_id = origin.id
            edge.to_id = edge.other(origin.id)
        game.turn_count = 12
        return env

    def test_critical_node_probe_preserves_full_game_state(self):
        for actor in (PLAYER_SIGNAL, PLAYER_NOISE):
            with self.subTest(actor=actor):
                env = self.routed_env()
                before = copy.deepcopy(vars(env.game))

                critical = BridgeGuardAgent()._critical_owned_node_ids(env, actor)

                self.assertEqual(critical, {2} if actor == PLAYER_SIGNAL else {4, 5})
                self.assertEqual(vars(env.game), before)

    def test_all_builtin_agents_have_state_integrity_cases(self):
        # Discover module-defined policies, including inherited choose_action
        # methods, without treating the Agent protocol as an implementation.
        agent_types = {
            value
            for value in vars(nxs_go_ai).values()
            if isinstance(value, type)
            and value.__module__ == nxs_go_ai.__name__
            and value is not nxs_go_ai.Agent
            and callable(getattr(value, "choose_action", None))
        }
        self.assertEqual(
            set(AGENT_FACTORIES),
            agent_types,
            "Keep AGENT_FACTORIES in sync with the built-in agent classes.",
        )

    def test_agent_choices_preserve_full_game_state(self):
        for agent_type, agent_factory in AGENT_FACTORIES.items():
            for actor in (PLAYER_SIGNAL, PLAYER_NOISE):
                with self.subTest(agent=agent_type.__name__, actor=actor):
                    env = self.routed_env()
                    env.game.current_player = actor
                    legal_before = env.legal_actions()
                    before = copy.deepcopy(vars(env.game))
                    agent = agent_factory()
                    self.assertIs(type(agent), agent_type)

                    action = agent.choose_action(env)

                    self.assertEqual(vars(env.game), before)
                    self.assertIn(action, legal_before)

    def test_redundant_connections_are_not_critical(self):
        env = self.routed_env()
        env.game.add_node(240, 450, PLAYER_SIGNAL)
        env.game.add_node(370, 450, PLAYER_SIGNAL)

        self.assertEqual(
            BridgeGuardAgent()._critical_owned_node_ids(env, PLAYER_SIGNAL), set()
        )

    def test_disconnected_owned_node_is_not_critical(self):
        env = self.routed_env()
        env.game.add_node(100, 100, PLAYER_SIGNAL)

        self.assertEqual(
            BridgeGuardAgent()._critical_owned_node_ids(env, PLAYER_SIGNAL), {2}
        )

    def test_no_living_source_has_no_critical_nodes(self):
        env = self.routed_env()
        env.game.source_for(PLAYER_SIGNAL).active = False

        self.assertEqual(
            BridgeGuardAgent()._critical_owned_node_ids(env, PLAYER_SIGNAL), set()
        )

    def test_excluding_bridge_disconnects_branch_without_mutation(self):
        env = self.routed_env()
        before = copy.deepcopy(vars(env.game))

        self.assertEqual(
            env.game.connected_owned_ids(0, PLAYER_SIGNAL, excluded_node_id=2), {0}
        )
        self.assertEqual(vars(env.game), before)
        self.assertEqual(env.game.connected_owned_ids(0, PLAYER_SIGNAL), {0, 2, 3})

    def test_excluding_leaf_keeps_upstream_connection(self):
        game = self.routed_env().game

        self.assertEqual(
            game.connected_owned_ids(0, PLAYER_SIGNAL, excluded_node_id=3), {0, 2}
        )

    def test_excluding_source_returns_empty_connection(self):
        game = self.routed_env().game

        self.assertEqual(
            game.connected_owned_ids(0, PLAYER_SIGNAL, excluded_node_id=0), set()
        )

    def test_excluding_opponent_or_absent_node_preserves_connection(self):
        game = self.routed_env().game
        for excluded in (6, 999):
            with self.subTest(excluded=excluded):
                self.assertEqual(
                    game.connected_owned_ids(
                        0, PLAYER_SIGNAL, excluded_node_id=excluded
                    ),
                    {0, 2, 3},
                )

    def test_traversal_does_not_cross_opponent_or_inactive_nodes(self):
        for active, owner in ((False, PLAYER_SIGNAL), (True, PLAYER_NOISE)):
            with self.subTest(active=active, owner=owner):
                game = Game()
                bridge = game.add_node(280, 380, PLAYER_SIGNAL)
                game.add_node(430, 380, PLAYER_SIGNAL)
                bridge.active = active
                bridge.owner = owner

                self.assertEqual(game.connected_owned_ids(0, PLAYER_SIGNAL), {0})


if __name__ == "__main__":
    unittest.main()
