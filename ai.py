"""
AI implementations for Tessella.

This module provides multiple AI difficulty levels:
- Random (easy): Random move selection
- Minimax (medium/hard): Depth-limited minimax search with alpha-beta pruning potential
- Neural Network (brutal): ML-based position evaluation with minimax
"""

from typing import List, Dict, Tuple, Optional
import random
import numpy as np
from copy import deepcopy
import dill as pickle
from sklearn.neural_network import MLPRegressor

import constants as const

# Global neural network instance (lazy loaded)
_NEURAL_NET: Optional[MLPRegressor] = None


def encode_board(board: 'Board', turns_taken: int) -> List[float]:
    """
    Encode board state as a feature vector for neural network.

    Args:
        board: Current board state
        turns_taken: Number of turns elapsed

    Returns:
        42-element list: [41 position values, turn count]
    """
    encoding = [0.0] * const.BOARD_ENCODING_LENGTH

    # Encode each position (0=empty, 1=player1, -1=player2)
    for i in range(const.MIN_POSITION, const.MAX_POSITION + 1):
        encoding[i - 1] = float(board.positions[i])

    # Last element is turn count
    encoding[-1] = float(turns_taken)

    return encoding


def bogo(moves: Dict[int, List[int]], captures: Dict[int, List[int]], name: str) -> Tuple[int, int]:
    """
    Easy AI: Select a random legal move.

    Args:
        moves: Dictionary mapping token positions to legal move destinations
        captures: Dictionary mapping token positions to capturable positions
        name: AI player name (for logging)

    Returns:
        Tuple of (move_from, move_to)
    """
    options = []

    # Collect all possible moves
    for move_from in moves:
        for move_to in moves[move_from]:
            options.append((move_from, move_to))

    # Collect all possible captures
    for move_from in captures:
        for move_to in captures[move_from]:
            options.append((move_from, move_to))

    # Choose randomly
    random_move = random.choice(options)
    return random_move[0], random_move[1]


def life_heuristic(p1: 'Player', p2: 'Player') -> int:
    """
    Simple heuristic: difference in token count.

    Args:
        p1: Player 1 (maximizing player)
        p2: Player 2 (minimizing player)

    Returns:
        Positive value favors p1, negative favors p2.
        Winning positions get bonus values.
    """
    if not p1.is_alive():
        return -const.MINIMAX_WIN_BONUS
    elif not p2.is_alive():
        return const.MINIMAX_WIN_BONUS
    else:
        return p1.get_life_count() - p2.get_life_count()


def dfs(depth: int, board: 'Board', active_player: 'Player',
        other_player: 'Player') -> Tuple[int, int, int]:
    """
    Minimax search with depth-limited DFS.

    Args:
        depth: Remaining search depth (0 = evaluate at this node)
        board: Current board state
        active_player: Player whose turn it is
        other_player: Opponent

    Returns:
        Tuple of (move_from, move_to, evaluation)
        The evaluation is from active_player's perspective.
    """
    import play as pl  # Avoid circular import

    current_locations = active_player.get_positions()
    current_order = active_player.get_order()

    # Generate all legal options
    options = []
    for token in current_locations:
        moves = pl.get_legal_moves(token, board)
        for move_to in moves:
            options.append((token, move_to))

        captures = pl.get_legal_captures(token, board, current_order)
        for capture_on in captures:
            options.append((token, capture_on))

    best_moves = []
    best_value = const.MINIMAX_MIN_VALUE

    # Evaluate each option
    for option in options:
        # Create copies to test this move
        test_board = deepcopy(board)
        test_active_player = deepcopy(active_player)
        test_other_player = deepcopy(other_player)

        move_from, move_to = int(option[0]), int(option[1])

        # Apply the move
        test_active_player.move_token(move_from, move_to)
        occupant_of_target = test_board.get_occupant_of_position(move_to)

        # Handle capture
        if occupant_of_target not in (const.EMPTY_POSITION, current_order):
            test_other_player.lose_token(move_to)

            # Immediate win detection
            if not test_other_player.is_alive():
                return option[0], option[1], const.MINIMAX_WIN_BONUS + depth

        test_board.change_state(move_from, const.EMPTY_POSITION)
        test_board.change_state(move_to, current_order)

        # Evaluate position
        if depth == 0:
            # Leaf node: use heuristic
            value = life_heuristic(test_active_player, test_other_player)
        else:
            # Recursive search (opponent's turn)
            _, _, value = dfs(depth - 1, test_board, test_other_player, test_active_player)
            value *= -1  # Flip perspective

        # Track best moves
        if value > best_value:
            best_value = value
            best_moves = [option]
        elif value == best_value:
            best_moves.append(option)

    # Break ties randomly
    best_move = random.choice(best_moves)
    return best_move[0], best_move[1], best_value


def nn(depth: int, board: 'Board', active_player: 'Player',
       other_player: 'Player', turn_number: int) -> Tuple[int, int, float]:
    """
    Neural network-based AI with minimax.

    Uses a trained neural network to evaluate board positions,
    combined with minimax search for lookahead.

    Args:
        depth: Remaining search depth
        board: Current board state
        active_player: Player whose turn it is
        other_player: Opponent
        turn_number: Current turn count

    Returns:
        Tuple of (move_from, move_to, evaluation)
        Evaluation is a probability (0-1) of active_player winning.
    """
    import play as pl  # Avoid circular import

    # Lazy load the neural network
    global _NEURAL_NET
    if _NEURAL_NET is None:
        try:
            with open(const.NN_MODEL_FILE, 'rb') as f:
                _NEURAL_NET = pickle.load(f)
        except FileNotFoundError:
            print(f"Warning: Neural network file '{const.NN_MODEL_FILE}' not found.")
            print("Falling back to minimax with heuristic evaluation.")
            # Fallback to regular minimax
            return dfs(depth, board, active_player, other_player)

    current_locations = active_player.get_positions()
    current_order = active_player.get_order()

    # Generate all legal options
    options = []
    for token in current_locations:
        moves = pl.get_legal_moves(token, board)
        for move_to in moves:
            options.append((token, move_to))

        captures = pl.get_legal_captures(token, board, current_order)
        for capture_on in captures:
            options.append((token, capture_on))

    best_moves = []
    best_value = -1.0  # Probability scale: 0-1

    # Evaluate each option
    for option in options:
        # Create copies to test this move
        test_board = deepcopy(board)
        test_active_player = deepcopy(active_player)
        test_other_player = deepcopy(other_player)

        move_from, move_to = int(option[0]), int(option[1])

        # Apply the move
        test_active_player.move_token(move_from, move_to)
        occupant_of_target = test_board.get_occupant_of_position(move_to)

        # Handle capture
        if occupant_of_target not in (const.EMPTY_POSITION, current_order):
            test_other_player.lose_token(move_to)

        test_board.change_state(move_from, const.EMPTY_POSITION)
        test_board.change_state(move_to, current_order)

        # Evaluate position
        if depth == 0:
            # Leaf node: use neural network
            board_encoding = encode_board(test_board, turn_number)
            value = _NEURAL_NET.predict([board_encoding])[0]

            # Ensure value is in valid range
            value = float(np.clip(value, 0.0, 1.0))
        else:
            # Recursive search (opponent's turn)
            _, _, opponent_value = nn(depth - 1, test_board, test_other_player,
                                     test_active_player, turn_number + 1)
            # Flip probability: opponent's win probability = our loss probability
            value = 1.0 - opponent_value

        # Track best moves
        if value > best_value:
            best_value = value
            best_moves = [option]
        elif abs(value - best_value) < 1e-6:  # Float equality with tolerance
            best_moves.append(option)

    # Break ties randomly
    best_move = random.choice(best_moves)
    return best_move[0], best_move[1], best_value


def reset_neural_network() -> None:
    """
    Reset the cached neural network instance.

    Useful for testing or if the model file is updated during runtime.
    """
    global _NEURAL_NET
    _NEURAL_NET = None
