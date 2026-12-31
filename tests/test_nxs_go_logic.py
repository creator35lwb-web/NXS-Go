import unittest
import os
import shutil
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from nxs_go import (
    ACTION_ROUTE,
    ACTION_SYNCH,
    BOARD_BOTTOM,
    Game,
    HORIZON_TURNS,
    PLAYER_NOISE,
    PLAYER_SIGNAL,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    draw_game,
    load_fonts,
    pulse_pressure,
)
from nxs_go_ai import (
    BridgeGuardAgent,
    CounterRouteAgent,
    GreedyIsolationAgent,
    MAP_VARIANTS,
    NXSGoEnv,
    RandomAgent,
    TargetedCounterPressureAgent,
    TacticalDefenseAgent,
    play_match,
)


class NxsGoLogicTests(unittest.TestCase):
    def test_initial_sources_exist(self):
        game = Game()

        self.assertEqual(len(game.nodes), 2)
        self.assertIsNotNone(game.source_for(PLAYER_SIGNAL))
        self.assertIsNotNone(game.source_for(PLAYER_NOISE))
        self.assertEqual(game.current_player, PLAYER_SIGNAL)

    def test_synch_requires_living_network_range(self):
        game = Game()

        ok, _ = game.valid_synch_position(250, 380, PLAYER_SIGNAL)
        far_ok, reason = game.valid_synch_position(560, 380, PLAYER_SIGNAL)

        self.assertTrue(ok)
        self.assertFalse(far_ok)
        self.assertIn("living network", reason)

    def test_synch_rejects_status_panel_position(self):
        game = Game()

        ok, reason = game.valid_synch_position(150, BOARD_BOTTOM, PLAYER_SIGNAL)

        self.assertFalse(ok)
        self.assertIn("inside the board", reason)

    def test_synch_spacing_counts_every_living_node(self):
        game = Game()
        game.add_node(250, 380, PLAYER_SIGNAL)
        rival = game.add_node(330, 380, PLAYER_NOISE)

        for x in (270, 300):
            with self.subTest(x=x):
                ok, reason = game.valid_synch_position(x, 380, PLAYER_SIGNAL)
                self.assertFalse(ok)
                self.assertIn("Too close", reason)

        rival.active = False
        ok, _ = game.valid_synch_position(300, 380, PLAYER_SIGNAL)

        self.assertTrue(ok)

    def test_synch_adds_node_and_edges(self):
        game = Game()

        game.synch(250, 380)

        self.assertEqual(len(game.nodes), 3)
        self.assertEqual(len(game.edges), 1)
        self.assertEqual(game.current_player, PLAYER_NOISE)

    def test_route_assigns_direction_from_owned_endpoint(self):
        game = Game()
        game.synch(250, 380)
        game.current_player = PLAYER_SIGNAL
        game.selected_action = ACTION_ROUTE

        game.route_at(200, 380)

        self.assertEqual(len(game.edges), 1)
        edge = game.edges[0]
        self.assertEqual(edge.route_owner, PLAYER_SIGNAL)
        self.assertEqual(edge.from_id, 0)
        self.assertEqual(edge.to_id, 2)

    def test_route_replaces_opponent_route_on_contested_edge(self):
        game = Game()
        game.add_node(280, 380, PLAYER_SIGNAL)
        signal = game.add_node(430, 380, PLAYER_SIGNAL)
        game.add_node(840, 380, PLAYER_NOISE)
        game.add_node(710, 380, PLAYER_NOISE)
        noise = game.add_node(580, 380, PLAYER_NOISE)

        def contested_edge():
            return next(
                edge for edge in game.edges if {edge.a, edge.b} == {signal.id, noise.id}
            )

        edge = contested_edge()
        edge.route_owner = PLAYER_NOISE
        edge.from_id = noise.id
        edge.to_id = signal.id
        self.assertEqual(pulse_pressure(game, signal.id, PLAYER_NOISE), (1, 0))
        self.assertEqual(pulse_pressure(game, noise.id, PLAYER_SIGNAL), (0, 1))
        game.current_player = PLAYER_SIGNAL
        game.selected_action = ACTION_ROUTE

        game.route_at(460, 380)

        edge = contested_edge()
        self.assertEqual(
            (edge.route_owner, edge.from_id, edge.to_id),
            (PLAYER_SIGNAL, signal.id, noise.id),
        )
        self.assertEqual(pulse_pressure(game, signal.id, PLAYER_NOISE), (0, 1))
        self.assertEqual(pulse_pressure(game, noise.id, PLAYER_SIGNAL), (1, 0))

    def contested_game(self):
        """Signal node 2 and Noise node 3 share an edge that Noise just routed."""
        game = Game()
        game.add_node(280, 380, PLAYER_SIGNAL)
        game.add_node(400, 380, PLAYER_NOISE)
        for x in (850, 730, 610, 500):
            game.add_node(x, 380, PLAYER_NOISE)
        game.current_player = PLAYER_NOISE
        game.route_at(380, 380)
        self.assertEqual(game.edge_at(380, 380).route_owner, PLAYER_NOISE)
        return game

    def test_new_route_cannot_be_changed_on_the_next_turn(self):
        game = self.contested_game()
        game.route_at(300, 380)

        self.assertEqual(game.current_player, PLAYER_SIGNAL)
        self.assertEqual(game.turn_count, 1)
        self.assertEqual(game.edge_at(300, 380).route_owner, PLAYER_NOISE)
        self.assertIn("locked for one turn", game.message)

    def test_route_unlocks_after_any_other_action(self):
        def pulse(game):
            game.pulse()

        def synch(game):
            game.synch(150, 280)

        def route(game):
            game.route_at(200, 380)

        for action in (pulse, synch, route):
            with self.subTest(action=action.__name__):
                game = self.contested_game()
                action(game)
                self.assertEqual(game.turn_count, 2)
                game.synch(850, 280)
                self.assertEqual(game.turn_count, 3)
                game.route_at(300, 380)
                self.assertEqual(game.turn_count, 4)
                self.assertEqual(game.edge_at(300, 380).route_owner, PLAYER_SIGNAL)

    def test_undo_restores_the_route_lock(self):
        game = self.contested_game()
        locked = game.locked_edge
        game.pulse()
        self.assertIsNone(game.locked_edge)
        game.undo()
        self.assertEqual(game.locked_edge, locked)
        game.undo()
        self.assertIsNone(game.locked_edge)

    def test_ai_env_follows_the_route_lock(self):
        env = NXSGoEnv.from_game(self.contested_game())
        locked = env.game.locked_edge
        self.assertEqual(env.observation()["locked_edge"], locked)
        self.assertEqual(env.clone().game.locked_edge, locked)
        routes = [a for a in env.legal_actions() if a["type"] == ACTION_ROUTE]
        self.assertTrue(routes)
        self.assertNotIn(locked, [(a["a"], a["b"]) for a in routes])

        a, b = locked
        result = env.step({"type": ACTION_ROUTE, "a": a, "b": b, "from_id": a, "to_id": b})
        self.assertEqual(result.info["error"], "locked_edge")
        self.assertEqual(env.game.turn_count, 1)

    def test_route_rejects_completed_game(self):
        game = Game()
        game.synch(250, 380)
        game.current_player = PLAYER_SIGNAL
        game.selected_action = ACTION_ROUTE
        game.winner = PLAYER_SIGNAL
        turn_count = game.turn_count

        game.route_at(200, 380)

        edge = game.edges[0]
        self.assertIsNone(edge.route_owner)
        self.assertEqual(game.turn_count, turn_count)
        self.assertEqual(game.message, "Game is already complete.")

    def test_route_hover_render_does_not_crash(self):
        pygame.init()
        try:
            screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            fonts = load_fonts()
            game = Game()
            game.show_help = False
            game.synch(250, 380)
            game.current_player = PLAYER_SIGNAL
            game.selected_action = ACTION_ROUTE
            edge = game.edges[0]
            a = game.node_by_id(edge.a)
            b = game.node_by_id(edge.b)
            midpoint = ((a.pos[0] + b.pos[0]) // 2, (a.pos[1] + b.pos[1]) // 2)

            draw_game(screen, game, fonts, midpoint)
        finally:
            pygame.quit()

    def test_pulse_captures_overloaded_node(self):
        game = Game()
        victim = game.add_node(250, 380, PLAYER_NOISE)
        game.current_player = PLAYER_SIGNAL
        edge = game.edges[0]
        edge.route_owner = PLAYER_SIGNAL
        edge.from_id = 0
        edge.to_id = victim.id

        game.pulse()

        self.assertEqual(victim.owner, PLAYER_SIGNAL)
        self.assertFalse(victim.is_source)

    def test_isolation_removes_disconnected_branch(self):
        game = Game()
        bridge = game.add_node(280, 380, PLAYER_SIGNAL)
        branch = game.add_node(420, 380, PLAYER_SIGNAL)
        game.rebuild_edges()

        bridge.owner = PLAYER_NOISE
        game.rebuild_edges()
        removed = game.resolve_isolation()

        self.assertEqual(removed, 2)
        self.assertFalse(bridge.active)
        self.assertFalse(branch.active)

    def test_undo_restores_previous_completed_action(self):
        game = Game()

        game.synch(250, 380)
        self.assertEqual(len(game.nodes), 3)

        game.undo()

        self.assertEqual(len(game.nodes), 2)
        self.assertEqual(game.current_player, PLAYER_SIGNAL)
        self.assertIsNone(game.winner)
        self.assertEqual(game.turn_count, 0)

    def test_horizon_scoring_resolves_unfinished_game(self):
        game = Game()
        game.turn_count = HORIZON_TURNS - 1

        game.synch(250, 380)

        self.assertEqual(game.winner, PLAYER_SIGNAL)
        self.assertEqual(game.winner_reason, "horizon scoring")

    def test_save_history_writes_markdown_file(self):
        game = Game()
        game.synch(250, 380)

        test_output = Path(".test_history_output").resolve()
        if test_output.exists():
            shutil.rmtree(test_output)
        test_output.mkdir()

        cwd = Path.cwd()
        try:
            os.chdir(test_output)
            path = game.save_history()
            self.assertTrue(path.exists())
            content = path.read_text(encoding="utf-8")
            self.assertIn("NXS-Go Session History", content)
            self.assertIn("Final Network Status", content)
            self.assertIn("Horizon Evaluation", content)
            self.assertIn("SYNCH", content)
        finally:
            os.chdir(cwd)
            if test_output.exists() and test_output.name == ".test_history_output":
                shutil.rmtree(test_output)

    def test_ai_env_exposes_initial_observation_and_legal_actions(self):
        env = NXSGoEnv()
        observation = env.reset()
        actions = env.legal_actions()

        self.assertEqual(observation["current_player"], PLAYER_SIGNAL)
        self.assertEqual(observation["map_variant"], "default")
        self.assertEqual(len(observation["nodes"]), 2)
        self.assertEqual(observation["evaluation"]["leader"], "Even")
        self.assertTrue(any(action["type"] == ACTION_SYNCH for action in actions))

    def test_ai_env_step_advances_turn_with_synch(self):
        env = NXSGoEnv()
        env.reset()
        action = next(action for action in env.legal_actions() if action["type"] == ACTION_SYNCH)

        result = env.step(action)

        self.assertFalse(result.done)
        self.assertEqual(result.observation["current_player"], PLAYER_NOISE)
        self.assertEqual(len(result.observation["nodes"]), 3)

    def test_ai_env_disables_undo_history_recording(self):
        env = NXSGoEnv()
        env.reset()
        action = next(action for action in env.legal_actions() if action["type"] == ACTION_SYNCH)

        env.step(action)

        self.assertFalse(env.game.record_undo)
        self.assertFalse(env.game.record_history)
        self.assertEqual(env.game.undo_stack, [])

    def test_ai_env_rejects_route_from_unowned_endpoint(self):
        env = NXSGoEnv()
        env.reset()
        env.step({"type": ACTION_SYNCH, "x": 250, "y": 380})
        invalid_route = {
            "type": ACTION_ROUTE,
            "a": 0,
            "b": 2,
            "from_id": 2,
            "to_id": 0,
        }

        result = env.step(invalid_route)

        self.assertEqual(result.info["error"], "invalid_edge")
        edge = env.game.edges[0]
        self.assertIsNone(edge.route_owner)
        self.assertEqual(env.game.current_player, PLAYER_NOISE)

    def test_ai_env_rejects_route_with_non_endpoint_target(self):
        env = NXSGoEnv()
        env.reset()
        env.step({"type": ACTION_SYNCH, "x": 250, "y": 380})
        invalid_route = {
            "type": ACTION_ROUTE,
            "a": 0,
            "b": 2,
            "from_id": 0,
            "to_id": 999,
        }

        result = env.step(invalid_route)

        self.assertEqual(result.info["error"], "invalid_edge")
        edge = env.game.edges[0]
        self.assertIsNone(edge.route_owner)
        self.assertEqual(env.game.current_player, PLAYER_NOISE)

    def test_ai_env_synch_actions_stay_out_of_status_panel(self):
        env = NXSGoEnv()
        env.reset()
        synch_actions = [
            action for action in env.legal_actions() if action["type"] == ACTION_SYNCH
        ]

        self.assertTrue(synch_actions)
        self.assertTrue(
            all(action["y"] <= BOARD_BOTTOM - 36 for action in synch_actions)
        )

    def test_greedy_agent_returns_legal_action(self):
        env = NXSGoEnv()
        env.reset()
        action = GreedyIsolationAgent().choose_action(env)

        self.assertIn(action, env.legal_actions())

    def test_bridge_guard_agent_returns_legal_action(self):
        env = NXSGoEnv()
        env.reset()
        action = BridgeGuardAgent().choose_action(env)

        self.assertIn(action, env.legal_actions())

    def test_counter_route_agent_returns_legal_action(self):
        env = NXSGoEnv()
        env.reset()
        action = CounterRouteAgent().choose_action(env)

        self.assertIn(action, env.legal_actions())

    def test_targeted_counter_pressure_agent_returns_legal_action(self):
        env = NXSGoEnv()
        env.reset()
        action = TargetedCounterPressureAgent().choose_action(env)

        self.assertIn(action, env.legal_actions())

    def test_tactical_defense_agent_returns_legal_action(self):
        env = NXSGoEnv(map_variant="contested_lanes")
        env.reset()
        action = TacticalDefenseAgent().choose_action(env)

        self.assertIn(action, env.legal_actions())

    def test_baseline_agents_can_play_bounded_match(self):
        result = play_match(RandomAgent(seed=7), GreedyIsolationAgent(), max_turns=8)

        self.assertLessEqual(result["turns"], 8)
        self.assertIn("stats", result)
        self.assertIn("winner_reason", result)
        self.assertIn("evaluation", result)
        self.assertIn("leader", result["evaluation"])
        self.assertIn(PLAYER_SIGNAL, result["stats"])

    def test_ai_env_map_variants_reset(self):
        for variant in MAP_VARIANTS:
            with self.subTest(variant=variant):
                env = NXSGoEnv(map_variant=variant)
                observation = env.reset()
                self.assertEqual(observation["map_variant"], variant)
                self.assertGreaterEqual(len(observation["nodes"]), 2)
                self.assertTrue(env.legal_actions())


if __name__ == "__main__":
    unittest.main()
