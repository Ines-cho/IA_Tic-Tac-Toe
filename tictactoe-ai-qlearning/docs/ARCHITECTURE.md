# Architecture Overview

## High-Level Diagram

```
┌────────────────────┐       HTTP/JSON       ┌────────────────────┐
│                    │  ◄─────────────────►  │                    │
│   Frontend (Web)   │                       │  Flask REST API    │
│   - index.html     │      /reset /move     │   - app.py         │
│   - script.js      │      /stats  /health  │                    │
│   - style.css      │                       │                    │
│                    │                       └─────────┬──────────┘
└────────────────────┘                                 │
                                                       ▼
                                         ┌────────────────────────┐
                                         │  Q-Learning Agent      │
                                         │  (qlearning_agent.py)  │
                                         │  - Q-table (pickle)    │
                                         │  - ε-greedy policy     │
                                         └───────────┬────────────┘
                                                     │
                                                     ▼
                                         ┌────────────────────────┐
                                         │  Game Environment      │
                                         │  (game.py)             │
                                         │  - Board (board.py)    │
                                         │  - Rules (rules.py)    │
                                         └────────────────────────┘
```

## Data Flow

1. **User clicks a cell** → `script.js` calls `POST /move { action: <idx> }`
2. **Backend** applies the human move on the environment.
3. If the game is not over, the **Q-Learning agent** picks its best action from the Q-table.
4. The backend returns the new board, the AI's action and whether the game is over.
5. **Frontend** updates the UI, plays sounds, and increments the score if necessary.

## Module Responsibilities

| File | Role |
|---|---|
| `board.py` | Pure board representation, move validation |
| `rules.py` | Win / draw detection logic (no state) |
| `game.py` | Gym-like environment wrapper (`reset`, `step`, `get_state`, …) |
| `qlearning_agent.py` | Q-Learning algorithm + `RandomAgent` baseline |
| `app.py` | Flask REST API — stateless between requests except for the env instance |
| `train.py` | Self-play training loop + evaluation CLI |
| `script.js` | UI state machine + API client |
| `style.css` | Cyberpunk theme |

## Q-Learning Algorithm Details

### State Representation
- 3×3 grid flattened to a 9-element vector.
- Values: `1` = X, `-1` = O, `0` = empty.
- State key = `numpy.tobytes()` (fast, hashable, unique).

### Action Space
- Integer 0-8 (flat index). Row = `idx // 3`, Col = `idx % 3`.

### Update Rule
At the end of each episode, we propagate the reward backward:

```
target = reward
for (state, action) in reversed(history):
    Q(state, action) += α · (target − Q(state, action))
    target = γ · Q(state, action)
```

This is equivalent to a full-episode Monte-Carlo update with a learning rate.

### Exploration
ε starts at **0.3** and decays by 5% every 10 000 episodes, floor at **0.05**.

## Scaling Considerations

The current implementation uses a **tabular** Q-table, which scales to ~20 000 reachable Tic-Tac-Toe states (≈5 500 after symmetry reduction). For larger board sizes or more complex games, consider migrating to:

- **DQN** (Deep Q-Network) with PyTorch
- **AlphaZero-style MCTS + neural-net**
- **Actor-Critic** methods (PPO, A2C)
