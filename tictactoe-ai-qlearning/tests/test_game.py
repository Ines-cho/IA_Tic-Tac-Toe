"""
Unit tests for the Tic-Tac-Toe environment and Q-Learning agent.

Run with:
    python -m pytest tests/ -v
"""
import sys
from pathlib import Path

# Make `backend/src/` importable
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "backend"))

import numpy as np
import pytest

from src.board import Board
from src.rules import RulesChecker
from src.game import TicTacToeEnvironment
from src.qlearning_agent import QLearningAgent, RandomAgent


# ---------------------------------------------------------------------
# Board
# ---------------------------------------------------------------------
class TestBoard:
    def test_initial_state_is_empty(self):
        b = Board()
        assert np.all(b.grid == 0)
        assert b.current_player == 1

    def test_make_move(self):
        b = Board()
        assert b.make_move(0, 0) is True
        assert b.grid[0, 0] == 1
        assert b.current_player == -1

    def test_invalid_move_on_occupied_cell(self):
        b = Board()
        b.make_move(0, 0)
        assert b.make_move(0, 0) is False

    def test_invalid_move_out_of_bounds(self):
        b = Board()
        assert b.is_valid_action(-1, 0) is False
        assert b.is_valid_action(3, 0) is False

    def test_reset(self):
        b = Board()
        b.make_move(0, 0)
        b.reset()
        assert np.all(b.grid == 0)
        assert b.current_player == 1

    def test_available_actions(self):
        b = Board()
        assert len(b.get_available_actions()) == 9
        b.make_move(1, 1)
        assert len(b.get_available_actions()) == 8


# ---------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------
class TestRules:
    def test_row_win(self):
        grid = np.array([[1, 1, 1], [0, 0, 0], [0, 0, 0]])
        assert RulesChecker.check_winner(grid) == 1

    def test_column_win(self):
        grid = np.array([[-1, 0, 0], [-1, 0, 0], [-1, 0, 0]])
        assert RulesChecker.check_winner(grid) == -1

    def test_diagonal_win(self):
        grid = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        assert RulesChecker.check_winner(grid) == 1

    def test_anti_diagonal_win(self):
        grid = np.array([[0, 0, -1], [0, -1, 0], [-1, 0, 0]])
        assert RulesChecker.check_winner(grid) == -1

    def test_no_winner(self):
        grid = np.array([[1, -1, 0], [0, 1, 0], [0, 0, -1]])
        assert RulesChecker.check_winner(grid) is None

    def test_draw_detection(self):
        grid = np.array([[1, -1, 1], [-1, -1, 1], [1, 1, -1]])
        assert RulesChecker.is_draw(grid) is True

    def test_not_draw_when_ongoing(self):
        grid = np.array([[1, -1, 0], [0, 0, 0], [0, 0, 0]])
        assert RulesChecker.is_draw(grid) is False


# ---------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------
class TestEnvironment:
    def test_reset_returns_empty_state(self):
        env = TicTacToeEnvironment()
        state = env.reset()
        assert state.shape == (3, 3)
        assert np.all(state == 0)

    def test_step_flat(self):
        env = TicTacToeEnvironment()
        env.reset()
        state, reward, done, info = env.step_flat(0)
        assert state[0, 0] == 1
        assert done is False

    def test_step_flat_invalid(self):
        env = TicTacToeEnvironment()
        env.reset()
        env.step_flat(0)
        _, reward, done, info = env.step_flat(0)
        assert info.get("error") == "invalid_move"

    def test_available_actions_flat(self):
        env = TicTacToeEnvironment()
        env.reset()
        assert env.get_available_actions_flat() == list(range(9))

    def test_complete_game(self):
        """Play a full winning game for X."""
        env = TicTacToeEnvironment()
        env.reset()
        # X: 0, O: 3, X: 1, O: 4, X: 2 -> X wins (top row)
        for action in [0, 3, 1, 4, 2]:
            _, _, done, _ = env.step_flat(action)
        assert done is True
        assert env.get_winner() == 1


# ---------------------------------------------------------------------
# Q-Learning Agent
# ---------------------------------------------------------------------
class TestQLearningAgent:
    def test_agent_creation(self):
        agent = QLearningAgent(player=1)
        assert agent.player == 1
        assert len(agent.q_table) == 0

    def test_agent_chooses_valid_action(self):
        agent = QLearningAgent(player=1)
        state = np.zeros(9)
        valid = list(range(9))
        action = agent.choose_action(state, valid, training=False)
        assert action in valid

    def test_agent_learns(self):
        agent = QLearningAgent(player=1)
        state = np.zeros(9)
        agent.record_move(state, 4)
        agent.learn(1.0)
        key = agent.state_to_key(state)
        assert agent.q_table[key][4] > 0

    def test_random_agent_returns_valid(self):
        agent = RandomAgent()
        assert agent.choose_action(np.zeros(9), [0, 1, 2]) in [0, 1, 2]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
