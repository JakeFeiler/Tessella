# Tessella

A Python implementation of Tessella, a strategic two-player board game designed by Michael Lefkowitz.

## Overview

Tessella is played on a unique diamond-shaped board with 41 positions consisting of octagons and squares. The objective is to be the first player to capture 4 of your opponent's 7 tokens through strategic movement and capture mechanics.

## Features

- **Human vs Human**: Play against a friend locally
- **Human vs AI**: Challenge the computer at various difficulty levels
- **AI vs AI**: Watch AI players compete
- **Multiple AI Difficulties**:
  - Easy (Random): Makes random legal moves
  - Medium (Minimax 1): Looks ahead 1 move
  - Hard (Minimax 3): Looks ahead 3 moves
  - Brutal (Neural Network): Uses machine learning for position evaluation
- **Match Play**: Play multiple games with score tracking
- **Type-annotated codebase**: Modern Python with type hints for better IDE support

## Installation

### Requirements

- Python 3.7+
- pip

### Setup

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements-minimal.txt
```

## How to Play

### Starting the Game

Run the main game file:

```bash
python play.py
```

### Game Setup

1. Enter player names (leave blank to create an AI opponent)
2. Choose AI difficulty if applicable (1=easy, 2=medium, 3=hard, 4=brutal)
3. Specify how many games to play in the match

### Game Rules

**Objective**: Capture 4 of your opponent's 7 tokens to win.

**Each Turn**: You must either:
1. **Move** a token to an adjacent empty position (positions that share an edge)
2. **Capture** an opponent's token

**Movement**: Tokens move to adjacent unoccupied positions. Octagons have up to 8 adjacent positions, squares have up to 4.

**Capturing**: Captures occur along straight lines (rows, columns, diagonals) when you create this pattern:
- **[Your Token] → [Your Token] → [Enemy Token]**

The middle token moves to capture the enemy token. Think of it like:
- Back token = gun barrel
- Middle token = bullet
- Enemy token = target

Empty spaces are allowed between tokens in the sequence.

**Special Capture Rule**: You can capture along the 4x4 grid of squares even though squares don't share edges for movement.

### In-Game Commands

While playing, you can type:
- `<number 1-41>`: Select a token position
- `?`: Show all available commands
- `s` or `state`: Display the current board
- `l` or `legal`: Show all legal moves
- `r` or `rules`: Display the rules
- `b` or `back`: Go back and select a different token

## Board Layout

The board has 41 positions arranged in a diamond pattern with alternating octagons and squares:

```
Position Layout (simplified):
        25
      20  41  24
    15  37  19  40  23
  10  33  14  36  18  39  22
 5  29   9  32  13  35  17  38  21
   4  28   8  31  12  34  16
     3  27   7  30  11
       2  26   6
         1
```

- Player 1 (X) starts on: 1, 2, 3, 4, 6, 11, 16
- Player 2 (O) starts on: 10, 15, 20, 22, 23, 24, 25

## Code Structure

```
Tessella/
├── play.py              # Main game engine (Player, Board, GameMatch classes)
├── ai.py                # AI implementations (random, minimax, neural network)
├── board_qualities.py   # Board topology and movement rules
├── printing.py          # User interface and I/O
├── constants.py         # Game constants and configuration
├── generate_data.py     # Training data generation for ML
├── train.ipynb          # Jupyter notebook for training neural networks
├── test_tessella.py     # Unit tests
├── mlp_5.pkl            # Pre-trained neural network model
├── board_state.txt      # Board display template
├── board_labels.txt     # Position labels for display
├── requirements-minimal.txt  # Minimal dependencies
└── README.md            # This file
```

## Development

### Running Tests

```bash
python -m pytest test_tessella.py
```

Or with verbose output:

```bash
python -m pytest test_tessella.py -v
```

Or run directly:

```bash
python test_tessella.py
```

### Code Quality Features

- **Type hints** throughout for better IDE support and error detection
- **Docstrings** for all classes and functions
- **Constants** centralized for easy configuration
- **Modular design** with clear separation of concerns
- **Comprehensive tests** for core game logic

### Training Your Own Neural Network

1. Generate training data:
```bash
python generate_data.py
```

2. Train the model using the Jupyter notebook:
```bash
jupyter notebook train.ipynb
```

The neural network learns position evaluation from thousands of simulated games.

## Architecture Improvements

This implementation includes several improvements over typical board game code:

1. **No Global Variables**: All game state is encapsulated in objects
2. **Type Safety**: Full type annotations for better code quality
3. **Better Error Handling**: Input validation and error recovery
4. **Minimal Dependencies**: Only 3 required packages
5. **GameMatch Class**: Proper encapsulation of match-level logic
6. **Constants Module**: No magic numbers scattered through code
7. **Comprehensive Testing**: Unit tests for core functionality

## Example Game

```
Welcome to Tessella!
Player 1, enter your name (leave blank for bot): Alice
Welcome Alice!
Player 2, enter your name (leave blank for bot):
Enter a difficulty for this bot (1=easy, 2=medium, 3=hard, 4=brutal): 3
How many games would you like to play? 1

Playing game number 1
It's Alice's turn (X) - Turn 2
Enter an input: ?
<Shows available commands>
Enter an input: l
<Shows legal moves>
Enter an input: 1
Enter an input (1 -> ?): 5
Moving token to 5 from 1
...
Alice wins in 45 turns!
Match score - Alice: 1 Tess: 0

Final match score - Alice: 1 Tess: 0
Alice is the grand champion!
```

## Known Limitations

- The neural network model requires the `mlp_5.pkl` file to be present for difficulty level 4
- Board display requires `board_state.txt` and `board_labels.txt` files
- No save/load game functionality (games must be played in one session)
- No network multiplayer

## Contributing

This is an educational implementation. Areas for potential improvement:
- Alpha-beta pruning for faster AI
- Transposition tables for position caching
- Opening book for early game
- Save/load functionality
- GUI implementation
- Network multiplayer

## Credits

- **Game Design**: Michael Lefkowitz
- **Implementation**: Nicholas Lenz (with improvements by Claude)

## License

This is an educational project. Check with Michael Lefkowitz regarding the game rules and design.

---

Have fun playing Tessella! 🎮
