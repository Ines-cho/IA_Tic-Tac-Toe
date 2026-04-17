# 🎮 Tic-Tac-Toe AI — Q-Learning Edition

> A cyberpunk-styled Tic-Tac-Toe game powered by a **Reinforcement Learning (Q-Learning)** agent trained via self-play. Modern Flask REST API backend + animated web frontend.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.3%2B-000000.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Tests](https://img.shields.io/badge/tests-pytest-brightgreen.svg)
![Status](https://img.shields.io/badge/status-production--ready-success.svg)

---

## 📖 Overview

This project implements a **complete Tic-Tac-Toe ecosystem**:

- **🧠 Q-Learning Agent** — learns optimal play through 50 000+ episodes of self-play
- **🌐 REST API Backend** — Flask server exposing the trained AI through clean HTTP endpoints
- **✨ Cyberpunk Frontend** — neon-themed HTML/CSS/JS UI with particle effects, sound design and glitch animations
- **🧪 Test Suite** — full pytest coverage for game logic, rules and the agent
- **🚀 CI/CD Ready** — GitHub Actions workflow that runs tests on every push

Perfect as a **portfolio project**, a **learning resource for reinforcement learning**, or a base for more ambitious RL work.

---

## 🖼️ Demo

| Training Progress | Web UI |
|---|---|
| ![Training Progress](docs/training_progress.png) | *Cyberpunk neon board with glitch effects, particle background, and real-time AI move indicator* |

---

## ✨ Features

### 🧠 Artificial Intelligence
- **Tabular Q-Learning** with temporal-difference updates
- **ε-greedy exploration** with automatic decay over time
- **Self-play training** — two agents improve together
- **Pre-trained model included** (`models/trained_agent.pkl`) — play instantly without retraining
- **Benchmark script** vs. random opponent

### 🎨 Frontend
- Cyberpunk / neon aesthetic with glitch text animations
- **Particle.js** animated background
- Sound effects (move, win, draw, hover)
- Difficulty selector, symbol picker (X / O), **Undo / Redo**
- Keyboard navigation (arrow keys + enter)
- Responsive design with glass-morphism UI
- Real-time stats: win rate, scores, draws

### ⚙️ Backend
- Clean Flask REST API with CORS enabled
- Proper error handling and request validation
- JSON responses, health-check endpoint, agent statistics endpoint
- Structured logging

---

## 🏗️ Project Structure

```
tictactoe-ai-qlearning/
│
├── backend/                       # Python backend
│   ├── app.py                     # Flask REST API server
│   ├── train.py                   # Training + evaluation CLI
│   └── src/
│       ├── __init__.py
│       ├── board.py               # Board representation
│       ├── rules.py               # Win / draw detection
│       ├── game.py                # Gym-like environment wrapper
│       └── qlearning_agent.py     # Q-Learning + Random agents
│
├── frontend/                      # Static web frontend
│   ├── index.html
│   ├── serve.py                   # Tiny static file server
│   ├── css/style.css              # Cyberpunk styling
│   ├── js/
│   │   ├── script.js              # Game logic + API client
│   │   └── particles-config.js    # Particle background config
│   └── assets/sounds/             # .mp3 sound effects
│
├── models/
│   └── trained_agent.pkl          # Pre-trained Q-table (50k episodes)
│
├── tests/
│   └── test_game.py               # Pytest suite
│
├── docs/
│   └── training_progress.png      # Training-curve visualisation
│
├── .github/workflows/
│   └── python-tests.yml           # CI — pytest on push/PR
│
├── requirements.txt
├── .gitignore
├── LICENSE                        # MIT
└── README.md                      # ← you are here
```

---

## 🚀 Quick Start

### 1️⃣ Clone & install

```bash
git clone https://github.com/<your-username>/tictactoe-ai-qlearning.git
cd tictactoe-ai-qlearning

python -m venv venv
source venv/bin/activate           # Linux / macOS
# venv\Scripts\activate            # Windows

pip install -r requirements.txt
```

### 2️⃣ Start the AI backend

```bash
cd backend
python app.py
```

Output:
```
[INFO] ✅ Trained model loaded from models/trained_agent.pkl
[INFO]    States learned: 4783
[INFO] 🚀 Starting server at http://127.0.0.1:5000
```

### 3️⃣ Start the frontend

In **a second terminal**:

```bash
cd frontend
python serve.py
```

Output:
```
🌐 Frontend available at: http://localhost:8000
```

Open **<http://localhost:8000>** in your browser — you're now playing against the trained Q-Learning agent! 🎮

> 💡 Alternatively you can just double-click `frontend/index.html` (most browsers will run it locally; CORS is already enabled server-side).

---

## 🧠 Train your own agent

The pre-trained model already plays very well, but you can retrain from scratch:

```bash
cd backend
python train.py                    # 50 000 episodes (default)
python train.py --episodes 100000  # More training
python train.py --no-plot          # Skip the matplotlib plot
python train.py --skip-test        # Skip evaluation phase
```

Training outputs:
- `models/trained_agent.pkl` — the saved Q-table
- `docs/training_progress.png` — training curves

Typical results after 50 000 episodes **vs random opponent over 1000 games**:
| Outcome | Rate |
|---|---|
| Agent wins | **~95%** |
| Draws | ~4% |
| Random wins | <1% |

---

## 🧪 Run tests

```bash
pip install pytest
python -m pytest tests/ -v
```

---

## 🔌 API Reference

Base URL: `http://127.0.0.1:5000`

| Method | Endpoint | Description |
|---|---|---|
| `GET`  | `/`        | Health check |
| `GET`  | `/health`  | Detailed status (model loaded? states learned?) |
| `POST` | `/reset`   | Reset the board for a new game |
| `POST` | `/move`    | Submit a human move, get AI's response |
| `GET`  | `/stats`   | Agent statistics (epsilon, alpha, gamma, states) |

### Example — play a move

```bash
curl -X POST http://127.0.0.1:5000/move \
     -H "Content-Type: application/json" \
     -d '{"action": 4}'
```

Response:
```json
{
  "ai_action": 0,
  "board": [-1, 0, 0, 0, 1, 0, 0, 0, 0],
  "done": false,
  "winner": null
}
```

Board encoding: `1` = X (human), `-1` = O (AI), `0` = empty. Cells are indexed 0-8, left-to-right, top-to-bottom.

---

## 📐 How the AI Works

The agent uses **tabular Q-Learning**, a classic model-free reinforcement-learning algorithm:

$$
Q(s, a) \leftarrow Q(s, a) + \alpha \Big[ r + \gamma \max_{a'} Q(s', a') - Q(s, a) \Big]
$$

Key hyper-parameters (defined in `backend/src/qlearning_agent.py`):

| Parameter | Value | Meaning |
|---|---|---|
| `α` (alpha) | 0.5  | Learning rate |
| `γ` (gamma) | 0.9  | Discount factor |
| `ε` (epsilon) | 0.3 → 0.05 | Exploration (decays over training) |

Rewards: `+1` win, `-1` loss, `0` draw. Q-values propagate backward through each episode with a temporal-difference update, so the agent gradually learns which moves lead to victory.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **AI / RL** | Python 3.10+, NumPy, tabular Q-Learning |
| **Backend** | Flask, Flask-CORS |
| **Frontend** | HTML5, CSS3 (custom cyberpunk theme), Vanilla JS, Particles.js |
| **Visualisation** | Matplotlib |
| **Testing** | Pytest |
| **CI** | GitHub Actions |

---

## 🗺️ Roadmap

- [ ] Deep Q-Network (DQN) variant with PyTorch
- [ ] Difficulty levels (EASY / MEDIUM / HARD) using ε-greedy at inference
- [ ] WebSocket support for real-time multiplayer
- [ ] Docker Compose setup (backend + frontend in one command)
- [ ] Extend to 4×4 / 5×5 boards
- [ ] Online leaderboard

---

## 🤝 Contributing

Contributions are very welcome! Feel free to:

1. Fork the repo
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`git commit -m "feat: add amazing feature"`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

Please run `pytest` before opening a PR 🙏

---

## 📜 License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for more information.

---

## 🙏 Credits

- **Original game logic** — educational project by the *INES* team
- **Cyberpunk UI** — inspired by the retro-futuristic neon aesthetic
- **Q-Learning** — Watkins & Dayan, 1992

---

<div align="center">

**⭐ If you like this project, please give it a star on GitHub!**

Made with 🧠 and ☕

</div>
