#!/usr/bin/env python3
"""
Quick test to verify the game runs with AI vs AI.
"""

from play import GameMatch
import constants as const

def test_ai_game():
    """Test a quick AI vs AI game."""
    print("Testing AI vs AI game (Easy vs Easy)...\n")

    # Create a match: Easy AI vs Easy AI, 1 game
    match = GameMatch(
        player_1_name=const.DEFAULT_BOT_1_NAME,
        player_2_name=const.DEFAULT_BOT_2_NAME,
        player_1_difficulty=const.DIFFICULTY_EASY,
        player_2_difficulty=const.DIFFICULTY_EASY,
        game_count='1'
    )

    # Play the match
    match.play_match()

    print("\n✅ Game completed successfully!")
    print(f"Final Score - {match.p1_name}: {match.p1_wins}, {match.p2_name}: {match.p2_wins}")

if __name__ == "__main__":
    test_ai_game()
