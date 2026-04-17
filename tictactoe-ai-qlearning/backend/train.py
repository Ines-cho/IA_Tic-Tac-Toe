"""
Training script for the Q-Learning agent.

Usage:
    python backend/train.py                  # Default: 50 000 episodes
    python backend/train.py --episodes 100000
    python backend/train.py --episodes 20000 --no-plot
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm

from src.game import TicTacToeEnvironment
from src.qlearning_agent import QLearningAgent, RandomAgent


BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
DOCS_DIR = BASE_DIR / "docs"
MODELS_DIR.mkdir(exist_ok=True)
DOCS_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------------------------
# Play a single game between two agents
# ---------------------------------------------------------------------
def play_game(agent1, agent2, env: TicTacToeEnvironment, training: bool = True):
    """Play one game. agent1 = X (player 1), agent2 = O (player -1)."""
    state = env.reset()
    done = False

    while not done:
        current_player = env.board.current_player
        current_agent = agent1 if current_player == 1 else agent2

        valid_actions = env.get_available_actions_flat()
        action = current_agent.choose_action(
            state.flatten(), valid_actions, training=training,
        )
        if action is None:
            break

        current_agent.record_move(state.flatten(), action)
        state, _, done, _ = env.step_flat(action)

    winner = env.get_winner()

    if training:
        if winner == 1:
            agent1.learn(1);  agent2.learn(-1)
        elif winner == -1:
            agent1.learn(-1); agent2.learn(1)
        else:
            agent1.learn(0);  agent2.learn(0)

    return 0 if winner is None else winner


# ---------------------------------------------------------------------
# Training loop
# ---------------------------------------------------------------------
def train_agent(episodes: int = 50000,
                save_file: str = None,
                plot_progress: bool = True):
    """Train two Q-Learning agents via self-play."""
    save_file = save_file or str(MODELS_DIR / "trained_agent.pkl")

    print("=" * 60)
    print("🧠  Starting Q-Learning Training")
    print("=" * 60)
    print(f"Episodes       : {episodes}")
    print(f"Save location  : {save_file}")
    print("-" * 60)

    env = TicTacToeEnvironment()
    agent1 = QLearningAgent(player=1,  epsilon=0.3)
    agent2 = QLearningAgent(player=-1, epsilon=0.3)

    wins = {1: 0, -1: 0, 0: 0}
    win_rate_history, draw_rate_history = [], []
    checkpoint_interval = max(1, episodes // 20)

    for episode in tqdm(range(episodes), desc="Training", ncols=80):
        # Decay exploration every 10k episodes
        if episode > 0 and episode % 10000 == 0:
            agent1.epsilon = max(0.05, agent1.epsilon * 0.95)
            agent2.epsilon = max(0.05, agent2.epsilon * 0.95)

        winner = play_game(agent1, agent2, env, training=True)
        wins[winner] += 1

        if (episode + 1) % checkpoint_interval == 0:
            total = episode + 1
            win_rate_history.append((wins[1] + wins[-1]) / total)
            draw_rate_history.append(wins[0] / total)

    # -------- Final stats --------
    print("\n" + "=" * 60)
    print("✅ Training Complete!")
    print("=" * 60)
    print(f"Total games     : {episodes}")
    print(f"X (agent1) wins : {wins[1]}")
    print(f"O (agent2) wins : {wins[-1]}")
    print(f"Draws           : {wins[0]}")
    print(f"States learned  : {len(agent1.q_table)}")

    agent1.save(save_file)
    print(f"\n💾 Model saved to: {save_file}")

    # -------- Plot --------
    if plot_progress and win_rate_history:
        plt.figure(figsize=(10, 5))
        plt.plot(win_rate_history, label="Win Rate", linewidth=2)
        plt.plot(draw_rate_history, label="Draw Rate", linewidth=2)
        plt.xlabel("Checkpoint")
        plt.ylabel("Rate")
        plt.title("Q-Learning Training Progress")
        plt.legend()
        plt.grid(alpha=0.3)
        out_path = DOCS_DIR / "training_progress.png"
        plt.savefig(out_path, dpi=100, bbox_inches="tight")
        print(f"📊 Progress plot saved to: {out_path}")

    return agent1


# ---------------------------------------------------------------------
# Evaluation against a random opponent
# ---------------------------------------------------------------------
def test_agent(agent_file: str = None, games: int = 1000):
    """Evaluate a trained agent against a random player."""
    agent_file = agent_file or str(MODELS_DIR / "trained_agent.pkl")
    print(f"\n🧪 Testing agent from {agent_file} over {games} games...")

    env = TicTacToeEnvironment()
    agent = QLearningAgent(player=1)
    agent.load(agent_file)
    random_agent = RandomAgent()

    wins = {1: 0, -1: 0, 0: 0}
    for _ in tqdm(range(games), desc="Testing", ncols=80):
        wins[play_game(agent, random_agent, env, training=False)] += 1

    print("\n" + "=" * 60)
    print("📈 Test Results vs Random Opponent")
    print("=" * 60)
    print(f"Agent wins  : {wins[1]} ({wins[1] / games * 100:.1f}%)")
    print(f"Random wins : {wins[-1]} ({wins[-1] / games * 100:.1f}%)")
    print(f"Draws       : {wins[0]} ({wins[0] / games * 100:.1f}%)")


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------
def parse_args():
    p = argparse.ArgumentParser(description="Train the Q-Learning Tic-Tac-Toe agent")
    p.add_argument("--episodes", type=int, default=50000,
                   help="Number of training episodes (default: 50000)")
    p.add_argument("--output", type=str, default=None,
                   help="Output path for the trained model")
    p.add_argument("--no-plot", action="store_true",
                   help="Disable the training-progress plot")
    p.add_argument("--test-games", type=int, default=1000,
                   help="Number of evaluation games (default: 1000)")
    p.add_argument("--skip-test", action="store_true",
                   help="Skip evaluation after training")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train_agent(
        episodes=args.episodes,
        save_file=args.output,
        plot_progress=not args.no_plot,
    )
    if not args.skip_test:
        test_agent(agent_file=args.output, games=args.test_games)
