"""
Main game engine for Tessella.

This module contains the core game logic including the Player and Board classes,
move validation, and the main game loop.
"""

from typing import List, Dict, Tuple, Optional
from copy import deepcopy
import board_qualities as bq
import printing as pr
import ai
import constants as const


class Player:
    """Represents a player in the game with their tokens and game state."""

    def __init__(self, positions: List[int], order: int, name: str, difficulty: str):
        """
        Initialize a player.

        Args:
            positions: List of board positions where this player's tokens are located
            order: Player marker (1 for player 1, -1 for player 2)
            name: Player's name
            difficulty: AI difficulty level ('0' for human, '1'-'4' for AI)
        """
        self.positions = positions
        self.order = order
        self.name = name
        self.difficulty = difficulty
        self.is_bot = difficulty != const.DIFFICULTY_HUMAN

    def get_name(self) -> str:
        """Return the player's name."""
        return self.name

    def get_difficulty(self) -> str:
        """Return the difficulty level (0=human, 1=easy, 2=medium, 3=hard, 4=brutal)."""
        return self.difficulty

    def get_order(self) -> int:
        """Return the player's marker (1 or -1)."""
        return self.order

    def get_life_count(self) -> int:
        """Return how many tokens this player has remaining."""
        return len(self.positions)

    def is_alive(self) -> bool:
        """
        Determine if the player is still in the game.

        A player loses when they have fewer than MIN_TOKENS_TO_STAY_ALIVE tokens.
        """
        return self.get_life_count() >= const.MIN_TOKENS_TO_STAY_ALIVE

    def get_positions(self) -> List[int]:
        """Return list of all positions where this player has tokens."""
        return self.positions

    def move_token(self, old_position: int, new_position: int) -> bool:
        """
        Move a token from old_position to new_position.

        Args:
            old_position: Current position of the token
            new_position: Target position for the token

        Returns:
            True if the move was successful
        """
        for i in range(len(self.positions)):
            if self.positions[i] == old_position:
                self.positions[i] = new_position
                return True
        return False

    def lose_token(self, captured_position: int) -> None:
        """
        Remove a token that was captured.

        Args:
            captured_position: Position of the captured token
        """
        self.positions.remove(captured_position)

    def take_turn(self, gameboard: 'Board', other_player: 'Player', turn_count: int) -> bool:
        """
        Execute one turn for this player.

        Args:
            gameboard: Current game board state
            other_player: The opponent
            turn_count: Current turn number

        Returns:
            True when turn is complete
        """
        difficulty = self.get_difficulty()

        # Get all possible moves and captures for all tokens
        possible_moves: Dict[int, List[int]] = {}
        possible_captures: Dict[int, List[int]] = {}

        for token in self.positions:
            possible_moves[token] = get_legal_moves(token, gameboard)
            possible_captures[token] = get_legal_captures(token, gameboard, self.order)

        # Determine move based on difficulty
        if difficulty == const.DIFFICULTY_HUMAN:
            move_from, move_to = self._get_human_move(gameboard, turn_count,
                                                       possible_moves, possible_captures)

        elif difficulty == const.DIFFICULTY_EASY:
            move_from, move_to = ai.bogo(possible_moves, possible_captures, self.name)

        elif difficulty == const.DIFFICULTY_MEDIUM:
            move_from, move_to, _ = ai.dfs(const.MINIMAX_DEPTH_MEDIUM,
                                           deepcopy(gameboard),
                                           deepcopy(self),
                                           deepcopy(other_player))

        elif difficulty == const.DIFFICULTY_HARD:
            move_from, move_to, _ = ai.dfs(const.MINIMAX_DEPTH_HARD,
                                           deepcopy(gameboard),
                                           deepcopy(self),
                                           deepcopy(other_player))

        elif difficulty == const.DIFFICULTY_BRUTAL:
            move_from, move_to, planned_value = ai.nn(const.MINIMAX_DEPTH_NN,
                                                       deepcopy(gameboard),
                                                       deepcopy(self),
                                                       deepcopy(other_player),
                                                       turn_count)
            print(f"Neural network evaluation: {move_from} -> {move_to}, value: {planned_value}")

        else:
            # Fallback to random moves if unknown difficulty
            move_from, move_to = ai.bogo(possible_moves, possible_captures, self.name)

        # Execute the move
        self.move_token(move_from, move_to)
        occupant_of_target = gameboard.get_occupant_of_position(move_to)

        # Remove opponent's token if captured
        if occupant_of_target not in (const.EMPTY_POSITION, self.order):
            other_player.lose_token(move_to)

        gameboard.change_state(move_from, const.EMPTY_POSITION)
        gameboard.change_state(move_to, self.order)

        return True

    def _get_human_move(self, gameboard: 'Board', turn_count: int,
                        possible_moves: Dict[int, List[int]],
                        possible_captures: Dict[int, List[int]]) -> Tuple[int, int]:
        """
        Get a move from a human player via input prompts.

        Args:
            gameboard: Current game board
            turn_count: Current turn number
            possible_moves: Dictionary of legal moves for each token
            possible_captures: Dictionary of legal captures for each token

        Returns:
            Tuple of (move_from, move_to)
        """
        move_is_not_finished = True

        while move_is_not_finished:
            move_from = pr.ask_for_input(gameboard, self.order, self.name,
                                        turn_count, possible_moves, possible_captures)

            # User wants to start over with a different move
            if move_from == '0':
                continue

            move_to = pr.ask_for_input(gameboard, self.order, self.name,
                                      turn_count, possible_moves, possible_captures,
                                      move_from)

            if move_to == '0':
                continue
            else:
                move_is_not_finished = False

        return int(move_from), int(move_to)


class Board:
    """Represents the game board and tracks which positions are occupied."""

    def __init__(self, p1_places: List[int], p2_places: List[int]):
        """
        Initialize the game board.

        Args:
            p1_places: Starting positions for player 1
            p2_places: Starting positions for player 2
        """
        # 0 = unoccupied, 1 = player 1, -1 = player 2
        self.positions: Dict[int, int] = {}

        # Initialize all positions as empty
        for i in range(const.MIN_POSITION, const.MAX_POSITION + 1):
            self.positions[i] = const.EMPTY_POSITION

        # Place player tokens
        for token_1 in p1_places:
            self.positions[token_1] = const.PLAYER_1_MARKER
        for token_2 in p2_places:
            self.positions[token_2] = const.PLAYER_2_MARKER

    def change_state(self, position: int, new_value: int) -> None:
        """
        Update the occupant of a position.

        Args:
            position: Board position to update
            new_value: New occupant (0, 1, or -1)
        """
        self.positions[position] = new_value

    def get_occupant_of_position(self, position: int) -> int:
        """
        Get the current occupant of a position.

        Args:
            position: Board position to query

        Returns:
            0 for empty, 1 for player 1, -1 for player 2
        """
        return self.positions[position]


def get_legal_moves(position: int, board_state: Board) -> List[int]:
    """
    Get all legal moves from a position (adjacent unoccupied positions).

    Args:
        position: Starting position
        board_state: Current board state

    Returns:
        List of valid destination positions
    """
    final_moves = []
    possible_moves = bq.legal_moves[position]

    # Check all adjacent squares for unoccupied ones
    for destination in possible_moves:
        if board_state.get_occupant_of_position(destination) == const.EMPTY_POSITION:
            final_moves.append(destination)

    return final_moves


def get_legal_captures(position: int, board_state: Board, turn: int) -> List[int]:
    """
    Get all legal captures from a position.

    Captures require a pattern of [friendly, friendly, enemy] along any
    straight line (row, column, or diagonal), with the middle token moving
    to capture the enemy token.

    Args:
        position: Position of the token attempting to capture
        board_state: Current board state
        turn: Current player's marker (1 or -1)

    Returns:
        List of positions that can be captured
    """
    final_captures = []

    # Get all rows/columns/diagonals this position is part of
    shared_rows = bq.positions_to_paths[position]

    for row in shared_rows:
        spots_in_row = bq.attack_paths[row]
        index_in_row = spots_in_row.index(position)

        # Look backward in the row for the nearest token
        i = index_in_row - 1
        closest_player_going_down = const.EMPTY_POSITION
        closest_player_going_down_position = 0

        while i >= 0 and closest_player_going_down == const.EMPTY_POSITION:
            board_label = spots_in_row[i]
            occupant = board_state.get_occupant_of_position(board_label)

            if occupant != const.EMPTY_POSITION:
                closest_player_going_down = occupant
                closest_player_going_down_position = board_label
            i -= 1

        # Skip if nothing found in this direction
        if closest_player_going_down == const.EMPTY_POSITION:
            continue

        # Look forward in the row for the nearest token
        i = index_in_row + 1
        closest_player_going_up = const.EMPTY_POSITION
        closest_player_going_up_position = 0

        while i < len(spots_in_row) and closest_player_going_up == const.EMPTY_POSITION:
            board_label = spots_in_row[i]
            occupant = board_state.get_occupant_of_position(board_label)

            if occupant != const.EMPTY_POSITION:
                closest_player_going_up = occupant
                closest_player_going_up_position = board_label
            i += 1

        # Skip if nothing found in this direction
        if closest_player_going_up == const.EMPTY_POSITION:
            continue

        # Skip if same player on both sides (can't capture)
        if closest_player_going_up == closest_player_going_down:
            continue

        # We have a capture opportunity
        # Friend is down, foe is up
        if closest_player_going_down == turn:
            capturable_square = closest_player_going_up_position
        # Friend is up, foe is down
        else:
            capturable_square = closest_player_going_down_position

        final_captures.append(capturable_square)

    return final_captures


class GameMatch:
    """Manages a match (one or more games) between two players."""

    def __init__(self, player_1_name: str = '', player_2_name: str = '',
                 player_1_difficulty: str = '', player_2_difficulty: str = '',
                 game_count: str = ''):
        """
        Initialize a match.

        Args:
            player_1_name: Name of player 1 (empty for bot)
            player_2_name: Name of player 2 (empty for bot)
            player_1_difficulty: Difficulty level for player 1
            player_2_difficulty: Difficulty level for player 2
            game_count: Number of games to play
        """
        if game_count == '':
            player_1_name, player_2_name, player_1_difficulty, player_2_difficulty, game_count = pr.introduction()

        self.p1_name = player_1_name
        self.p2_name = player_2_name
        self.p1_difficulty = player_1_difficulty
        self.p2_difficulty = player_2_difficulty
        self.num_games = int(game_count)
        self.p1_wins = 0
        self.p2_wins = 0

    def create_game(self, swap_players: bool = False) -> Tuple[Player, Player, Board]:
        """
        Create a new game with fresh board state.

        Args:
            swap_players: If True, swap which player goes first

        Returns:
            Tuple of (player1, player2, gameboard)
        """
        if swap_players:
            p1_name, p2_name = self.p2_name, self.p1_name
            p1_diff, p2_diff = self.p2_difficulty, self.p1_difficulty
        else:
            p1_name, p2_name = self.p1_name, self.p2_name
            p1_diff, p2_diff = self.p1_difficulty, self.p2_difficulty

        p1 = Player(const.PLAYER_1_START_POSITIONS.copy(), const.PLAYER_1_MARKER,
                   p1_name, p1_diff)
        p2 = Player(const.PLAYER_2_START_POSITIONS.copy(), const.PLAYER_2_MARKER,
                   p2_name, p2_diff)
        gameboard = Board(p1.get_positions(), p2.get_positions())

        return p1, p2, gameboard

    def play_game(self, game_number: int) -> None:
        """
        Play a single game.

        Args:
            game_number: Current game number in the match
        """
        # Alternate who goes first
        swap_players = (game_number % 2 == 0)
        p1, p2, gameboard = self.create_game(swap_players)

        print(f"Playing game number {game_number}")

        it_is_player_ones_turn = True
        turn_count = 1

        # Play until someone loses or turn limit reached
        while p1.is_alive() and p2.is_alive() and turn_count < const.MAX_TURNS_PER_GAME:
            turn_count += 1

            if it_is_player_ones_turn:
                p1.take_turn(gameboard, p2, turn_count)
                it_is_player_ones_turn = False
            else:
                p2.take_turn(gameboard, p1, turn_count)
                it_is_player_ones_turn = True

        # Determine winner and update scores
        self._determine_winner(p1, p2, turn_count, swap_players)

        print(f"Match score - {self.p1_name}: {self.p1_wins} {self.p2_name}: {self.p2_wins}")

    def _determine_winner(self, p1: Player, p2: Player, turn_count: int,
                         swap_players: bool) -> None:
        """
        Determine the winner of a game and update match scores.

        Args:
            p1: Player 1
            p2: Player 2
            turn_count: Final turn count
            swap_players: Whether players were swapped this game
        """
        if not p2.is_alive():
            if not swap_players:
                self.p1_wins += 1
            else:
                self.p2_wins += 1
            print(f"{p1.get_name()} wins in {turn_count} turns!")

        elif not p1.is_alive():
            if not swap_players:
                self.p2_wins += 1
            else:
                self.p1_wins += 1
            print(f"{p2.get_name()} wins in {turn_count} turns!")

        else:
            # Tiebreaker: most lives remaining
            p1_lives = p1.get_life_count()
            p2_lives = p2.get_life_count()

            if p1_lives > p2_lives:
                if not swap_players:
                    self.p1_wins += 1
                else:
                    self.p2_wins += 1
                print(f"{p1.get_name()} wins in tiebreaker, with {p1_lives} lives to {p2_lives}!")

            elif p1_lives < p2_lives:
                if not swap_players:
                    self.p2_wins += 1
                else:
                    self.p1_wins += 1
                print(f"{p2.get_name()} wins in tiebreaker, with {p2_lives} lives to {p1_lives}!")

            else:
                # Exact tie - give win to player 2
                self.p2_wins += 1
                print(f"{p2.get_name()} wins! Both players have {p1_lives} lives remaining!")

    def play_match(self) -> None:
        """Play the full match (all games) and announce the grand champion."""
        for game_number in range(1, self.num_games + 1):
            self.play_game(game_number)

        # Announce final results
        print(f"\nFinal match score - {self.p1_name}: {self.p1_wins} {self.p2_name}: {self.p2_wins}")

        if self.p1_wins > self.p2_wins:
            print(f"{self.p1_name} is the grand champion!")
        elif self.p1_wins < self.p2_wins:
            print(f"{self.p2_name} is the grand champion!")
        else:
            print("You both did semi-good!")


def main():
    """Main entry point for the game."""
    match = GameMatch()
    match.play_match()


if __name__ == "__main__":
    main()
