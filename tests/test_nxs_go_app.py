"""Window behavior: overlays, stray clicks, previews, and the computer opponent."""

import os
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

import nxs_go
from nxs_go import (
    ACTION_PULSE,
    ACTION_ROUTE,
    ACTION_SYNCH,
    BUTTON_AGAIN,
    BUTTON_HELP,
    BUTTON_HISTORY,
    BUTTON_MENU,
    BUTTON_UNDO,
    COMPUTER_DELAY_MS,
    GAME_MODES,
    HISTORY_EVENT_GAP,
    HISTORY_LINE_HEIGHT,
    PLAYER_NOISE,
    PLAYER_SIGNAL,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    App,
    Game,
    draw_game,
    game_over_buttons,
    handle_click,
    handle_key,
    history_save_button,
    load_fonts,
    menu_button_rects,
    pressure_after_route,
    recent_events,
    resume_button,
    sidebar_buttons,
)
from nxs_go_ai import NXSGoEnv, build_opponent

BOARD_SPOT = (250, 380)


def open_game() -> Game:
    game = Game()
    game.show_help = False
    return game


class InputTests(unittest.TestCase):
    def test_click_on_help_only_closes_it(self):
        game = Game()
        self.assertTrue(game.show_help)
        handle_click(game, BOARD_SPOT)
        self.assertFalse(game.show_help)
        self.assertEqual(game.turn_count, 0)
        handle_click(game, BOARD_SPOT)
        self.assertEqual(game.turn_count, 1)

    def test_space_does_not_pulse_behind_an_overlay(self):
        game = Game()
        handle_key(game, pygame.K_SPACE)
        self.assertEqual(game.turn_count, 0)
        handle_key(game, pygame.K_e)
        handle_key(game, pygame.K_SPACE)
        self.assertEqual(game.turn_count, 0)

    def test_stray_clicks_never_pulse(self):
        game = open_game()
        handle_key(game, pygame.K_SPACE)
        self.assertEqual(game.turn_count, 1)
        self.assertEqual(game.selected_action, ACTION_PULSE)
        for pos in ((900, 300), (400, 30)):
            handle_click(game, pos)
        self.assertEqual(game.turn_count, 1)
        self.assertEqual(game.current_player, PLAYER_NOISE)

    def test_pulse_button_arms_first_then_fires(self):
        game = open_game()
        pulse = sidebar_buttons()[ACTION_PULSE].center
        handle_click(game, pulse)
        self.assertEqual((game.turn_count, game.selected_action), (0, ACTION_PULSE))
        handle_click(game, pulse)
        self.assertEqual(game.turn_count, 1)

    def test_near_miss_picks_a_line_the_player_can_route(self):
        game = open_game()
        game.add_node(270, 380, PLAYER_SIGNAL)
        game.add_node(270, 440, PLAYER_NOISE)
        game.add_node(150, 440, PLAYER_NOISE)
        game.selected_action = ACTION_ROUTE
        # Closest line joins two enemy nodes; the friendly one is within reach.
        handle_click(game, (152, 422))
        self.assertEqual(game.turn_count, 1)
        self.assertEqual(game.last_move[0], 0)


class HistoryTests(unittest.TestCase):
    def test_saved_history_covers_a_full_game(self):
        game = open_game()
        game.synch(*BOARD_SPOT)
        while not game.winner:
            game.pulse()
        self.assertGreater(len(game.history), 40)
        previous = os.getcwd()
        with tempfile.TemporaryDirectory() as folder:
            os.chdir(folder)
            try:
                text = game.save_history().read_text(encoding="utf-8")
            finally:
                os.chdir(previous)
        self.assertIn("Signal SYNCH node 2.", text)
        self.assertIn("Horizon scoring resolved the game.", text)

    def test_history_screen_shows_newest_events(self):
        pygame.font.init()
        history = [f"event {idx} " + "word " * 40 for idx in range(30)]
        events = recent_events(history, pygame.font.Font(None, 18), 400, 300)
        self.assertLess(len(events), 30)
        self.assertTrue(events[-1][0].startswith("event 29"))
        self.assertLessEqual(sum(
            len(lines) * HISTORY_LINE_HEIGHT + HISTORY_EVENT_GAP for lines in events
        ), 300)


class RoutePreviewTests(unittest.TestCase):
    def test_preview_matches_the_real_result(self):
        # Empty, already ours, and an enemy exit that the new route would overwrite.
        for owner in (None, PLAYER_SIGNAL, PLAYER_NOISE):
            with self.subTest(route_owner=owner):
                game = open_game()
                mine = game.add_node(500, 380, PLAYER_SIGNAL)
                enemy = game.add_node(600, 380, PLAYER_NOISE)
                edge = game.edges[0]
                if owner:
                    start = mine if owner == PLAYER_SIGNAL else enemy
                    edge.route_owner = owner
                    edge.from_id, edge.to_id = start.id, edge.other(start.id)
                predicted = pressure_after_route(game, edge, enemy.id)
                edge.route_owner = PLAYER_SIGNAL
                edge.from_id, edge.to_id = mine.id, enemy.id
                self.assertEqual(
                    predicted, nxs_go.pulse_pressure(game, enemy.id, PLAYER_SIGNAL)
                )


class ComputerOpponentTests(unittest.TestCase):
    def start(self, level: str) -> App:
        app = App()
        app.start(level)
        app.game.show_help = False
        return app

    def tap(self, app: App, pos: tuple[int, int]) -> None:
        app.press(pos)
        app.release(pos, touch=True)

    def computer_replies(self, app: App) -> None:
        app.update(0)
        app.update(COMPUTER_DELAY_MS)

    def test_menu_starts_each_mode(self):
        for idx, (level, _, _) in enumerate(GAME_MODES):
            by_click, by_key = App(), App()
            by_click.handle_click(menu_button_rects()[idx].center)
            by_key.handle_key(pygame.K_1 + idx)
            for app in (by_click, by_key):
                self.assertFalse(app.show_menu)
                self.assertEqual(app.game.computer_level, level)
                self.assertEqual(app.game.turn_count, 0)

    def test_two_player_mode_never_moves_by_itself(self):
        app = self.start(None)
        app.game.synch(*BOARD_SPOT)
        self.computer_replies(app)
        self.assertEqual(app.game.turn_count, 1)

    def test_computer_waits_then_replies_once(self):
        app = self.start("normal")
        app.handle_click(BOARD_SPOT)
        app.update(0)
        app.update(COMPUTER_DELAY_MS - 1)
        self.assertEqual(app.game.turn_count, 1)
        app.update(COMPUTER_DELAY_MS)
        app.update(COMPUTER_DELAY_MS * 5)
        self.assertEqual(app.game.turn_count, 2)
        self.assertEqual(app.game.current_player, PLAYER_SIGNAL)
        self.assertTrue(app.game.last_move)

    def test_computer_pauses_behind_overlays(self):
        app = self.start("normal")
        app.handle_click(BOARD_SPOT)
        app.game.show_help = True
        self.computer_replies(app)
        self.assertEqual(app.game.turn_count, 1)

    def test_player_cannot_move_for_the_computer(self):
        app = self.start("normal")
        app.handle_click(BOARD_SPOT)
        app.handle_key(pygame.K_SPACE)
        app.handle_click((870, 380))
        for action in (ACTION_PULSE, ACTION_PULSE):
            app.handle_click(sidebar_buttons()[action].center)
        self.assertEqual(app.game.turn_count, 1)

    def test_undo_returns_to_the_players_turn(self):
        app = self.start("normal")
        app.handle_click(BOARD_SPOT)
        app.handle_key(pygame.K_u)
        self.assertEqual(app.game.turn_count, 0)
        app.handle_key(pygame.K_1)
        app.handle_click(BOARD_SPOT)
        self.computer_replies(app)
        app.handle_key(pygame.K_u)
        self.assertEqual(app.game.turn_count, 0)
        self.assertEqual(app.game.current_player, PLAYER_SIGNAL)

    def test_whole_session_works_by_touch_alone(self):
        app = App()
        self.tap(app, menu_button_rects()[2].center)
        game, buttons = app.game, sidebar_buttons()
        self.assertTrue(game.show_help)
        self.tap(app, (600, 300))
        self.assertEqual((game.show_help, game.turn_count), (False, 0))
        self.tap(app, BOARD_SPOT)
        self.assertIsNone(app.pointer)
        self.computer_replies(app)
        self.assertEqual(game.turn_count, 2)
        self.tap(app, buttons[ACTION_ROUTE].center)
        self.tap(app, (190, 380))
        self.assertEqual(game.edges[0].route_owner, PLAYER_SIGNAL)
        self.tap(app, buttons[BUTTON_UNDO].center)
        self.assertEqual(game.turn_count, 2)
        self.tap(app, buttons[BUTTON_HELP].center)
        self.assertTrue(game.show_help)
        self.tap(app, BOARD_SPOT)
        self.tap(app, buttons[BUTTON_HISTORY].center)
        self.assertTrue(game.show_history)
        self.tap(app, BOARD_SPOT)
        self.tap(app, buttons[BUTTON_MENU].center)
        self.assertTrue(app.show_menu)
        self.tap(app, resume_button().center)
        self.assertEqual((app.show_menu, game.turn_count), (False, 2))
        game.winner, game.winner_reason = PLAYER_NOISE, "source isolation"
        self.tap(app, game_over_buttons()[BUTTON_AGAIN].center)
        self.assertEqual((game.turn_count, game.winner, game.show_help), (0, None, False))

    def test_dragging_off_cancels_and_dragging_on_the_board_aims(self):
        app = self.start(None)
        app.press(BOARD_SPOT)
        app.release(sidebar_buttons()[BUTTON_MENU].center)
        self.assertEqual((app.game.turn_count, app.show_menu), (0, False))
        app.press((600, 300))
        self.assertEqual(app.game.turn_count, 0)
        app.release(BOARD_SPOT)
        self.assertEqual(app.game.nodes[-1].pos, BOARD_SPOT)

    def test_history_save_button_saves(self):
        app = self.start(None)
        app.game.show_history = True
        previous = os.getcwd()
        with tempfile.TemporaryDirectory() as folder:
            os.chdir(folder)
            try:
                self.tap(app, history_save_button().center)
                self.assertTrue(os.path.exists(app.game.saved_history_path))
            finally:
                os.chdir(previous)
        self.assertTrue(app.game.show_history)

    def test_buttons_fit_the_window_and_never_overlap(self):
        window = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        groups = (
            list(sidebar_buttons().values()),
            [*menu_button_rects(), resume_button()],
            list(game_over_buttons().values()),
        )
        for rects in groups:
            for idx, rect in enumerate(rects):
                self.assertTrue(window.contains(rect))
                self.assertEqual(rect.collidelist(rects[idx + 1 :]), -1)
                # 72 window pixels is about 40 on a 360-pixel-high phone screen.
                self.assertGreaterEqual(min(rect.size), 72)

    def test_every_screen_draws(self):
        pygame.init()
        try:
            screen, fonts = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)), load_fonts()
            app = App()
            app.draw(screen, fonts)
            app.start("normal")
            for action in (ACTION_SYNCH, ACTION_ROUTE, ACTION_PULSE):
                app.game.selected_action = action
                for pointer in (None, BOARD_SPOT, (152, 380)):
                    draw_game(screen, app.game, fonts, pointer)
            app.game.add_node(270, 380, PLAYER_SIGNAL)
            app.game.selected_action = ACTION_ROUTE
            for app.game.locked_edge in (None, (0, 2)):
                draw_game(screen, app.game, fonts, (200, 380))
            app.game.show_history = True
            app.game.winner = PLAYER_SIGNAL
            app.draw(screen, fonts)
        finally:
            pygame.quit()

    def test_reset_keeps_the_opponent(self):
        app = self.start("hard")
        app.handle_key(pygame.K_r)
        self.assertEqual(app.game.computer_level, "hard")
        self.assertEqual(app.game.computer_player, PLAYER_NOISE)

    def test_every_level_finishes_a_game_through_the_window(self):
        for level in ("easy", "normal", "hard"):
            with self.subTest(level=level):
                app = self.start(level)
                human = build_opponent("easy")
                human.rng.seed(1)
                if level == "easy":
                    app.agent.rng.seed(2)
                game = app.game
                while not game.winner:
                    turn = game.turn_count
                    if game.is_computer_turn():
                        app.play_computer_move()
                    else:
                        action = human.choose_action(NXSGoEnv.from_game(game))
                        if action["type"] == ACTION_SYNCH:
                            game.synch(action["x"], action["y"])
                        elif action["type"] == ACTION_ROUTE:
                            ends = {action["from_id"], action["to_id"]}
                            edge = next(e for e in game.edges if {e.a, e.b} == ends)
                            game.route_edge(edge, action["from_id"])
                        else:
                            game.pulse()
                    self.assertEqual(game.turn_count, turn + 1)


if __name__ == "__main__":
    unittest.main()
