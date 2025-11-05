# Tessella Quick Start Guide

## Setup (One-time)

The conda environment has been created and all dependencies are installed!

### Activate the environment:

```bash
conda activate tessella
```

## Running the Game

### 1. Play Interactive Game (Human vs AI)

```bash
python play.py
```

Then follow the prompts:
- Enter your name or leave blank for AI
- Choose AI difficulty: 1 (easy), 2 (medium), 3 (hard), or 4 (brutal)
- Specify number of games

### 2. Run Unit Tests

```bash
python test_tessella.py
```

Expected output: `Ran 19 tests in 0.001s - OK`

### 3. Test AI vs AI (Quick)

```bash
python test_game.py
```

This runs a quick Easy AI vs Easy AI match.

### 4. Test Neural Network AI

```bash
python test_nn_ai.py
```

This tests the brutal difficulty neural network AI.

## Game Commands

During gameplay, you can type:
- **Number (1-41)**: Select a token position
- **?**: Show all commands
- **s** or **state**: Display board
- **l** or **legal**: Show legal moves
- **r** or **rules**: Display rules
- **b** or **back**: Go back

## AI Difficulty Levels

1. **Easy**: Random moves
2. **Medium**: Minimax with 1-ply lookahead
3. **Hard**: Minimax with 3-ply lookahead
4. **Brutal**: Neural network evaluation

## Files Created

### New Files:
- `constants.py` - Game configuration
- `requirements-minimal.txt` - Minimal dependencies
- `test_tessella.py` - Unit tests (19 tests)
- `test_game.py` - Quick AI vs AI test
- `test_nn_ai.py` - Neural network AI test
- `IMPROVEMENTS.md` - Detailed change log
- `QUICKSTART.md` - This file

### Refactored Files:
- `play.py` - Main game engine (improved)
- `ai.py` - AI implementations (improved)
- `printing.py` - UI and I/O (improved)
- `board_qualities.py` - Board topology (improved)
- `README.md` - Comprehensive documentation

## Test Results

✅ **19 unit tests passed**
✅ **Random AI vs Random AI works**
✅ **Neural Network AI works** (with version compatibility warning)
✅ **All modules import successfully**
✅ **All Python files compile without syntax errors**

## Conda Environment Details

- **Environment name**: `tessella`
- **Python version**: 3.9.25
- **Packages installed**:
  - scikit-learn 1.6.1
  - numpy 1.26.4
  - dill 0.4.0
  - scipy 1.13.1 (dependency)
  - joblib 1.5.2 (dependency)
  - threadpoolctl 3.6.0 (dependency)

## Example Game Session

```bash
$ conda activate tessella
$ python play.py

Welcome to Tessella!
Player 1, enter your name (leave blank for bot): Alice
Welcome Alice!
Player 2, enter your name (leave blank for bot):
Enter a difficulty for this bot (1=easy, 2=medium, 3=hard, 4=brutal): 2
How many games would you like to play? 1

Playing game number 1
It's Alice's turn (X) - Turn 2
Enter an input: ?
...
```

## Troubleshooting

### If conda environment is not found:
```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate tessella
```

### If packages are missing:
```bash
conda activate tessella
pip install -r requirements-minimal.txt
```

### Neural network version warning:
The warning about scikit-learn version (0.22.1 vs 1.6.1) is expected and can be ignored. The model still works correctly. To retrain with the current version, see `README.md`.

## Next Steps

1. **Play the game**: `python play.py`
2. **Read the rules**: Check `README.md` or type `r` during gameplay
3. **Explore the code**: All files have comprehensive documentation
4. **Run tests**: `python test_tessella.py -v` for verbose output

Enjoy playing Tessella! 🎮
