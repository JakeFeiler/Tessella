"""
Constants and configuration for the Tessella game.

This module centralizes all magic numbers and configuration values
used throughout the game to improve maintainability.
"""

# Game Rules
TOTAL_TOKENS_PER_PLAYER = 7
MIN_TOKENS_TO_STAY_ALIVE = 4
TOKENS_TO_CAPTURE_TO_WIN = 4
MAX_TURNS_PER_GAME = 200

# Board Configuration
TOTAL_BOARD_POSITIONS = 41
MIN_POSITION = 1
MAX_POSITION = 41

# Player Identifiers
EMPTY_POSITION = 0
PLAYER_1_MARKER = 1
PLAYER_2_MARKER = -1

# Starting Positions
PLAYER_1_START_POSITIONS = [1, 2, 3, 4, 6, 11, 16]
PLAYER_2_START_POSITIONS = [10, 15, 20, 22, 23, 24, 25]

# Difficulty Levels
DIFFICULTY_HUMAN = '0'
DIFFICULTY_EASY = '1'      # Random moves
DIFFICULTY_MEDIUM = '2'    # Minimax depth 1
DIFFICULTY_HARD = '3'      # Minimax depth 3
DIFFICULTY_BRUTAL = '4'    # Neural network

VALID_DIFFICULTIES = {DIFFICULTY_HUMAN, DIFFICULTY_EASY, DIFFICULTY_MEDIUM,
                      DIFFICULTY_HARD, DIFFICULTY_BRUTAL}

# AI Configuration
MINIMAX_DEPTH_MEDIUM = 1
MINIMAX_DEPTH_HARD = 3
MINIMAX_DEPTH_NN = 1
MINIMAX_MIN_VALUE = -10
MINIMAX_WIN_BONUS = 7

# Neural Network Configuration
NN_MODEL_FILE = 'mlp_5.pkl'
TRAINING_DATA_FILE = 'training_data_2.pkl'
BOARD_ENCODING_LENGTH = 42  # 41 positions + 1 turn count

# Bot Names
DEFAULT_BOT_1_NAME = "Tess"
DEFAULT_BOT_2_NAME = "Ella"

# UI Configuration
COMMAND_SEPARATOR = " -> "
BOARD_STATE_FILE = 'board_state.txt'
BOARD_LABELS_FILE = 'board_labels.txt'
