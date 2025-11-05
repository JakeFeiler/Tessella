#!/usr/bin/env python3
"""
Test the neural network AI (difficulty 4 - brutal).
"""

from play import GameMatch
import constants as const

def test_nn_ai():
    """Test neural network AI vs random AI."""
    print("Testing Neural Network AI (Brutal) vs Random AI (Easy)...\n")

    # Create a match: Neural Network vs Random, 1 game
    match = GameMatch(
        player_1_name="NeuralNet",
        player_2_name="RandomBot",
        player_1_difficulty=const.DIFFICULTY_BRUTAL,
        player_2_difficulty=const.DIFFICULTY_EASY,
        game_count='1'
    )

    # Play the match
    match.play_match()

    print("\n✅ Neural Network AI game completed successfully!")
    print(f"Final Score - {match.p1_name}: {match.p1_wins}, {match.p2_name}: {match.p2_wins}")

if __name__ == "__main__":
    test_nn_ai()
