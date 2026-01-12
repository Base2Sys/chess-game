from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import chess
import chess.engine
from pydantic import BaseModel
from typing import Optional
import os
import asyncio

app = FastAPI()

# Game state
class GameState:
    def __init__(self):
        self.board = chess.Board()
        self.engine = None
        self.game_over = False
        self.result = None
        
    def reset(self):
        self.board = chess.Board()
        self.game_over = False
        self.result = None

game = GameState()

# Request models
class MoveRequest(BaseModel):
    from_square: str
    to_square: str
    promotion: Optional[str] = None

class GameResponse(BaseModel):
    board: str
    turn: str
    legal_moves: list
    game_over: bool
    result: Optional[str]
    message: str

@app.on_event("startup")
async def startup_event():
    """Initialize the chess engine"""
    global game
    game = GameState()

@app.get("/")
async def get_root():
    """Serve the main HTML page"""
    return FileResponse("static/index.html")

@app.get("/api/game")
async def get_game_state():
    """Get the current game state"""
    legal_moves = [str(move) for move in game.board.legal_moves]
    
    return GameResponse(
        board=game.board.fen(),
        turn="white" if game.board.turn else "black",
        legal_moves=legal_moves,
        game_over=game.board.is_game_over(),
        result=get_game_result(),
        message="Game in progress"
    )

@app.post("/api/game/new")
async def new_game():
    """Start a new game"""
    game.reset()
    return {
        "message": "New game started. You are White.",
        "board": game.board.fen(),
        "turn": "white"
    }

@app.post("/api/game/move")
async def make_move(move_request: MoveRequest):
    """Make a move in the game"""
    try:
        # Parse the move
        from_square = chess.parse_square(move_request.from_square)
        to_square = chess.parse_square(move_request.to_square)
        
        # Handle promotion
        promotion = None
        if move_request.promotion:
            promotion_map = {'q': chess.QUEEN, 'r': chess.ROOK, 'b': chess.BISHOP, 'n': chess.KNIGHT}
            promotion = promotion_map.get(move_request.promotion.lower())
        
        move = chess.Move(from_square, to_square, promotion=promotion)
        
        # Validate move
        if move not in game.board.legal_moves:
            raise HTTPException(status_code=400, detail="Illegal move")
        
        # Make the player's move
        game.board.push(move)
        
        # Check if game is over
        if game.board.is_game_over():
            return GameResponse(
                board=game.board.fen(),
                turn="white" if game.board.turn else "black",
                legal_moves=[],
                game_over=True,
                result=get_game_result(),
                message="Game over!"
            )
        
        # Make computer's move
        computer_move = get_computer_move()
        if computer_move:
            game.board.push(computer_move)
        
        # Check if game is over after computer's move
        if game.board.is_game_over():
            return GameResponse(
                board=game.board.fen(),
                turn="white" if game.board.turn else "black",
                legal_moves=[],
                game_over=True,
                result=get_game_result(),
                message="Game over!"
            )
        
        legal_moves = [str(move) for move in game.board.legal_moves]
        
        return GameResponse(
            board=game.board.fen(),
            turn="white" if game.board.turn else "black",
            legal_moves=legal_moves,
            game_over=False,
            result=None,
            message="Computer has moved"
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid move: {str(e)}")

def get_computer_move():
    """Get the best move for the computer using a simple algorithm"""
    if game.board.is_game_over():
        return None
    
    # Use a simple minimax algorithm with depth limit for speed
    best_move = find_best_move(game.board, depth=2)
    return best_move

def find_best_move(board, depth):
    """Simple minimax algorithm"""
    if depth == 0 or board.is_game_over():
        return None
    
    best_move = None
    best_score = float('-inf')
    
    for move in list(board.legal_moves)[:20]:  # Limit to first 20 moves for speed
        board.push(move)
        score = -minimax(board, depth - 1)
        board.pop()
        
        if score > best_score:
            best_score = score
            best_move = move
    
    return best_move

def minimax(board, depth):
    """Minimax evaluation"""
    if depth == 0 or board.is_game_over():
        return evaluate_board(board)
    
    best_score = float('-inf')
    for move in list(board.legal_moves)[:10]:
        board.push(move)
        score = -minimax(board, depth - 1)
        board.pop()
        best_score = max(best_score, score)
    
    return best_score

def evaluate_board(board):
    """Evaluate the board position"""
    piece_values = {
        chess.PAWN: 1,
        chess.KNIGHT: 3,
        chess.BISHOP: 3,
        chess.ROOK: 5,
        chess.QUEEN: 9,
        chess.KING: 0
    }
    
    score = 0
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            value = piece_values[piece.piece_type]
            score += value if piece.color == chess.BLACK else -value
    
    return score

def get_game_result():
    """Get the game result"""
    if not game.board.is_game_over():
        return None
    
    if game.board.is_checkmate():
        if game.board.turn:
            return "Black wins by checkmate"
        else:
            return "White wins by checkmate"
    elif game.board.is_stalemate():
        return "Draw by stalemate"
    elif game.board.is_insufficient_material():
        return "Draw by insufficient material"
    elif game.board.is_seventyfive_moves():
        return "Draw by 75-move rule"
    elif game.board.is_fivefold_repetition():
        return "Draw by fivefold repetition"
    else:
        return "Game over"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
