# Chess Game - Player vs Computer

A web-based chess game built with FastAPI and vanilla JavaScript where you can play against the computer.

## Features

- **Player vs Computer**: Play as White against a computer opponent
- **Web-Based**: Access the game through your web browser
- **Interactive Board**: Click-based piece selection and move execution
- **Legal Moves Highlighting**: See all valid moves for your selected piece
- **Game Status Tracking**: View current turn, game status, and move history
- **Computer AI**: Simple minimax algorithm for computer moves
- **Responsive Design**: Works on desktop and mobile devices

## Requirements

- Python 3.8+
- FastAPI
- Uvicorn
- python-chess
- Pydantic

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Game

1. Start the FastAPI server:
   ```bash
   python main.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:8000
   ```

3. The game will automatically start with you as White.

## How to Play

1. **Select a Piece**: Click on one of your pieces (white pieces at the bottom)
2. **View Legal Moves**: Valid destination squares will be highlighted in green
3. **Move the Piece**: Click on a highlighted square to move your piece
4. **Computer Moves**: The computer will automatically make its move
5. **Game Over**: The game ends when there's a checkmate, stalemate, or insufficient material

## Game Controls

- **New Game**: Start a fresh game
- **Clear Selection**: Deselect your currently selected piece

## API Endpoints

- `GET /` - Serve the main game page
- `GET /api/game` - Get current game state
- `POST /api/game/new` - Start a new game
- `POST /api/game/move` - Make a move

## Project Structure

```
chess-game/
├── main.py              # FastAPI backend
├── requirements.txt     # Python dependencies
├── static/
│   └── index.html      # Web frontend
└── README.md           # This file
```

## Notes

- You (White) always go first
- The computer (Black) uses a minimax algorithm with depth-2 lookahead
- Legal moves are validated using the python-chess library
- The board uses FEN notation internally

## Troubleshooting

**Port already in use**: Change the port in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8001)
```

**ModuleNotFoundError**: Make sure all dependencies are installed with `pip install -r requirements.txt`
