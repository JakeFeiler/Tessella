"""
User interface and I/O handling for Tessella.

This module manages all player interactions including:
- Game setup and configuration
- Move input and validation
- Board display
- Help and rules display
"""

from typing import Dict, List, Tuple
import board_qualities as bq
import constants as const
import time

def introduction() -> Tuple[str, str, str, str, str]:
    """
    Game setup: get player names, difficulties, and match configuration.

    Returns:
        Tuple of (p1_name, p2_name, p1_difficulty, p2_difficulty, game_count)
    """
    print("Welcome to Tessella!")

    # Player 1 setup
    p1_name = input("Player 1, enter your name (leave blank for bot): ").strip()
    p1_difficulty = const.DIFFICULTY_HUMAN

    if p1_name == '':
        p1_name = const.DEFAULT_BOT_1_NAME
        p1_difficulty = _get_difficulty_input("this bot")
    else:
        print(f"Welcome {p1_name}!")

    # Player 2 setup
    p2_name = input("Player 2, enter your name (leave blank for bot): ").strip()
    p2_difficulty = const.DIFFICULTY_HUMAN

    if p2_name == '':
        p2_name = const.DEFAULT_BOT_2_NAME
        p2_difficulty = _get_difficulty_input("this bot")
    else:
        print(f"Welcome {p2_name}!")

    # Game count with validation
    game_count = _get_game_count_input()

    print("\n\nFeel free to type '?' at any point for a list of all allowable inputs")
    time.sleep(1)
    print("Setting up board...")
    time.sleep(1)
    print("\n\n")

    return p1_name, p2_name, p1_difficulty, p2_difficulty, game_count


def _get_difficulty_input(player_desc: str) -> str:
    """
    Get and validate difficulty level input.

    Args:
        player_desc: Description of the player (e.g., "Player 1" or "this bot")

    Returns:
        Valid difficulty string
    """
    while True:
        difficulty = input(f"Enter a difficulty for {player_desc} (1=easy, 2=medium, 3=hard, 4=brutal): ").strip()

        if difficulty in const.VALID_DIFFICULTIES and difficulty != const.DIFFICULTY_HUMAN:
            return difficulty

        print(f"Invalid difficulty. Please enter 1, 2, 3, or 4.")


def _get_game_count_input() -> str:
    """
    Get and validate game count input.

    Returns:
        Valid game count as string
    """
    while True:
        try:
            game_count = input("How many games would you like to play? ").strip()
            count = int(game_count)

            if count < 1:
                print("Please enter a positive number of games.")
                continue

            if count > 1000:
                confirm = input(f"{count} games is a lot! Are you sure? (y/n): ").strip().lower()
                if confirm not in ('y', 'yes'):
                    continue

            return game_count

        except ValueError:
            print("Please enter a valid number.")

def bot_intro(name):
    print("Activating '" + name + "'...")
    time.sleep(.8)
    print("Generating self-awareness...")
    time.sleep(.8)
    print("Solving Riemann Hypothesis...")
    time.sleep(.1)
    print("Determing if ocean is soup...")
    time.sleep(2)

def print_current_board_state(gameboard: 'Board') -> None:
    """
    Print the board with current token positions.

    Args:
        gameboard: Current game board state
    """
    try:
        with open(const.BOARD_STATE_FILE, 'r') as board_state, \
             open(const.BOARD_LABELS_FILE, 'r') as board_labels:

            label_lines = [line.rstrip('\n') for line in board_labels]
            position_to_look_at = 0

            for line_position, line in enumerate(board_state):
                # Replace 'x' markers with actual game state
                for position, character in enumerate(line):
                    if character == 'x':
                        occupant = gameboard.get_occupant_of_position(
                            bq.order_of_cells[position_to_look_at]
                        )

                        # Convert to display character
                        if occupant == const.EMPTY_POSITION:
                            display = ' '
                        elif occupant == const.PLAYER_1_MARKER:
                            display = 'X'
                        else:
                            display = 'O'

                        line = line[:position] + display + line[position+1:]
                        position_to_look_at += 1

                # Pad line and add labels
                line = line.rstrip('\n') + " " * (100 - len(line))
                print(line, end="")

                if line_position < len(label_lines):
                    print(label_lines[line_position])
                else:
                    print()

    except FileNotFoundError as e:
        print(f"Error: Could not find board display file: {e.filename}")
        print("Board display is unavailable.")

def ask_for_input(gameboard: 'Board', turn: int, name: str, turn_count: int,
                  moves: Dict[int, List[int]], captures: Dict[int, List[int]],
                  move_from: int = 0) -> str:
    """
    Get input from the user for a move.

    Args:
        gameboard: Current board state
        turn: Current player's marker
        name: Player's name
        turn_count: Current turn number
        moves: Dictionary of legal moves
        captures: Dictionary of legal captures
        move_from: If non-zero, getting destination for this source position

    Returns:
        String representation of selected position or '0' to go back
    """
    if move_from == 0:
        print_status_line(name, turn, turn_count)

    while True:
        # Prompt based on whether selecting source or destination
        if move_from == 0:
            command = input("Enter an input: ").lower().strip()
        else:
            command = input(f"Enter an input ({move_from} -> ?): ").lower().strip()

        # Handle special commands
        if command == '?':
            show_options()
        elif command in ('s', 'state'):
            print_current_board_state(gameboard)
        elif command in ('l', 'legal'):
            show_legal_moves(moves, captures)
        elif command in ('r', 'rules'):
            show_rules()
        elif command in ('b', 'back'):
            return '0'
        else:
            # Try to parse as position number
            try:
                position = int(command)

                if const.MIN_POSITION <= position <= const.MAX_POSITION:
                    final_position = check_if_move_is_legal(position, moves, captures, move_from)
                    if final_position != 0:
                        return str(final_position)
                else:
                    print(f"Position out of range (must be {const.MIN_POSITION} through {const.MAX_POSITION})")

            except ValueError:
                print("Please enter a valid input (type '?' to see all inputs)")

def check_if_move_is_legal(position: int, moves: Dict[int, List[int]],
                           captures: Dict[int, List[int]], move_from: int) -> int:
    """
    Validate if a move is legal.

    Args:
        position: Position being selected
        moves: Dictionary of legal moves
        captures: Dictionary of legal captures
        move_from: Source position (0 if selecting source)

    Returns:
        Position if valid, 0 if invalid
    """
    # Selecting source token
    if move_from == 0:
        if position in moves:
            return position
        else:
            print(f"You have no tokens on position {position}")
            print("Type l(egal) to see your legal moves")
            return 0

    # Selecting destination
    else:
        if position in moves[move_from]:
            print(f"Moving token to {position} from {move_from}")
            return position
        elif position in captures[move_from]:
            print(f"Capturing token on {position} from {move_from}")
            return position
        else:
            print(f"You cannot move to {position} with the token on {move_from}")
            print("Type l(egal) to see your legal moves")
            return 0

def show_legal_moves(moves: Dict[int, List[int]], captures: Dict[int, List[int]]) -> None:
    """
    Display all legal moves and captures for the current player.

    Args:
        moves: Dictionary of legal moves for each token
        captures: Dictionary of legal captures for each token
    """
    has_any_moves = False

    for position in moves:
        move_destinations = moves[position]
        capture_destinations = captures[position]

        # Show moves
        if move_destinations:
            has_any_moves = True
            move_str = ", ".join(map(str, move_destinations))
            print(f"Your token on spot {position} can move to spot(s) {move_str}")

        # Show captures
        if capture_destinations:
            has_any_moves = True
            capture_str = ", ".join(map(str, capture_destinations))
            print(f"Your token on spot {position} can capture the token(s) on spots {capture_str}")

    if not has_any_moves:
        print("No legal moves available!")

def print_status_line(name: str, turn: int, turn_count: int) -> None:
    """
    Print the current turn status.

    Args:
        name: Player's name
        turn: Player's marker (1 or -1)
        turn_count: Current turn number
    """
    marker = 'X' if turn == const.PLAYER_1_MARKER else 'O'
    print(f"It's {name}'s turn ({marker}) - Turn {turn_count}")

def show_rules() -> None:
    """Display the complete game rules."""
    print("""\n\nWelcome to Tessella! To win the game, you must be the first to capture 4 of your opponents 7 tokens.
Every turn you have 2 options: move a token, or capture an enemy's token. You must take one of these two actions.


Moving a token simply involves moving a token to an adjacent, unoccupied shape (it must share a side).
A token on a central octagon, for instance, could move to up to 8 shapes. A token on a square could move to up to 4.


Capturing tokens happen along rows, columns, and diagonals of the gameboard.
In order to capture, a sequence must exist on one of these straight lines of: your token, your token, enemy token.
Unoccupied shapes are allowed in between, and more tokens may come before or after this sequence, but this precise sequence must exist somewhere on the row/column/diagonal.

To capture, the middle token moves to occupy the enemy token's position on the gameboard. The enemy token is then removed.
Think of it like a queen in chess, or perhaps like the back token as the gun barrel, the middle token as the bullet, and your opponent's token as the target.

As an example, say your opponent had tokens on shapes 5, 38, and 21 while you had tokens on shapes 13 and 35.
Two sequences of <you, you, opponent> exist on this row.
You could either use 13 to capture on 5 (35 is the 'barrel'), or use 35 to capture on 38 (13 is the 'barrel').
Note that if it was your opponent's turn, they could use 38 to capture on 35, as they also have the needed sequence (21 is the 'barrel').

You can also capture along the 4 rows and 4 columns of the 4x4 grid of squares, even though the squares do not share sides.
The grid's diagonals are already part of rows and columns of alternating octagons and squares, so you may not ignore the octagons to make captures in those directions.
Note that in the board's diamond orientation, the diagonals appear as the horizontal and vertical rows, and vice-versa.



Have fun!\n\n""")

def show_options() -> None:
    """Display all valid input commands."""
    print("\nHere are a list of all valid inputs")
    print(f"<Integer from {const.MIN_POSITION} to {const.MAX_POSITION}>: Move your token from this square")
    print(f"After doing so: <Integer from {const.MIN_POSITION} to {const.MAX_POSITION}>: Move your token to this square\n\n")

    print("?: Get this list you're already looking at")
    print("s(tate): See the current board state, and the labels of all positions on the board")
    print("r(ules): Learn the rules of Tessella")
    print("l(egal): See all moves you can legally make\n\n")
    print("b(ack): When choosing a token's destination, reselect which token to move")

def ai_thought(name: str) -> None:
    """
    Display AI thinking animation.

    Args:
        name: AI player name
    """
    print(f"{name} is considering their moves very carefully...")
    time.sleep(3)
    print("Very very carefully...")
    time.sleep(3)


def ai_decision(name: str, move_to: int, move_from: int, moves: Dict[int, List[int]]) -> None:
    """
    Announce the AI's decision.

    Args:
        name: AI player name
        move_to: Destination position
        move_from: Source position
        moves: Dictionary of legal moves
    """
    if move_to in moves[move_from]:
        print(f"{name} moved to {move_to} from {move_from}")
    else:
        print(f"{name} captured on {move_to} from {move_from}")
        print("Take that!")
    time.sleep(3)
