"""
Flask REST API for Tic-Tac-Toe with Q-Learning AI.

Endpoints:
    GET  /                -> Health check
    GET  /health          -> Detailed server status
    POST /reset           -> Reset the game environment
    POST /move            -> Submit a human move and get AI response
    GET  /stats           -> Get AI agent statistics

Run with:
    python backend/app.py
"""
import os
import logging
from pathlib import Path

from flask import Flask, request, jsonify
from flask_cors import CORS

from src.game import TicTacToeEnvironment
from src.qlearning_agent import QLearningAgent


# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "trained_agent.pkl"

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", 5000))
DEBUG = os.environ.get("DEBUG", "False").lower() == "true"

# ---------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------
# Flask App
# ---------------------------------------------------------------------
app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from the frontend

# Initialize environment and AI agent
env = TicTacToeEnvironment()
agent = QLearningAgent(player=-1)

if MODEL_PATH.exists():
    agent.load(str(MODEL_PATH))
    logger.info(f"✅ Trained model loaded from {MODEL_PATH}")
    logger.info(f"   States learned: {len(agent.q_table)}")
else:
    logger.warning(f"⚠️  No trained model found at {MODEL_PATH}. "
                   f"The agent will play randomly. Run 'python backend/train.py' first.")


# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------
@app.route("/", methods=["GET"])
def home():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "message": "✅ Tic-Tac-Toe AI Server is running!",
        "version": "1.0.0",
    })


@app.route("/health", methods=["GET"])
def health():
    """Detailed health / status endpoint."""
    return jsonify({
        "status": "healthy",
        "model_loaded": MODEL_PATH.exists(),
        "states_learned": len(agent.q_table),
        "agent_stats": agent.get_stats(),
    })


@app.route("/reset", methods=["POST"])
def reset():
    """Reset the game board for a new match."""
    state = env.reset()
    logger.info("Game reset.")
    return jsonify({
        "board": state.flatten().tolist(),
        "current_player": env.board.current_player,
        "message": "New game started",
    })


@app.route("/move", methods=["POST"])
def move():
    """
    Process a human move and respond with the AI's move.

    Request body:
        { "action": <int 0-8> }

    Response:
        {
            "board": [...],        # Board state as flat list of 9 ints
            "ai_action": <int>,    # The AI's chosen cell (if played)
            "done": <bool>,        # True if game is over
            "winner": <int|null>   # 1 (X), -1 (O), or null (draw / ongoing)
        }
    """
    try:
        data = request.get_json(silent=True) or {}
        if "action" not in data:
            return jsonify({"error": "Missing 'action' field"}), 400

        human_action = int(data["action"])
        if not (0 <= human_action <= 8):
            return jsonify({"error": "Action must be between 0 and 8"}), 400

        # ---- Human move ----
        if human_action not in env.get_available_actions_flat():
            return jsonify({"error": "Invalid move: cell is already taken"}), 400

        state, _, done, _ = env.step_flat(human_action)

        if done:
            return jsonify({
                "done": True,
                "winner": env.get_winner(),
                "board": state.flatten().tolist(),
            })

        # ---- AI move ----
        valid_actions = env.get_available_actions_flat()
        if not valid_actions:
            return jsonify({
                "done": True,
                "winner": env.get_winner(),
                "board": state.flatten().tolist(),
            })

        ai_action = agent.choose_action(
            state.flatten(),
            valid_actions,
            training=False,
        )
        state, _, done, _ = env.step_flat(ai_action)

        return jsonify({
            "ai_action": ai_action,
            "done": done,
            "winner": env.get_winner(),
            "board": state.flatten().tolist(),
        })

    except Exception as e:
        logger.exception("Error processing move")
        return jsonify({"error": str(e)}), 500


@app.route("/stats", methods=["GET"])
def stats():
    """Return statistics about the AI agent."""
    return jsonify(agent.get_stats())


# ---------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------
if __name__ == "__main__":
    logger.info(f"🚀 Starting server at http://{HOST}:{PORT}")
    app.run(host=HOST, port=PORT, debug=DEBUG)
