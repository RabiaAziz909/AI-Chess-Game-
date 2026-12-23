import streamlit as st
import chess
import math

st.set_page_config(page_title="AI Chess Game", page_icon="♟️", layout="centered")

PIECES = {
    "K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙",
    "k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟",
}
VALUES = {
    chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
    chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 20000
}

def evaluate(board: chess.Board) -> int:
    """Positive scores favor White; negative scores favor Black."""
    if board.is_checkmate():
        return -100000 if board.turn == chess.WHITE else 100000
    if board.is_stalemate() or board.is_insufficient_material() or board.can_claim_draw():
        return 0

    score = 0
    for square, piece in board.piece_map().items():
        value = VALUES[piece.piece_type]
        # Small centralization bonus encourages active piece placement.
        file_dist = abs(3.5 - chess.square_file(square))
        rank_dist = abs(3.5 - chess.square_rank(square))
        center_bonus = int(12 - 2 * (file_dist + rank_dist))
        value += center_bonus if piece.piece_type != chess.KING else 0
        score += value if piece.color == chess.WHITE else -value
    return score

def minimax(board: chess.Board, depth: int, alpha: float, beta: float, maximizing: bool):
    if depth == 0 or board.is_game_over(claim_draw=True):
        return evaluate(board), None

    best_move = None
    legal_moves = list(board.legal_moves)

    # Order captures first to make alpha-beta pruning more effective.
    legal_moves.sort(key=lambda m: board.is_capture(m), reverse=True)

    if maximizing:
        best_score = -math.inf
        for move in legal_moves:
            board.push(move)
            score, _ = minimax(board, depth - 1, alpha, beta, False)
            board.pop()
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
        return best_score, best_move
    else:
        best_score = math.inf
        for move in legal_moves:
            board.push(move)
            score, _ = minimax(board, depth - 1, alpha, beta, True)
            board.pop()
            if score < best_score:
                best_score, best_move = score, move
            beta = min(beta, best_score)
            if beta <= alpha:
                break
        return best_score, best_move

def choose_ai_move(board: chess.Board, depth: int):
    # AI plays Black, so it minimizes the White-positive evaluation.
    _, move = minimax(board, depth, -math.inf, math.inf, board.turn == chess.WHITE)
    return move

def board_status(board: chess.Board) -> str:
    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        return f"Checkmate! {winner} wins."
    if board.is_stalemate():
        return "Draw by stalemate."
    if board.is_insufficient_material():
        return "Draw: insufficient material."
    if board.is_check():
        return ("White" if board.turn else "Black") + " is in check."
    if board.is_game_over(claim_draw=True):
        return "The game is a draw."
    return ("White" if board.turn else "Black") + " to move."

def new_game():
    st.session_state.board = chess.Board()
    st.session_state.selected = None
    st.session_state.message = "You are White. Make your move."

if "board" not in st.session_state:
    new_game()

st.title("♟️ AI Chess Game")
st.caption("Human (White) vs Computer (Black) | Minimax with Alpha-Beta Pruning")

with st.sidebar:
    st.header("Game settings")
    depth = st.select_slider("AI search depth", options=[1, 2, 3], value=2)
    st.caption("Higher depth searches further ahead but takes longer.")
    if st.button("↻ Restart game", use_container_width=True):
        new_game()
        st.rerun()
    st.divider()
    st.markdown("**AI concepts used**")
    st.markdown("- Minimax search\n- Alpha-Beta pruning\n- Material evaluation\n- Legal move generation")

board = st.session_state.board
st.subheader(board_status(board))
st.write(st.session_state.message)

# Display board from White's perspective: rank 8 at the top, file a at left.
files = "abcdefgh"
for rank in range(7, -1, -1):
    cols = st.columns(8, gap="small")
    for file_idx, file_name in enumerate(files):
        square = chess.square(file_idx, rank)
        piece = board.piece_at(square)
        symbol = PIECES[piece.symbol()] if piece else "　"
        light = (file_idx + rank) % 2 == 1
        bg = "#f0d9b5" if light else "#b58863"
        if st.session_state.selected == square:
            bg = "#f6e65b"
        elif st.session_state.selected is not None and chess.square(file_idx, rank) in [
            m.to_square for m in board.legal_moves if m.from_square == st.session_state.selected
        ]:
            bg = "#a8c686"
        label = f"{symbol}\n{rank + 1 if file_idx == 0 else ''}"
        with cols[file_idx]:
            st.markdown(
                f'<div style="background:{bg};height:48px;border-radius:5px;'
                f'display:flex;align-items:center;justify-content:center;'
                f'font-size:29px;color:#171717;border:1px solid #555;">{symbol}</div>',
                unsafe_allow_html=True
            )
            if st.button("Select", key=f"square_{square}", help=f"{file_name}{rank+1}", use_container_width=True):
                if board.turn != chess.WHITE:
                    st.session_state.message = "Please wait for the computer's move."
                elif st.session_state.selected is None:
                    if piece and piece.color == chess.WHITE:
                        st.session_state.selected = square
                        st.session_state.message = f"Selected {file_name}{rank+1}. Now select a destination."
                    else:
                        st.session_state.message = "Select one of your White pieces."
                else:
                    move = chess.Move(st.session_state.selected, square)
                    # Promote a pawn to a queen automatically.
                    moving_piece = board.piece_at(st.session_state.selected)
                    if moving_piece and moving_piece.piece_type == chess.PAWN and chess.square_rank(square) == 7:
                        move = chess.Move(st.session_state.selected, square, promotion=chess.QUEEN)
                    if move in board.legal_moves:
                        san = board.san(move)
                        board.push(move)
                        st.session_state.message = f"You played {san}."
                        st.session_state.selected = None
                    elif piece and piece.color == chess.WHITE:
                        st.session_state.selected = square
                        st.session_state.message = f"Selected {file_name}{rank+1}. Choose a legal destination."
                    else:
                        st.session_state.selected = None
                        st.session_state.message = "That is not a legal move. Select a piece again."
                st.rerun()

st.caption("Board coordinates: files a–h run left to right; ranks 8–1 run top to bottom.")
col1, col2 = st.columns(2)
with col1:
    ai_disabled = board.is_game_over(claim_draw=True) or board.turn != chess.BLACK
    if st.button("🤖 Computer move", disabled=ai_disabled, use_container_width=True):
        with st.spinner("AI is thinking..."):
            ai_move = choose_ai_move(board, depth)
        if ai_move:
            ai_san = board.san(ai_move)
            board.push(ai_move)
            st.session_state.message = f"Computer played {ai_san}."
        st.rerun()
with col2:
    if st.button("Clear selection", use_container_width=True):
        st.session_state.selected = None
        st.session_state.message = "Selection cleared."
        st.rerun()

st.divider()
st.subheader("Move history")
if board.move_stack:
    sans = []
    temp = chess.Board()
    for index, move in enumerate(board.move_stack):
        san = temp.san(move)
        if index % 2 == 0:
            sans.append(f"{index // 2 + 1}. {san}")
        else:
            sans[-1] += f"  {san}"
        temp.push(move)
    st.code("\n".join(sans), language="text")
else:
    st.write("No moves played yet.")

if board.is_checkmate():
    st.success(board_status(board))
elif board.is_game_over(claim_draw=True):
    st.info(board_status(board))

st.markdown("---")
st.caption("AI assignment demonstration: Minimax + Alpha-Beta Pruning + evaluation function.")
