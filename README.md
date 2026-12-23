# AI Chess Game Assignment

A browser-based chess game: human plays White and the computer plays Black.
The computer uses **Minimax**, **Alpha-Beta Pruning**, and a simple material/centralization
evaluation function. `python-chess` handles legal chess moves and game rules.

## Run locally

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. In the terminal, run:

```bash
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies and start the app:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy free on Streamlit Community Cloud

1. Create a GitHub account (if you do not already have one).
2. Create a new **public** repository, for example `ai-chess-assignment`.
3. Upload `app.py`, `requirements.txt`, and `README.md` to the repository root.
4. Visit https://share.streamlit.io/ and sign in with GitHub.
5. Choose **Create app**, select your repository, branch `main`, and main file `app.py`.
6. Select **Deploy**. Wait for the build to finish.
7. Open the generated `https://....streamlit.app` address and test a game.
8. Send that live URL to your teacher.

## How the AI works

- **Minimax:** explores possible moves and assumes both sides choose moves that benefit themselves.
- **Evaluation function:** scores a board using piece values and a small central-square bonus.
- **Alpha-Beta Pruning:** skips branches that cannot improve the current decision.
- The AI is a teaching-level opponent, not a grandmaster-strength chess engine.

## Controls

- Click **Select** under one of your White pieces, then click **Select** under a destination square.
- Click **Computer move** when it is Black's turn.
- Pawns reaching the last rank are promoted to a queen automatically.
- Change AI search depth in the sidebar.
