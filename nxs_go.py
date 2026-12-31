from __future__ import annotations

import asyncio
import math
import copy
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import pygame


# Board geometry. Benchmarks and saved analysis depend on these values, so change
# the SCREEN_ constants, not these, to alter the window layout.
WIDTH = 1120
HEIGHT = 760
FPS = 60

CONNECTION_RADIUS = 150
NODE_RADIUS = 14
SOURCE_RADIUS = 20
MIN_NODE_SPACING = 36
EDGE_CLICK_TOLERANCE = 24
HORIZON_TURNS = 60
BOARD_TOP = 68
BOARD_BOTTOM = HEIGHT - 122
SIDEBAR_WIDTH = 236
HISTORY_LINE_HEIGHT = 24
HISTORY_EVENT_GAP = 9
POINTER_LABEL_GAP = 56  # Lifts labels clear of the finger pointing at them.
SCREEN_WIDTH = WIDTH + SIDEBAR_WIDTH
SCREEN_HEIGHT = BOARD_BOTTOM + 2
FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"
ON_WEB = sys.platform == "emscripten"
MIN_VIEW_TILT = 0.25
MAX_VIEW_TILT = 1.0
VIEW_TILT_STEP = 0.075
COMPUTER_DELAY_MS = 600

BG = (12, 15, 22)
PANEL = (23, 28, 40)
TEXT = (226, 232, 240)
MUTED = (136, 146, 166)
EDGE = (82, 92, 115)
EDGE_ACTIVE = (178, 190, 214)
VALID = (61, 220, 151)
INVALID = (248, 113, 113)
SIGNAL = (65, 156, 255)
SIGNAL_DARK = (26, 75, 128)
NOISE = (239, 75, 96)
NOISE_DARK = (115, 36, 49)
NEUTRAL = (145, 150, 161)
GOLD = (245, 197, 66)

PLAYER_SIGNAL = "Signal"
PLAYER_NOISE = "Noise"
PLAYERS = (PLAYER_SIGNAL, PLAYER_NOISE)

ACTION_SYNCH = "SYNCH"
ACTION_ROUTE = "ROUTE"
ACTION_PULSE = "PULSE"
ACTIONS = (ACTION_SYNCH, ACTION_ROUTE, ACTION_PULSE)
BUTTON_UNDO = "UNDO"
BUTTON_HISTORY = "HISTORY"
BUTTON_HELP = "HELP"
BUTTON_MENU = "MENU"
BUTTON_AGAIN = "AGAIN"

# Computer levels, weakest first. ``None`` is two players on one machine.
GAME_MODES: tuple[tuple[str | None, str, str], ...] = (
    (None, "2 Players", "Share one screen and take turns."),
    ("easy", "Computer: Easy", "Mostly plays random moves. Good for learning."),
    ("normal", "Computer: Normal", "Attacks hard but ignores your next PULSE."),
    ("hard", "Computer: Hard", "Attacks while guarding against your next PULSE."),
)


@dataclass
class Node:
    id: int
    x: float
    y: float
    owner: str
    is_source: bool = False
    active: bool = True

    @property
    def pos(self) -> tuple[int, int]:
        return int(self.x), int(self.y)


@dataclass
class Edge:
    a: int
    b: int
    route_owner: str | None = None
    from_id: int | None = None
    to_id: int | None = None

    def connects(self, node_id: int) -> bool:
        return self.a == node_id or self.b == node_id

    def other(self, node_id: int) -> int:
        if self.a == node_id:
            return self.b
        if self.b == node_id:
            return self.a
        raise ValueError("node is not part of this edge")


class Game:
    def __init__(self) -> None:
        self.nodes: list[Node] = []
        self.edges: list[Edge] = []
        self.next_node_id = 0
        self.current_player = PLAYER_SIGNAL
        self.selected_action = ACTION_SYNCH
        self.winner: str | None = None
        self.winner_reason: str | None = None
        self.turn_count = 0
        self.view_tilt = 0.62
        self.show_help = True
        self.show_history = False
        self.message = "Preserve signal, avoid isolation. Start with SYNCH."
        self.log: list[str] = []
        self.history: list[str] = []
        self.undo_stack: list[dict[str, object]] = []
        self.saved_history_path: str | None = None
        self.record_undo = True
        self.record_history = True
        self.computer_player: str | None = None
        self.computer_level: str | None = None
        self.last_move: tuple[int, ...] = ()
        # The edge routed on the last turn, which the next player may not re-route.
        self.locked_edge: tuple[int, int] | None = None
        self._seed_sources()

    def _seed_sources(self) -> None:
        self.add_node(150, HEIGHT // 2, PLAYER_SIGNAL, is_source=True)
        self.add_node(WIDTH - 150, HEIGHT // 2, PLAYER_NOISE, is_source=True)

    def add_node(self, x: float, y: float, owner: str, is_source: bool = False) -> Node:
        node = Node(self.next_node_id, x, y, owner, is_source=is_source)
        self.next_node_id += 1
        self.nodes.append(node)
        self.rebuild_edges()
        return node

    def active_nodes(self) -> list[Node]:
        return [node for node in self.nodes if node.active]

    def node_by_id(self, node_id: int) -> Node:
        for node in self.nodes:
            if node.id == node_id:
                return node
        raise KeyError(node_id)

    def source_for(self, owner: str) -> Node | None:
        for node in self.nodes:
            if node.owner == owner and node.is_source and node.active:
                return node
        return None

    def owner_color(self, owner: str, active: bool = True) -> tuple[int, int, int]:
        if owner == PLAYER_SIGNAL:
            return SIGNAL if active else SIGNAL_DARK
        return NOISE if active else NOISE_DARK

    def rebuild_edges(self) -> None:
        old_routes = {
            tuple(sorted((edge.a, edge.b))): (edge.route_owner, edge.from_id, edge.to_id)
            for edge in self.edges
        }
        self.edges = []
        nodes = self.active_nodes()
        for i, first in enumerate(nodes):
            for second in nodes[i + 1 :]:
                if distance(first.pos, second.pos) <= CONNECTION_RADIUS:
                    edge = Edge(first.id, second.id)
                    old = old_routes.get(tuple(sorted((first.id, second.id))))
                    if old:
                        edge.route_owner, edge.from_id, edge.to_id = old
                    self.edges.append(edge)

    def valid_synch_position(self, x: float, y: float, owner: str) -> tuple[bool, str]:
        if self.winner:
            return False, "Game is already complete."
        if y < 70:
            return False, "Keep nodes below the command bar."
        if y > BOARD_BOTTOM - NODE_RADIUS:
            return False, "Keep nodes inside the board."
        for node in self.active_nodes():
            if distance((x, y), node.pos) < MIN_NODE_SPACING:
                return False, "Too close to an existing node."
        owned = [node for node in self.active_nodes() if node.owner == owner]
        if not owned:
            return False, "No living source for this player."
        if not any(distance((x, y), node.pos) <= CONNECTION_RADIUS for node in owned):
            return False, "SYNCH must connect to your living network."
        return True, "SYNCH ready."

    def is_computer_turn(self) -> bool:
        return self.winner is None and self.current_player == self.computer_player

    def synch(self, x: float, y: float) -> None:
        ok, reason = self.valid_synch_position(x, y, self.current_player)
        if not ok:
            self.set_message(reason, error=True)
            return
        self.save_undo_state()
        node = self.add_node(x, y, self.current_player)
        connected = sorted(edge.other(node.id) for edge in self.edges if edge.connects(node.id))
        self.add_event(
            f"{self.current_player} SYNCH node {node.id}.",
            f"{self.current_player} placed node {node.id}. It connected to node(s) {connected}, "
            "so it stayed alive through Source connectivity. Good SYNCH moves extend reach "
            "without breaking the chain back to your Source.",
        )
        self.last_move = (node.id,)
        self.locked_edge = None
        self.after_action()

    def route_at(self, x: float, y: float) -> None:
        if self.winner:
            self.set_message("Game is already complete.", error=True)
            return

        # Prefer an edge this player can route, so a near miss still does what they meant.
        edge = self.edge_at(x, y, self.current_player) or self.edge_at(x, y)
        if edge is None:
            self.set_message("ROUTE must target an edge.", error=True)
            return

        from_node = self.route_start(edge, x, y)
        if from_node is None:
            self.set_message("ROUTE needs at least one endpoint you own.", error=True)
            return
        if self.is_locked(edge):
            self.set_message("That route was just placed. It is locked for one turn.", error=True)
            return

        self.route_edge(edge, from_node.id)

    def route_start(self, edge: Edge, x: float, y: float) -> Node | None:
        """The endpoint a route would leave from: the current player's, closest to the point."""
        endpoints = [
            node
            for node in (self.node_by_id(edge.a), self.node_by_id(edge.b))
            if node.owner == self.current_player
        ]
        return min(endpoints, key=lambda node: distance((x, y), node.pos), default=None)

    def is_locked(self, edge: Edge) -> bool:
        """Whether the anti-loop rule protects this edge this turn.

        Without it, two players can overwrite one contested route forever.
        """
        return self.locked_edge == edge_key(edge)

    def route_edge(self, edge: Edge, from_id: int) -> None:
        """Point an unlocked edge away from an endpoint the current player owns."""
        self.save_undo_state()
        to_id = edge.other(from_id)
        edge.route_owner = self.current_player
        edge.from_id = from_id
        edge.to_id = to_id
        self.add_event(
            f"{self.current_player} ROUTE {edge.from_id}->{edge.to_id}.",
            f"{self.current_player} pointed signal from node {edge.from_id} to node {edge.to_id}. "
            "Routes are intention: they do not win alone, but they prepare pressure. Look for "
            "bridges or weak opponent nodes where multiple routes can converge.",
        )
        self.last_move = (from_id, to_id)
        self.locked_edge = edge_key(edge)
        self.after_action()

    def pulse(self) -> None:
        if self.winner:
            return
        self.save_undo_state()
        opponent = other_player(self.current_player)
        captured: list[Node] = []

        for node in self.active_nodes():
            if node.owner != opponent:
                continue
            incoming = sum(
                1
                for edge in self.edges
                if edge.route_owner == self.current_player and edge.to_id == node.id
            )
            outgoing = sum(
                1
                for edge in self.edges
                if edge.route_owner == opponent and edge.from_id == node.id
            )
            defense = outgoing + (2 if node.is_source else 0)
            if incoming > defense:
                captured.append(node)
                self.add_event(
                    f"{self.current_player} pressure beats node {node.id}.",
                    f"Node {node.id} is vulnerable: incoming pressure {incoming} > defense {defense}. "
                    "This is the lesson of PULSE: do not attack everywhere; focus pressure where "
                    "the opponent has fewer exits than your incoming signal.",
                )

        if not captured:
            self.add_event(
                f"{self.current_player} PULSE found no overload.",
                f"{self.current_player} pulsed the network, but no opponent node had incoming "
                "pressure greater than its defense. This is a useful scout: build more routes "
                "toward a weak bridge before pulsing again.",
            )
        else:
            for node in captured:
                node.owner = self.current_player
                node.is_source = False
                self.clear_routes_touching(node.id)
            ids = [node.id for node in captured]
            self.add_event(
                f"{self.current_player} PULSE captured {len(captured)} node(s).",
                f"{self.current_player} captured node(s) {ids}. Routes touching captured nodes "
                "were cleared so the new topology can be recalculated. After a capture, check "
                "whether a whole branch has lost its Source path.",
            )
        self.last_move = tuple(node.id for node in captured)
        self.locked_edge = None

        self.after_action()

    def clear_routes_touching(self, node_id: int) -> None:
        for edge in self.edges:
            if edge.connects(node_id):
                edge.route_owner = None
                edge.from_id = None
                edge.to_id = None

    def after_action(self) -> None:
        self.turn_count += 1
        self.rebuild_edges()
        removed = self.resolve_isolation()
        self.rebuild_edges()
        self.check_win()
        if removed:
            self.add_event(
                f"Isolation blackout removed {removed} node(s).",
                f"{removed} node(s) had no same-owner path back to their Source after the action, "
                "so they went dark. This is the heart of NXS-Go: the strongest move is often not "
                "capturing many nodes, but cutting the bridge that keeps them alive.",
            )
        if not self.winner:
            self.current_player = other_player(self.current_player)
            self.message = f"{self.current_player}'s turn. Choose SYNCH, ROUTE, or PULSE."

    def resolve_isolation(self) -> int:
        removed = 0
        for owner in PLAYERS:
            source = self.source_for(owner)
            if source is None:
                continue
            connected = self.connected_owned_ids(source.id, owner)
            for node in self.active_nodes():
                if node.owner == owner and not node.is_source and node.id not in connected:
                    node.active = False
                    self.clear_routes_touching(node.id)
                    removed += 1
        return removed

    def connected_owned_ids(
        self, start_id: int, owner: str, *, excluded_node_id: int | None = None
    ) -> set[int]:
        """Find the owner's connected nodes without changing the graph.

        An optional excluded node models its removal for connectivity analysis.
        """
        if start_id == excluded_node_id:
            return set()
        seen = {start_id}
        stack = [start_id]
        while stack:
            current = stack.pop()
            for edge in self.edges:
                if not edge.connects(current):
                    continue
                other_id = edge.other(current)
                if other_id == excluded_node_id:
                    continue
                other = self.node_by_id(other_id)
                if other.active and other.owner == owner and other_id not in seen:
                    seen.add(other_id)
                    stack.append(other_id)
        return seen

    def check_win(self) -> None:
        signal_source = self.source_for(PLAYER_SIGNAL)
        noise_source = self.source_for(PLAYER_NOISE)
        if signal_source is None and noise_source is None:
            self.winner = "No one"
            self.winner_reason = "source isolation"
        elif signal_source is None:
            self.winner = PLAYER_NOISE
            self.winner_reason = "source isolation"
        elif noise_source is None:
            self.winner = PLAYER_SIGNAL
            self.winner_reason = "source isolation"
        elif self.turn_count >= HORIZON_TURNS:
            evaluation = self.evaluate_position()
            self.winner = evaluation["leader"]
            self.winner_reason = "horizon scoring"

        if self.winner:
            if self.winner == "Even":
                self.winner = "No one"
                self.message = "Horizon reached. No one wins: the network is even."
            elif self.winner_reason == "horizon scoring":
                margin = self.evaluate_position()["margin"]
                self.message = f"{self.winner} wins by horizon scoring, margin {margin}."
                self.add_event(
                    "Horizon scoring resolved the game.",
                    f"After {self.turn_count} turns, no Source was isolated. "
                    f"{self.winner} led structurally by margin {margin}. "
                    "The horizon keeps passive survival from becoming endless.",
                )
            else:
                self.message = f"{self.winner} wins by source isolation."
            self.add_log(self.message)

    def edge_at(self, x: float, y: float, owner: str | None = None) -> Edge | None:
        """The closest edge within reach, optionally only those touching an owner's node."""
        best: tuple[float, Edge] | None = None
        for edge in self.edges:
            a = self.node_by_id(edge.a)
            b = self.node_by_id(edge.b)
            if owner is not None and owner not in (a.owner, b.owner):
                continue
            d = point_segment_distance((x, y), a.pos, b.pos)
            if d <= EDGE_CLICK_TOLERANCE and (best is None or d < best[0]):
                best = (d, edge)
        return best[1] if best else None

    def node_at(self, x: float, y: float) -> Node | None:
        for node in reversed(self.active_nodes()):
            radius = SOURCE_RADIUS if node.is_source else NODE_RADIUS
            if distance((x, y), node.pos) <= radius + 4:
                return node
        return None

    def set_message(self, message: str, error: bool = False) -> None:
        self.message = message
        if error:
            self.add_log(f"Invalid: {message}")

    def add_log(self, message: str) -> None:
        self.log.append(message)
        self.log = self.log[-7:]

    def add_event(self, summary: str, explanation: str) -> None:
        if not self.record_history:
            return
        self.add_log(summary)
        self.history.append(f"{summary} {explanation}")

    def player_stats(self, owner: str) -> dict[str, int | bool]:
        live_nodes = [node for node in self.active_nodes() if node.owner == owner]
        routed_edges = [edge for edge in self.edges if edge.route_owner == owner]
        source = self.source_for(owner)
        connected = bool(source and source.active)
        return {
            "live_nodes": len(live_nodes),
            "routes": len(routed_edges),
            "source_connected": connected,
        }

    def evaluate_player(self, owner: str) -> float:
        opponent = other_player(owner)
        own = self.player_stats(owner)
        enemy = self.player_stats(opponent)
        return (
            float(own["live_nodes"])
            - float(enemy["live_nodes"])
            + 0.4 * (float(own["routes"]) - float(enemy["routes"]))
            + (2.0 if own["source_connected"] else -4.0)
            - (2.0 if enemy["source_connected"] else -4.0)
        )

    def evaluate_position(self) -> dict[str, object]:
        scores = {owner: round(self.evaluate_player(owner), 2) for owner in PLAYERS}
        margin = round(scores[PLAYER_SIGNAL] - scores[PLAYER_NOISE], 2)
        if margin > 0:
            leader = PLAYER_SIGNAL
        elif margin < 0:
            leader = PLAYER_NOISE
        else:
            leader = "Even"
        return {
            "scores": scores,
            "leader": leader,
            "margin": margin,
        }

    def save_undo_state(self) -> None:
        if not self.record_undo:
            return
        self.undo_stack.append(
            {
                "nodes": copy.deepcopy(self.nodes),
                "edges": copy.deepcopy(self.edges),
                "next_node_id": self.next_node_id,
                "current_player": self.current_player,
                "selected_action": self.selected_action,
                "winner": self.winner,
                "winner_reason": self.winner_reason,
                "turn_count": self.turn_count,
                "locked_edge": self.locked_edge,
                "message": self.message,
                "log": list(self.log),
                "history": list(self.history),
            }
        )
        self.undo_stack = self.undo_stack[-12:]

    def undo(self) -> None:
        if not self.undo_stack:
            self.set_message("Nothing to undo.", error=True)
            return
        state = self.undo_stack.pop()
        self.nodes = state["nodes"]  # type: ignore[assignment]
        self.edges = state["edges"]  # type: ignore[assignment]
        self.next_node_id = state["next_node_id"]  # type: ignore[assignment]
        self.current_player = state["current_player"]  # type: ignore[assignment]
        self.selected_action = state["selected_action"]  # type: ignore[assignment]
        self.winner = state["winner"]  # type: ignore[assignment]
        self.winner_reason = state["winner_reason"]  # type: ignore[assignment]
        self.turn_count = state["turn_count"]  # type: ignore[assignment]
        self.locked_edge = state["locked_edge"]  # type: ignore[assignment]
        self.message = "Undid the last completed action."
        self.log = state["log"]  # type: ignore[assignment]
        self.history = state["history"]  # type: ignore[assignment]
        self.last_move = ()
        self.add_event(
            "Undo restored previous state.",
            "The last completed action was reversed so players can recover from misclicks.",
        )

    def undo_turn(self) -> None:
        """Undo one action, or back to the human's last turn against the computer."""
        self.undo()
        while self.is_computer_turn() and self.undo_stack:
            self.undo()

    def save_history(self) -> Path:
        history_dir = Path("history")
        history_dir.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = history_dir / f"nxs_go_history_{stamp}.md"

        lines = [
            "# NXS-Go Session History",
            "",
            f"Saved: {datetime.now().isoformat(timespec='seconds')}",
            "",
            f"Mode: {mode_label(self.computer_level)}",
            "",
            f"Turns played: {self.turn_count}/{HORIZON_TURNS}",
            "",
            "## Goal",
            "",
            "Keep your Source connected while cutting the opponent off from theirs.",
            "",
            "## Final Network Status",
            "",
        ]
        for owner in PLAYERS:
            stats = self.player_stats(owner)
            status = "Source connected" if stats["source_connected"] else "Source dark"
            lines.append(
                f"- {owner}: {stats['live_nodes']} live nodes, {stats['routes']} routes, {status}"
            )
        evaluation = self.evaluate_position()
        lines.extend(
            [
                "",
                "## Horizon Evaluation",
                "",
                f"- Leader: {evaluation['leader']}",
                f"- Margin: {evaluation['margin']}",
                f"- Scores: {evaluation['scores']}",
            ]
        )

        lines.extend(["", "## Events", ""])
        if self.history:
            for idx, item in enumerate(self.history, 1):
                lines.append(f"{idx}. {item}")
        else:
            lines.append("No events recorded.")

        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        if ON_WEB:
            offer_download(path)
        self.saved_history_path = str(path)
        self.set_message(f"Saved history to {path}")
        self.add_log("Session history saved.")
        return path

    def reset(self) -> None:
        player, level = self.computer_player, self.computer_level
        self.__init__()
        self.computer_player, self.computer_level = player, level
        self.show_help = False

    def adjust_view_tilt(self, delta: float) -> None:
        self.view_tilt = max(MIN_VIEW_TILT, min(MAX_VIEW_TILT, self.view_tilt + delta))
        self.message = f"View tilt {int(self.view_tilt * 100)}%. Use [ or ] to adjust."


def mode_label(level: str | None) -> str:
    return next(label for key, label, _ in GAME_MODES if key == level)


def offer_download(path: Path) -> None:
    """Hand a saved file to the browser, whose virtual disk the player cannot see."""
    import platform

    # Defined in web/page.html.
    platform.window.nxsSaveFile(path.name, path.read_text(encoding="utf-8"))  # type: ignore[attr-defined]


def edge_key(edge: Edge) -> tuple[int, int]:
    return min(edge.a, edge.b), max(edge.a, edge.b)


def other_player(player: str) -> str:
    return PLAYER_NOISE if player == PLAYER_SIGNAL else PLAYER_SIGNAL


def distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def point_segment_distance(
    point: tuple[float, float],
    start: tuple[float, float],
    end: tuple[float, float],
) -> float:
    px, py = point
    sx, sy = start
    ex, ey = end
    dx = ex - sx
    dy = ey - sy
    if dx == 0 and dy == 0:
        return distance(point, start)
    t = ((px - sx) * dx + (py - sy) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    closest = (sx + t * dx, sy + t * dy)
    return distance(point, closest)


def draw_arrow(
    surface: pygame.Surface,
    color: tuple[int, int, int],
    start: tuple[int, int],
    end: tuple[int, int],
    width: int = 3,
) -> None:
    sx, sy = start
    ex, ey = end
    angle = math.atan2(ey - sy, ex - sx)
    inset = NODE_RADIUS + 8
    start2 = (int(sx + math.cos(angle) * inset), int(sy + math.sin(angle) * inset))
    end2 = (int(ex - math.cos(angle) * inset), int(ey - math.sin(angle) * inset))
    pygame.draw.line(surface, color, start2, end2, width)

    head_len = 12
    head_angle = math.pi / 7
    left = (
        int(end2[0] - math.cos(angle - head_angle) * head_len),
        int(end2[1] - math.sin(angle - head_angle) * head_len),
    )
    right = (
        int(end2[0] - math.cos(angle + head_angle) * head_len),
        int(end2[1] - math.sin(angle + head_angle) * head_len),
    )
    pygame.draw.polygon(surface, color, [end2, left, right])


def draw_text(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    pos: tuple[int, int],
    color: tuple[int, int, int] = TEXT,
) -> None:
    surface.blit(font.render(text, True, color), pos)


def fit_text(font: pygame.font.Font, text: str, max_width: int) -> str:
    """Shorten text with an ellipsis so it never runs into the next column."""
    if font.size(text)[0] <= max_width:
        return text
    while text and font.size(text + "...")[0] > max_width:
        text = text[:-1]
    return text.rstrip() + "..."


def draw_button(
    surface: pygame.Surface,
    fonts: dict[str, pygame.font.Font],
    rect: pygame.Rect,
    label: str,
    detail: str = "",
    active: bool = False,
    enabled: bool = True,
) -> None:
    fill = (52, 46, 28) if active else (32, 39, 56)
    pygame.draw.rect(surface, fill, rect, border_radius=10)
    pygame.draw.rect(surface, GOLD if active else (70, 80, 101), rect, 2, border_radius=10)
    text = fonts["body"].render(label, True, TEXT if enabled else MUTED)
    label_y = rect.centery - (13 if detail else 0)
    surface.blit(text, text.get_rect(center=(rect.centerx, label_y)))
    if detail:
        text = fonts["small"].render(detail, True, GOLD if active else MUTED)
        surface.blit(text, text.get_rect(center=(rect.centerx, rect.centery + 16)))


def load_fonts() -> dict[str, pygame.font.Font]:
    """Bundled fonts, so text measures the same on every computer and in a browser."""
    regular = str(FONT_DIR / "ChakraPetch-Regular.ttf")
    semibold = str(FONT_DIR / "ChakraPetch-SemiBold.ttf")
    return {
        "title": pygame.font.Font(semibold, 34),
        "body": pygame.font.Font(semibold, 24),
        "small": pygame.font.Font(regular, 19),
    }


def draw_game(
    screen: pygame.Surface,
    game: Game,
    fonts: dict[str, pygame.font.Font],
    pointer: tuple[int, int] | None = None,
) -> None:
    """Draw the whole window. ``pointer`` is the mouse, or a finger while it is down."""
    screen.fill(BG)
    draw_depth_field(screen, game)
    draw_graph(screen, game, fonts, None if game.show_help or game.show_history else pointer)
    draw_top_bar(screen, game, fonts)
    draw_sidebar(screen, game, fonts)
    if game.winner:
        draw_game_over_overlay(screen, game, fonts)
    if game.show_help:
        draw_help_overlay(screen, game, fonts)
    if game.show_history:
        draw_history_overlay(screen, game, fonts)


def draw_top_bar(screen: pygame.Surface, game: Game, fonts: dict[str, pygame.font.Font]) -> None:
    pygame.draw.rect(screen, PANEL, pygame.Rect(0, 0, WIDTH, BOARD_TOP))
    if game.winner:
        turn_label = "Game complete"
    elif game.is_computer_turn():
        turn_label = "Computer thinking"
    elif game.computer_player:
        turn_label = "Your move"
    else:
        turn_label = f"{game.current_player}'s move"
    draw_text(screen, fonts["body"], turn_label, (20, 6), game.owner_color(game.current_player))
    draw_text(screen, fonts["small"], fit_text(fonts["small"], game.message, 820), (20, 37), TEXT)
    for text, y in (
        (f"Turn {game.turn_count}/{HORIZON_TURNS}", 9),
        (mode_label(game.computer_level), 37),
    ):
        label = fonts["small"].render(text, True, MUTED)
        screen.blit(label, label.get_rect(topright=(WIDTH - 20, y)))


def sidebar_buttons() -> dict[str, pygame.Rect]:
    """Every sidebar button. Sizes stay finger-friendly when a phone shrinks the window."""
    x = WIDTH + 10
    width = SIDEBAR_WIDTH - 20
    half = (width - 8) // 2
    buttons = {
        action: pygame.Rect(x, 112 + idx * 104, width, 96) for idx, action in enumerate(ACTIONS)
    }
    small = (BUTTON_UNDO, BUTTON_HISTORY, BUTTON_HELP, BUTTON_MENU)
    for idx, name in enumerate(small):
        buttons[name] = pygame.Rect(x + (idx % 2) * (half + 8), 428 + (idx // 2) * 102, half, 94)
    return buttons


def draw_sidebar(screen: pygame.Surface, game: Game, fonts: dict[str, pygame.font.Font]) -> None:
    pygame.draw.rect(screen, PANEL, pygame.Rect(WIDTH, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT))
    pygame.draw.line(screen, (50, 60, 80), (WIDTH, 0), (WIDTH, SCREEN_HEIGHT), 2)
    for idx, owner in enumerate(PLAYERS):
        stats = game.player_stats(owner)
        y = 6 + idx * 50
        draw_text(screen, fonts["body"], owner, (WIDTH + 14, y), game.owner_color(owner))
        source = fonts["small"].render(
            "Source alive" if stats["source_connected"] else "Source dark", True, MUTED
        )
        screen.blit(source, source.get_rect(topright=(SCREEN_WIDTH - 14, y + 5)))
        detail = f"{stats['live_nodes']} nodes, {stats['routes']} routes"
        draw_text(screen, fonts["small"], detail, (WIDTH + 14, y + 26), TEXT)

    can_act = not (game.winner or game.is_computer_turn())
    details = {
        ACTION_SYNCH: "add a node",
        ACTION_ROUTE: "aim an arrow",
        ACTION_PULSE: "check, then fire",
    }
    for name, rect in sidebar_buttons().items():
        if name in details:
            active = can_act and game.selected_action == name
            label, detail = name, details[name]
            if active and name == ACTION_PULSE:
                label, detail = "FIRE PULSE", "tap again to fire"
            draw_button(screen, fonts, rect, label, detail, active, can_act)
        else:
            draw_button(screen, fonts, rect, name.capitalize())


def draw_graph(
    screen: pygame.Surface,
    game: Game,
    fonts: dict[str, pygame.font.Font],
    pointer: tuple[int, int] | None,
) -> None:
    can_act = not (game.winner or game.is_computer_turn())
    aiming = can_act and pointer is not None and on_board(pointer)
    placing = game.selected_action == ACTION_SYNCH
    hovered_edge = None
    if aiming and game.selected_action == ACTION_ROUTE:
        hovered_edge = game.edge_at(*pointer, game.current_player)
    if can_act and placing:
        draw_synch_reach(screen, game)
    focus_route = hovered_edge is not None
    focus_pulse = game.selected_action == ACTION_PULSE

    for edge in sorted(game.edges, key=lambda item: edge_depth(game, item)):
        a = game.node_by_id(edge.a)
        b = game.node_by_id(edge.b)
        depth = visual_depth(game, (node_depth(a) + node_depth(b)) / 2)
        shadow_offset = 2 + int(depth * 5)
        width = 1 + int(depth * 2)
        shadow_color = (5, 7, 12)
        pygame.draw.line(
            screen,
            shadow_color,
            (a.pos[0] + shadow_offset, a.pos[1] + shadow_offset),
            (b.pos[0] + shadow_offset, b.pos[1] + shadow_offset),
            width + 2,
        )
        if focus_route and edge != hovered_edge and not edge.route_owner:
            color = (39, 45, 58)
        elif focus_pulse and edge.route_owner:
            color = game.owner_color(edge.route_owner)
        else:
            color = EDGE_ACTIVE if edge.route_owner else EDGE
        if edge == hovered_edge:
            color = GOLD
            width += 2
        elif not focus_route and route_edge_is_available(game, edge):
            color = GOLD if edge == hovered_edge else depth_color(EDGE_ACTIVE, depth)
            width += 1
        pygame.draw.line(screen, depth_color(color, depth), a.pos, b.pos, width)

    for edge in game.edges:
        if edge.route_owner and edge.from_id is not None and edge.to_id is not None:
            start = game.node_by_id(edge.from_id)
            end = game.node_by_id(edge.to_id)
            depth = visual_depth(game, (node_depth(start) + node_depth(end)) / 2)
            draw_arrow(
                screen,
                depth_color(game.owner_color(edge.route_owner), depth),
                start.pos,
                end.pos,
                width=3 + int(depth * 2),
            )

    for node in sorted(game.nodes, key=lambda item: item.y):
        depth = visual_depth(game, node_depth(node))
        radius = depth_radius(SOURCE_RADIUS if node.is_source else NODE_RADIUS, depth)
        shadow_offset = 4 + int(depth * 7)
        shadow_rect = pygame.Rect(0, 0, radius * 2 + 12, max(6, radius // 2 + 6))
        shadow_rect.center = (node.pos[0] + shadow_offset, node.pos[1] + shadow_offset)
        pygame.draw.ellipse(screen, (3, 5, 10), shadow_rect)
        if not node.active:
            pygame.draw.circle(screen, (34, 39, 50), node.pos, radius, 1)
            continue
        color = depth_color(game.owner_color(node.owner), depth)
        glow = depth_color(color, min(1.0, depth + 0.25))
        pygame.draw.circle(screen, glow, node.pos, radius + 5, 1)
        pygame.draw.circle(screen, color, node.pos, radius)
        pygame.draw.circle(screen, BG, node.pos, radius, 2)
        if node.is_source:
            pygame.draw.circle(screen, GOLD, node.pos, radius + 5, 2)
        if game.selected_action == ACTION_PULSE and node.active:
            incoming, defense = pulse_pressure(game, node.id, game.current_player)
            if node.owner == other_player(game.current_player) and incoming > 0:
                ring_color = VALID if incoming > defense else GOLD
                pygame.draw.circle(screen, ring_color, node.pos, radius + 9, 2)
                label = f"{incoming}>{defense}" if incoming > defense else f"{incoming}/{defense}"
                label_surf = fonts["small"].render(label, True, ring_color)
                screen.blit(label_surf, (node.pos[0] - label_surf.get_width() // 2, node.pos[1] - radius - 34))

    if game.computer_player and not game.is_computer_turn():
        for node_id in game.last_move:
            node = game.node_by_id(node_id)
            if node.active:
                pygame.draw.circle(screen, TEXT, node.pos, NODE_RADIUS + 12, 2)

    if can_act and game.selected_action == ACTION_ROUTE:
        for edge in game.edges:
            if game.is_locked(edge):
                draw_lock(screen, game, edge)
    if aiming and placing:
        draw_synch_cursor(screen, game, fonts["small"], pointer)
    if hovered_edge is not None:
        draw_edge_inspector(screen, game, fonts["small"], hovered_edge, pointer)


def draw_synch_reach(screen: pygame.Surface, game: Game) -> None:
    """Shade the area the current player's network can reach with SYNCH."""
    reach = pygame.Surface((WIDTH, BOARD_BOTTOM - BOARD_TOP), pygame.SRCALPHA)
    tint = (*game.owner_color(game.current_player), 26)
    for node in game.active_nodes():
        if node.owner == game.current_player:
            center = (node.pos[0], node.pos[1] - BOARD_TOP)
            pygame.draw.circle(reach, tint, center, CONNECTION_RADIUS)
    screen.blit(reach, (0, BOARD_TOP))


def draw_synch_cursor(
    screen: pygame.Surface,
    game: Game,
    font: pygame.font.Font,
    mouse_pos: tuple[int, int],
) -> None:
    """Preview the node under the cursor, or say why it cannot go there."""
    ok, reason = game.valid_synch_position(*mouse_pos, game.current_player)
    color = VALID if ok else INVALID
    if ok:
        for node in game.active_nodes():
            if distance(mouse_pos, node.pos) <= CONNECTION_RADIUS:
                pygame.draw.line(screen, color, mouse_pos, node.pos, 1)
    else:
        label = font.render(reason, True, color)
        rect = label.get_rect(midbottom=(mouse_pos[0], mouse_pos[1] - POINTER_LABEL_GAP))
        rect.clamp_ip(pygame.Rect(0, BOARD_TOP, WIDTH, BOARD_BOTTOM - BOARD_TOP))
        pygame.draw.rect(screen, (20, 25, 36), rect.inflate(12, 6), border_radius=6)
        screen.blit(label, rect)
    pygame.draw.circle(screen, color, mouse_pos, NODE_RADIUS, 2)


def draw_depth_field(screen: pygame.Surface, game: Game) -> None:
    pygame.draw.rect(screen, (10, 13, 20), pygame.Rect(0, BOARD_TOP, WIDTH, BOARD_BOTTOM - BOARD_TOP))
    vanishing = (WIDTH // 2, int(BOARD_TOP + 16 + (1.0 - game.view_tilt) * 90))
    floor_color = (24, 31, 46)
    pygame.draw.line(screen, (45, 55, 75), (0, BOARD_TOP), (WIDTH, BOARD_TOP), 1)
    for idx in range(1, 9):
        t = idx / 9
        curve = t ** (1.15 + game.view_tilt * 1.2)
        y = int(BOARD_TOP + (BOARD_BOTTOM - BOARD_TOP) * curve)
        pygame.draw.line(screen, floor_color, (0, y), (WIDTH, y), 1)
    for x in range(-160, WIDTH + 161, 160):
        pygame.draw.line(screen, floor_color, vanishing, (x, BOARD_BOTTOM), 1)
    pygame.draw.line(screen, (33, 42, 61), (0, BOARD_BOTTOM), (WIDTH, BOARD_BOTTOM), 1)


def node_depth(node: Node) -> float:
    return max(0.0, min(1.0, (node.y - BOARD_TOP) / (BOARD_BOTTOM - BOARD_TOP)))


def edge_depth(game: Game, edge: Edge) -> float:
    a = game.node_by_id(edge.a)
    b = game.node_by_id(edge.b)
    return (node_depth(a) + node_depth(b)) / 2


def visual_depth(game: Game, depth: float) -> float:
    return max(0.0, min(1.0, depth * (0.72 + game.view_tilt * 0.42)))


def depth_radius(base: int, depth: float) -> int:
    return int(base * (0.86 + depth * 0.24))


def depth_color(color: tuple[int, int, int], depth: float) -> tuple[int, int, int]:
    factor = 0.78 + depth * 0.28
    return tuple(min(255, int(channel * factor)) for channel in color)


def route_edge_is_available(game: Game, edge: Edge) -> bool:
    if game.selected_action != ACTION_ROUTE:
        return False
    try:
        a_node = game.node_by_id(edge.a)
        b_node = game.node_by_id(edge.b)
    except KeyError:
        return False
    if game.is_locked(edge):
        return False
    return a_node.owner == game.current_player or b_node.owner == game.current_player


def draw_lock(screen: pygame.Surface, game: Game, edge: Edge) -> None:
    """Mark the route that the anti-loop rule protects this turn."""
    a = game.node_by_id(edge.a).pos
    b = game.node_by_id(edge.b).pos
    x, y = (a[0] + b[0]) // 2, (a[1] + b[1]) // 2
    pygame.draw.circle(screen, PANEL, (x, y), 15)
    pygame.draw.circle(screen, INVALID, (x, y), 15, 2)
    pygame.draw.rect(screen, INVALID, pygame.Rect(x - 6, y - 1, 12, 8), border_radius=2)
    pygame.draw.arc(screen, INVALID, pygame.Rect(x - 4, y - 8, 9, 13), 0, math.pi, 2)


def draw_edge_inspector(
    screen: pygame.Surface,
    game: Game,
    font: pygame.font.Font,
    edge: Edge,
    pointer: tuple[int, int],
) -> None:
    """Preview the route that a click here would create, and what it achieves."""
    start = game.route_start(edge, *pointer)
    if start is None:
        return
    target = game.node_by_id(edge.other(start.id))
    locked = game.is_locked(edge)
    color = INVALID if locked else GOLD
    if not locked:
        draw_arrow(screen, game.owner_color(game.current_player), start.pos, target.pos, width=5)
    for node in (start, target):
        radius = depth_radius(NODE_RADIUS, visual_depth(game, node_depth(node))) + 7
        pygame.draw.circle(screen, color, node.pos, radius, 2)
    if locked:
        text = "Locked for one turn: it was just routed"
    elif target.owner == start.owner:
        text = "Adds 1 defense to the node it leaves"
    else:
        incoming, defense = pressure_after_route(game, edge, target.id)
        outcome = "PULSE would capture" if incoming > defense else "not enough yet"
        text = f"Pressure {incoming}, defense {defense}: {outcome}"
    tooltip = pygame.Rect(0, 0, font.size(text)[0] + 24, 34)
    tooltip.midbottom = (pointer[0], pointer[1] - POINTER_LABEL_GAP)
    tooltip.clamp_ip(pygame.Rect(0, BOARD_TOP, WIDTH, BOARD_BOTTOM - BOARD_TOP))
    pygame.draw.rect(screen, (20, 25, 36), tooltip, border_radius=6)
    pygame.draw.rect(screen, color, tooltip, 1, border_radius=6)
    draw_text(screen, font, text, (tooltip.x + 12, tooltip.y + 5), TEXT)


def pulse_pressure(game: Game, node_id: int, attacker: str) -> tuple[int, int]:
    node = game.node_by_id(node_id)
    defender = node.owner
    incoming = sum(
        1
        for edge in game.edges
        if edge.route_owner == attacker and edge.to_id == node_id
    )
    outgoing = sum(
        1
        for edge in game.edges
        if edge.route_owner == defender and edge.from_id == node_id
    )
    return incoming, outgoing + (2 if node.is_source else 0)


def pressure_after_route(game: Game, edge: Edge, target_id: int) -> tuple[int, int]:
    """Pressure and defense on an enemy node if the current player takes this edge.

    An edge holds one route, so taking it can also remove one of the target's exits.
    """
    incoming, defense = pulse_pressure(game, target_id, game.current_player)
    if edge.route_owner != game.current_player:
        incoming += 1
        if edge.route_owner is not None and edge.from_id == target_id:
            defense -= 1
    return incoming, defense


def game_over_buttons() -> dict[str, pygame.Rect]:
    return {
        BUTTON_AGAIN: pygame.Rect(WIDTH // 2 - 250, 176, 160, 76),
        BUTTON_HISTORY: pygame.Rect(WIDTH // 2 - 80, 176, 160, 76),
        BUTTON_MENU: pygame.Rect(WIDTH // 2 + 90, 176, 160, 76),
    }


def draw_card(screen: pygame.Surface, card: pygame.Rect, dim: int = 150) -> None:
    if dim:
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, dim))
        screen.blit(overlay, (0, 0))
    pygame.draw.rect(screen, (20, 25, 36), card, border_radius=12)
    pygame.draw.rect(screen, GOLD, card, 2, border_radius=12)


def draw_game_over_overlay(
    screen: pygame.Surface,
    game: Game,
    fonts: dict[str, pygame.font.Font],
) -> None:
    card = pygame.Rect(WIDTH // 2 - 275, BOARD_TOP + 14, 550, 186)
    draw_card(screen, card, dim=0)
    if game.winner == "No one":
        title = "No one wins"
    elif game.computer_player:
        title = "Computer wins" if game.winner == game.computer_player else "You win"
    else:
        title = f"{game.winner} wins"
    draw_text(screen, fonts["title"], title, (card.x + 25, card.y + 8), GOLD)
    message = fit_text(fonts["small"], game.message, card.width - 50)
    draw_text(screen, fonts["small"], message, (card.x + 25, card.y + 54), TEXT)
    labels = {BUTTON_AGAIN: "Play again"}
    for name, rect in game_over_buttons().items():
        draw_button(screen, fonts, rect, labels.get(name, name.capitalize()))


def draw_help_overlay(
    screen: pygame.Surface,
    game: Game,
    fonts: dict[str, pygame.font.Font],
) -> None:
    card = pygame.Rect(SCREEN_WIDTH // 2 - 440, 16, 880, SCREEN_HEIGHT - 32)
    draw_card(screen, card)
    x = card.x + 32
    y = card.y + 14
    draw_text(screen, fonts["title"], "How to play", (x, y), TEXT)
    y += 50
    second = (
        "You are Signal (blue) and move first. A white ring marks the computer's last move."
        if game.computer_player
        else "Signal (blue) moves first, then Noise (red). Take turns."
    )
    sections = (
        ("Goal", ("Keep your Source alive. Capture the enemy Source, or cut their network apart.",)),
        (
            "Each turn, do one thing",
            (
                "SYNCH: add a node inside the shaded area.",
                "ROUTE: pick a line touching your node to aim an arrow along it.",
                "A new arrow is locked for one turn, so nobody can flip it straight back.",
                "PULSE: capture every enemy node with more arrows coming in than going out.",
                "A Source has 2 extra defense. Nodes cut off from their Source go dark.",
                f"After {HORIZON_TURNS} turns, the stronger network wins.",
            ),
        ),
        ("First move", (second, "Tap SYNCH, then tap the shaded area. Drag to aim, let go to place.")),
        (
            "Keyboard",
            ("1/2/3 action, Space fire, U undo, E history, S save, M menu, R restart, Esc quit",),
        ),
    )
    for heading, lines in sections:
        draw_text(screen, fonts["body"], heading, (x, y), GOLD)
        y += 31
        for line in lines:
            draw_text(screen, fonts["small"], line, (x, y), TEXT)
            y += 26
        y += 9

    footer = fonts["body"].render("Tap anywhere to play", True, VALID)
    screen.blit(footer, footer.get_rect(midbottom=(card.centerx, card.bottom - 10)))


def history_save_button() -> pygame.Rect:
    return pygame.Rect(SCREEN_WIDTH // 2 + 290, 28, 190, 72)


def draw_history_overlay(
    screen: pygame.Surface,
    game: Game,
    fonts: dict[str, pygame.font.Font],
) -> None:
    card = pygame.Rect(SCREEN_WIDTH // 2 - 500, 16, 1000, SCREEN_HEIGHT - 32)
    draw_card(screen, card)
    x = card.x + 28
    y = card.y + 96
    events = recent_events(game.history, fonts["small"], card.width - 56, card.bottom - 12 - y)
    draw_text(screen, fonts["title"], "Event history", (x, card.y + 10), TEXT)
    if game.saved_history_path:
        note = f"Saved {Path(game.saved_history_path).name}. Tap anywhere to close."
    elif len(events) < len(game.history):
        note = f"Latest {len(events)} of {len(game.history)}. Saving keeps them all. Tap to close."
    else:
        note = "Tap anywhere to close."
    draw_text(screen, fonts["small"], note, (x, card.y + 54), MUTED)
    draw_button(screen, fonts, history_save_button(), "Save file")
    if not game.history:
        draw_text(screen, fonts["body"], "No events yet. Start with SYNCH.", (x, y), MUTED)
    for lines in events:
        for line in lines:
            draw_text(screen, fonts["small"], line, (x, y), TEXT)
            y += HISTORY_LINE_HEIGHT
        y += HISTORY_EVENT_GAP


def recent_events(
    history: list[str], font: pygame.font.Font, max_width: int, max_height: int
) -> list[list[str]]:
    """Wrap the newest events that fit in the given height, oldest first."""
    events: list[list[str]] = []
    used = 0
    for item in reversed(history):
        lines = wrap_text(item, font, max_width)
        used += len(lines) * HISTORY_LINE_HEIGHT + HISTORY_EVENT_GAP
        if used > max_height:
            break
        events.append(lines)
    return events[::-1]


def menu_button_rects() -> list[pygame.Rect]:
    return [
        pygame.Rect(SCREEN_WIDTH // 2 - 260, 104 + idx * 98, 520, 88)
        for idx in range(len(GAME_MODES))
    ]


def resume_button() -> pygame.Rect:
    return pygame.Rect(SCREEN_WIDTH // 2 - 260, 510, 520, 88)


def draw_menu(
    screen: pygame.Surface,
    fonts: dict[str, pygame.font.Font],
    pointer: tuple[int, int] | None,
    can_resume: bool,
) -> None:
    card = pygame.Rect(SCREEN_WIDTH // 2 - 295, 16, 590, 600 if can_resume else 502)
    draw_card(screen, card, dim=170)
    draw_text(screen, fonts["title"], "NXS-Go", (card.x + 35, card.y + 10), TEXT)
    draw_text(
        screen, fonts["small"], "Choose a mode to start a new game.", (card.x + 35, card.y + 52), MUTED
    )
    for rect, (_, label, detail) in zip(menu_button_rects(), GAME_MODES):
        draw_button(
            screen, fonts, rect, label, detail, pointer is not None and rect.collidepoint(pointer)
        )
    if can_resume:
        draw_button(screen, fonts, resume_button(), "Back to game")


def wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def action_hint(action: str) -> str:
    if action == ACTION_SYNCH:
        return "SYNCH: pick a spot inside the shaded area. Drag to aim, let go to place."
    if action == ACTION_ROUTE:
        return "ROUTE: pick a line touching your node, near the end the arrow should leave."
    return "PULSE: green rings will be captured. Press FIRE PULSE to do it."


def on_board(pos: tuple[int, int]) -> bool:
    return 0 <= pos[0] < WIDTH and BOARD_TOP <= pos[1] <= BOARD_BOTTOM


def button_at(game: Game, pos: tuple[int, int]) -> str | None:
    if game.winner:
        for name, rect in game_over_buttons().items():
            if rect.collidepoint(pos):
                return name
    for name, rect in sidebar_buttons().items():
        if rect.collidepoint(pos):
            return name
    return None


def press_button(game: Game, name: str) -> None:
    if name == BUTTON_UNDO:
        game.undo_turn()
    elif name == BUTTON_HISTORY:
        game.show_history = True
    elif name == BUTTON_HELP:
        game.show_help = True
    elif name == BUTTON_AGAIN:
        game.reset()
    elif game.winner or game.is_computer_turn():
        return
    elif name == ACTION_PULSE and game.selected_action == ACTION_PULSE:
        game.pulse()
    elif name in ACTIONS:
        select_action(game, name)


def handle_click(game: Game, pos: tuple[int, int]) -> None:
    # A click on an overlay never reaches the board, so it can never spend a turn.
    if game.show_help:
        game.show_help = False
        return
    if game.show_history:
        if history_save_button().collidepoint(pos):
            game.save_history()
        else:
            game.show_history = False
        return
    button = button_at(game, pos)
    if button is not None:
        press_button(game, button)
        return
    if not on_board(pos) or game.winner or game.is_computer_turn():
        return

    if game.selected_action == ACTION_SYNCH:
        game.synch(*pos)
    elif game.selected_action == ACTION_ROUTE:
        game.route_at(*pos)
    else:
        # PULSE stays selected between turns, so a board click must not fire it.
        game.set_message(action_hint(ACTION_PULSE))


def select_action(game: Game, action: str) -> None:
    game.selected_action = action
    game.message = action_hint(action)


def handle_key(game: Game, key: int) -> None:
    if key == pygame.K_h:
        game.show_help = not game.show_help
        game.show_history = False
    elif key == pygame.K_e:
        game.show_history = not game.show_history
        game.show_help = False
    elif key == pygame.K_s:
        game.save_history()
    elif key == pygame.K_r:
        game.reset()
    elif key == pygame.K_LEFTBRACKET:
        game.adjust_view_tilt(-VIEW_TILT_STEP)
    elif key == pygame.K_RIGHTBRACKET:
        game.adjust_view_tilt(VIEW_TILT_STEP)
    elif game.show_help or game.show_history:
        return
    elif key == pygame.K_u:
        game.undo_turn()
    elif game.is_computer_turn():
        return
    elif key == pygame.K_1:
        select_action(game, ACTION_SYNCH)
    elif key == pygame.K_2:
        select_action(game, ACTION_ROUTE)
    elif key == pygame.K_3:
        select_action(game, ACTION_PULSE)
    elif key == pygame.K_SPACE:
        game.selected_action = ACTION_PULSE
        game.pulse()


class App:
    """The game window: start menu, player input, and the computer's turns."""

    def __init__(self) -> None:
        self.game = Game()
        self.show_menu = True
        self.started = False
        self.pointer: tuple[int, int] | None = None
        self.pressed_at: tuple[int, int] | None = None
        self.agent = None
        self.computer_moves_at: int | None = None

    def start(self, level: str | None) -> None:
        # Imported here because nxs_go_ai itself builds on this module.
        from nxs_go_ai import build_opponent

        self.agent = build_opponent(level) if level else None
        self.game.computer_level = level
        self.game.computer_player = PLAYER_NOISE if level else None
        self.game.reset()
        self.game.show_help = not self.started
        self.started = True
        self.show_menu = False

    def handle_key(self, key: int) -> None:
        if key == pygame.K_m:
            self.show_menu = not (self.show_menu and self.started)
        elif not self.show_menu:
            handle_key(self.game, key)
        elif pygame.K_1 <= key < pygame.K_1 + len(GAME_MODES):
            self.start(GAME_MODES[key - pygame.K_1][0])

    def press(self, pos: tuple[int, int]) -> None:
        self.pointer = self.pressed_at = pos

    def release(self, pos: tuple[int, int], touch: bool = False) -> None:
        """Act when the button or finger lifts, so players can drag to aim or cancel."""
        start, self.pressed_at = self.pressed_at, None
        # A lifted finger points at nothing, unlike a mouse.
        self.pointer = None if touch else pos
        if start is None:
            return
        busy = self.show_menu or self.game.show_help or self.game.show_history
        same_target = button_at(self.game, start) == button_at(self.game, pos) and (
            on_board(start) == on_board(pos)
        )
        if busy or same_target:
            self.handle_click(pos)

    def handle_click(self, pos: tuple[int, int]) -> None:
        game = self.game
        if not self.show_menu:
            overlay = game.show_help or game.show_history
            if not overlay and button_at(game, pos) == BUTTON_MENU:
                self.show_menu = True
            else:
                handle_click(game, pos)
            return
        if self.started and resume_button().collidepoint(pos):
            self.show_menu = False
            return
        for rect, (level, _, _) in zip(menu_button_rects(), GAME_MODES):
            if rect.collidepoint(pos):
                self.start(level)
                return

    def update(self, now: int) -> bool:
        """Play the computer's move after a short pause, unless an overlay is open.

        Returns whether the board changed.
        """
        game = self.game
        if (
            not game.is_computer_turn()
            or self.show_menu
            or game.show_help
            or game.show_history
        ):
            self.computer_moves_at = None
        elif self.computer_moves_at is None:
            self.computer_moves_at = now + COMPUTER_DELAY_MS
        elif now >= self.computer_moves_at:
            self.computer_moves_at = None
            self.play_computer_move()
            return True
        return False

    def play_computer_move(self) -> None:
        from nxs_go_ai import NXSGoEnv

        game = self.game
        action = self.agent.choose_action(NXSGoEnv.from_game(game))
        kind = action["type"]
        if kind == ACTION_SYNCH:
            game.synch(action["x"], action["y"])
        elif kind == ACTION_ROUTE:
            ends = {action["from_id"], action["to_id"]}
            edge = next(edge for edge in game.edges if {edge.a, edge.b} == ends)
            game.route_edge(edge, action["from_id"])
        else:
            game.pulse()
        if not game.winner:
            game.message = f"Computer played {kind}. Your turn."

    def draw(self, screen: pygame.Surface, fonts: dict[str, pygame.font.Font]) -> None:
        if self.show_menu:
            screen.fill(BG)
            draw_depth_field(screen, self.game)
            draw_menu(screen, fonts, self.pointer, self.started)
        else:
            draw_game(screen, self.game, fonts, self.pointer)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Apply one input event. Returns False when the player quits."""
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return ON_WEB  # Quitting would leave a dead web page.
            self.handle_key(event.key)
        elif event.type == pygame.MOUSEMOTION:
            self.pointer = event.pos
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.press(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.release(event.pos, getattr(event, "touch", False))
        return True


async def main() -> None:
    pygame.init()
    pygame.display.set_caption("NXS-Go v0.2")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    fonts = load_fonts()
    app = App()

    running = True
    changed = True
    while running:
        for event in pygame.event.get():
            running = app.handle_event(event) and running
            changed = True
        changed = app.update(pygame.time.get_ticks()) or changed
        if changed:  # Nothing animates, so idle frames would only drain a phone.
            app.draw(screen, fonts)
            pygame.display.flip()
            changed = False
        clock.tick(FPS)
        await asyncio.sleep(0)  # Lets a browser draw the frame.

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
