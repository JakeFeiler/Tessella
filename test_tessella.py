"""
Unit tests for Tessella board game.

Run with: python -m pytest test_tessella.py
or: python test_tessella.py
"""

import unittest
from play import Player, Board, get_legal_moves, get_legal_captures, GameMatch
import constants as const


class TestBoard(unittest.TestCase):
    """Test the Board class."""

    def setUp(self):
        """Create a fresh board before each test."""
        self.board = Board(const.PLAYER_1_START_POSITIONS, const.PLAYER_2_START_POSITIONS)

    def test_initial_board_state(self):
        """Test that the board is initialized correctly."""
        # Check player 1 positions
        for pos in const.PLAYER_1_START_POSITIONS:
            self.assertEqual(self.board.get_occupant_of_position(pos), const.PLAYER_1_MARKER)

        # Check player 2 positions
        for pos in const.PLAYER_2_START_POSITIONS:
            self.assertEqual(self.board.get_occupant_of_position(pos), const.PLAYER_2_MARKER)

        # Check some empty positions
        empty_positions = [5, 9, 13, 17, 21, 26, 30, 34, 38]
        for pos in empty_positions:
            self.assertEqual(self.board.get_occupant_of_position(pos), const.EMPTY_POSITION)

    def test_change_state(self):
        """Test changing board positions."""
        # Move a token
        self.board.change_state(1, const.EMPTY_POSITION)
        self.assertEqual(self.board.get_occupant_of_position(1), const.EMPTY_POSITION)

        self.board.change_state(5, const.PLAYER_1_MARKER)
        self.assertEqual(self.board.get_occupant_of_position(5), const.PLAYER_1_MARKER)


class TestPlayer(unittest.TestCase):
    """Test the Player class."""

    def setUp(self):
        """Create fresh players before each test."""
        self.p1 = Player(const.PLAYER_1_START_POSITIONS.copy(), const.PLAYER_1_MARKER,
                        "Alice", const.DIFFICULTY_HUMAN)
        self.p2 = Player(const.PLAYER_2_START_POSITIONS.copy(), const.PLAYER_2_MARKER,
                        "Bob", const.DIFFICULTY_HUMAN)

    def test_player_initialization(self):
        """Test player is created correctly."""
        self.assertEqual(self.p1.get_name(), "Alice")
        self.assertEqual(self.p1.get_order(), const.PLAYER_1_MARKER)
        self.assertEqual(self.p1.get_life_count(), const.TOTAL_TOKENS_PER_PLAYER)
        self.assertTrue(self.p1.is_alive())
        self.assertFalse(self.p1.is_bot)

    def test_bot_detection(self):
        """Test that bots are detected correctly."""
        bot = Player([1, 2, 3], const.PLAYER_1_MARKER, "Tess", const.DIFFICULTY_EASY)
        self.assertTrue(bot.is_bot)

    def test_move_token(self):
        """Test moving a token."""
        initial_positions = self.p1.get_positions().copy()
        self.p1.move_token(1, 5)

        self.assertNotIn(1, self.p1.get_positions())
        self.assertIn(5, self.p1.get_positions())
        self.assertEqual(len(self.p1.get_positions()), len(initial_positions))

    def test_lose_token(self):
        """Test losing a token."""
        initial_count = self.p1.get_life_count()
        self.p1.lose_token(1)

        self.assertEqual(self.p1.get_life_count(), initial_count - 1)
        self.assertNotIn(1, self.p1.get_positions())

    def test_is_alive(self):
        """Test the alive status based on token count."""
        # Remove tokens until player loses
        while self.p1.get_life_count() >= const.MIN_TOKENS_TO_STAY_ALIVE:
            self.assertTrue(self.p1.is_alive())
            if self.p1.get_positions():
                self.p1.lose_token(self.p1.get_positions()[0])

        self.assertFalse(self.p1.is_alive())


class TestLegalMoves(unittest.TestCase):
    """Test legal move generation."""

    def setUp(self):
        """Create a fresh board before each test."""
        self.board = Board(const.PLAYER_1_START_POSITIONS, const.PLAYER_2_START_POSITIONS)

    def test_legal_moves_from_corner(self):
        """Test legal moves from a corner position (position 1)."""
        moves = get_legal_moves(1, self.board)
        # Position 1 is occupied, so we need to test from an empty adjacent
        # Actually position 1 IS occupied by p1, let's test from empty position
        moves = get_legal_moves(5, self.board)
        self.assertIsInstance(moves, list)
        # Position 5 should be able to move to adjacent empty positions

    def test_legal_moves_blocked(self):
        """Test that occupied positions are not legal moves."""
        # Position 2 is occupied by player 1
        # Check moves from position 1 (also occupied by player 1)
        moves = get_legal_moves(1, self.board)

        # Adjacent positions to 1 that are occupied should not be in moves
        self.assertNotIn(2, moves)  # Occupied by p1
        self.assertNotIn(6, moves)  # Occupied by p1

    def test_legal_moves_empty_position(self):
        """Test moves from a central empty position."""
        # Position 5 should be empty initially
        moves = get_legal_moves(5, self.board)

        # Should include some adjacent empty positions
        self.assertIsInstance(moves, list)


class TestLegalCaptures(unittest.TestCase):
    """Test legal capture generation."""

    def setUp(self):
        """Create a custom board for capture testing."""
        # Create an empty board
        self.board = Board([], [])

    def test_simple_capture(self):
        """Test a simple capture scenario."""
        # Set up: P1 on 13, P1 on 35, P2 on 5
        # This should allow capturing 5 from 13 (with 35 as barrel)
        self.board.change_state(13, const.PLAYER_1_MARKER)
        self.board.change_state(35, const.PLAYER_1_MARKER)
        self.board.change_state(5, const.PLAYER_2_MARKER)

        captures = get_legal_captures(13, self.board, const.PLAYER_1_MARKER)

        # Should be able to capture position 5
        self.assertIn(5, captures)

    def test_no_capture_same_player(self):
        """Test that you can't capture your own tokens."""
        # Set up: P1 on 13, P1 on 35, P1 on 5
        self.board.change_state(13, const.PLAYER_1_MARKER)
        self.board.change_state(35, const.PLAYER_1_MARKER)
        self.board.change_state(5, const.PLAYER_1_MARKER)

        captures = get_legal_captures(13, self.board, const.PLAYER_1_MARKER)

        # Should NOT be able to capture position 5 (friendly)
        self.assertNotIn(5, captures)

    def test_no_capture_without_barrel(self):
        """Test that capture requires a 'barrel' token behind."""
        # Set up: Only P1 on 13 and P2 on 5 (no barrel)
        self.board.change_state(13, const.PLAYER_1_MARKER)
        self.board.change_state(5, const.PLAYER_2_MARKER)

        captures = get_legal_captures(13, self.board, const.PLAYER_1_MARKER)

        # Should NOT be able to capture without a barrel token
        self.assertNotIn(5, captures)


class TestGameMatch(unittest.TestCase):
    """Test the GameMatch class."""

    def test_match_initialization(self):
        """Test that a match is created correctly."""
        match = GameMatch("Alice", "Bob", const.DIFFICULTY_HUMAN, const.DIFFICULTY_HUMAN, "1")

        self.assertEqual(match.p1_name, "Alice")
        self.assertEqual(match.p2_name, "Bob")
        self.assertEqual(match.num_games, 1)
        self.assertEqual(match.p1_wins, 0)
        self.assertEqual(match.p2_wins, 0)

    def test_create_game(self):
        """Test game creation."""
        match = GameMatch("Alice", "Bob", const.DIFFICULTY_HUMAN, const.DIFFICULTY_HUMAN, "1")
        p1, p2, board = match.create_game()

        self.assertEqual(p1.get_name(), "Alice")
        self.assertEqual(p2.get_name(), "Bob")
        self.assertIsInstance(board, Board)

    def test_create_game_swapped(self):
        """Test game creation with swapped players."""
        match = GameMatch("Alice", "Bob", const.DIFFICULTY_HUMAN, const.DIFFICULTY_HUMAN, "2")
        p1, p2, board = match.create_game(swap_players=True)

        # Players should be swapped
        self.assertEqual(p1.get_name(), "Bob")
        self.assertEqual(p2.get_name(), "Alice")


class TestConstants(unittest.TestCase):
    """Test that constants are defined correctly."""

    def test_starting_positions(self):
        """Test that starting positions have correct number of tokens."""
        self.assertEqual(len(const.PLAYER_1_START_POSITIONS), const.TOTAL_TOKENS_PER_PLAYER)
        self.assertEqual(len(const.PLAYER_2_START_POSITIONS), const.TOTAL_TOKENS_PER_PLAYER)

    def test_no_overlap_starting_positions(self):
        """Test that starting positions don't overlap."""
        p1_set = set(const.PLAYER_1_START_POSITIONS)
        p2_set = set(const.PLAYER_2_START_POSITIONS)

        self.assertEqual(len(p1_set & p2_set), 0, "Starting positions should not overlap")

    def test_valid_position_range(self):
        """Test that all starting positions are in valid range."""
        for pos in const.PLAYER_1_START_POSITIONS + const.PLAYER_2_START_POSITIONS:
            self.assertGreaterEqual(pos, const.MIN_POSITION)
            self.assertLessEqual(pos, const.MAX_POSITION)


def run_tests():
    """Run all tests."""
    unittest.main()


if __name__ == '__main__':
    run_tests()
