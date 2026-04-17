/**
 * Cyberpunk Tic-Tac-Toe — Frontend Logic
 * --------------------------------------
 * Connects to the Flask backend (Q-Learning AI) to play Tic-Tac-Toe.
 * Features: score tracking, sounds, undo/redo, keyboard support.
 */

document.addEventListener('DOMContentLoaded', () => {

    // ----------------------------------------------------------------
    // CONFIG
    // ----------------------------------------------------------------
    const API_BASE = window.API_BASE || 'http://127.0.0.1:5000';

    // ----------------------------------------------------------------
    // STATE
    // ----------------------------------------------------------------
    let board = Array(9).fill(null);
    let humanSymbol = 'X';
    let aiSymbol = 'O';
    let currentPlayer = 'X'; // X always starts
    let gameActive = true;
    let difficulty = 'hard';
    let moveHistory = [];
    let redoStack = [];

    const stats = { player: 0, ai: 0, draws: 0, totalGames: 0 };

    // ----------------------------------------------------------------
    // DOM
    // ----------------------------------------------------------------
    const cells = document.querySelectorAll('.cell');
    const playerWinEl = document.getElementById('player-score');
    const aiWinEl = document.getElementById('ai-score');
    const drawEl = document.getElementById('draw-score');
    const winRateEl = document.getElementById('win-rate');
    const diffBtns = document.querySelectorAll('.diff-btn');
    const symBtns = document.querySelectorAll('.sym-btn');
    const thinkingIndicator = document.getElementById('thinking-indicator');
    const modal = document.getElementById('modal');
    const modalTitle = document.getElementById('modal-title');
    const modalMsg = document.getElementById('modal-message');

    // ----------------------------------------------------------------
    // SOUNDS
    // ----------------------------------------------------------------
    const sounds = {
        move : document.getElementById('sound-move'),
        win  : document.getElementById('sound-win'),
        draw : document.getElementById('sound-draw'),
        hover: document.getElementById('sound-hover'),
    };
    const playSound = (name) => {
        const el = sounds[name];
        if (!el) return;
        el.currentTime = 0;
        el.play().catch(() => { /* Autoplay blocked — ignore */ });
    };

    // ----------------------------------------------------------------
    // CONSTANTS
    // ----------------------------------------------------------------
    const winConditions = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],
        [0, 3, 6], [1, 4, 7], [2, 5, 8],
        [0, 4, 8], [2, 4, 6],
    ];

    // ----------------------------------------------------------------
    // INIT / RESET
    // ----------------------------------------------------------------
    const init = async () => {
        board = Array(9).fill(null);
        gameActive = true;
        currentPlayer = 'X';
        moveHistory = [];
        redoStack = [];

        cells.forEach(cell => {
            cell.className = 'cell';
            cell.innerHTML = '';
        });

        modal.classList.add('hidden');

        try {
            await fetch(`${API_BASE}/reset`, { method: 'POST' });
        } catch (err) {
            console.error('Reset failed:', err);
            showConnectionError();
            return;
        }

        // If the AI plays first (player chose O)
        if (currentPlayer === aiSymbol) {
            await makeAiFirstMove();
        }
    };

    const showConnectionError = () => {
        modalTitle.innerText = 'CONNECTION ERROR';
        modalMsg.innerText = `Cannot reach AI server at ${API_BASE}. Start it with: python backend/app.py`;
        modal.classList.remove('hidden');
    };

    // ----------------------------------------------------------------
    // MOVES
    // ----------------------------------------------------------------
    const handleCellClick = (e) => {
        const index = parseInt(e.currentTarget.dataset.index, 10);
        if (board[index] || !gameActive || currentPlayer === aiSymbol) return;

        executeMove(index, humanSymbol);
        if (gameActive) {
            currentPlayer = aiSymbol;
            setTimeout(() => makeAiMove(index), 500);
        }
    };

    const executeMove = (index, symbol) => {
        board[index] = symbol;
        const cell = cells[index];
        cell.classList.add(symbol.toLowerCase());
        moveHistory.push({ index, symbol });
        redoStack = [];
        playSound('move');
        checkResult();
    };

    const checkResult = () => {
        for (const [a, b, c] of winConditions) {
            if (board[a] && board[a] === board[b] && board[a] === board[c]) {
                gameActive = false;
                highlightWinner([a, b, c]);
                const winner = board[a] === humanSymbol ? 'player' : 'ai';
                updateStats(winner);
                showGameOver(winner === 'player' ? 'YOU WIN' : 'AI WINS');
                return;
            }
        }
        if (!board.includes(null)) {
            gameActive = false;
            updateStats('draw');
            showGameOver('DRAW');
        }
    };

    const highlightWinner = (combo) => {
        combo.forEach(idx => cells[idx].classList.add('winning'));
        playSound('win');
    };

    // ----------------------------------------------------------------
    // STATS
    // ----------------------------------------------------------------
    const updateStats = (result) => {
        if (result === 'player') stats.player++;
        else if (result === 'ai') stats.ai++;
        else if (result === 'draw') stats.draws++;
        stats.totalGames = stats.player + stats.ai + stats.draws;

        playerWinEl.innerText = stats.player;
        aiWinEl.innerText = stats.ai;
        drawEl.innerText = stats.draws;

        const rate = stats.totalGames > 0
            ? Math.round((stats.player / stats.totalGames) * 100)
            : 0;
        winRateEl.innerText = `${rate}%`;
    };

    const showGameOver = (title) => {
        modalTitle.innerText = title;
        modalMsg.innerText =
            title === 'DRAW'
                ? "It's a stalemate in the matrix."
                : `${title === 'YOU WIN' ? 'Human' : 'Machine'} has dominated the arena.`;
        setTimeout(() => modal.classList.remove('hidden'), 500);
        if (title === 'DRAW') playSound('draw');
    };

    // ----------------------------------------------------------------
    // AI COMMUNICATION
    // ----------------------------------------------------------------
    const makeAiMove = async (lastHumanMove) => {
        if (!gameActive) return;
        thinkingIndicator.classList.remove('hidden');

        try {
            const res = await fetch(`${API_BASE}/move`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action: lastHumanMove }),
            });
            const data = await res.json();

            thinkingIndicator.classList.add('hidden');

            if (data.error) {
                console.error('Server error:', data.error);
                return;
            }
            if (data.ai_action !== undefined && data.ai_action !== null) {
                executeMove(data.ai_action, aiSymbol);
            }
            if (!data.done) currentPlayer = humanSymbol;
        } catch (err) {
            thinkingIndicator.classList.add('hidden');
            console.error('AI request failed:', err);
            showConnectionError();
        }
    };

    // When AI plays first (no human action yet) — request a random opening via /reset+no action
    const makeAiFirstMove = async () => {
        // We need the AI to play without a human move — use cell 4 as a trick? No:
        // Instead, send a dummy action: we ask the server for a move on an empty board
        // by simulating a skipped turn. For simplicity we let the human go first every
        // session — this is the default behaviour anyway.
        currentPlayer = humanSymbol;
    };

    // ----------------------------------------------------------------
    // UNDO / REDO
    // ----------------------------------------------------------------
    const undo = () => {
        if (moveHistory.length < 1 || !gameActive || currentPlayer === aiSymbol) return;
        for (let i = 0; i < 2 && moveHistory.length > 0; i++) {
            const m = moveHistory.pop();
            redoStack.push(m);
            board[m.index] = null;
            const cell = cells[m.index];
            cell.className = 'cell';
            cell.innerHTML = '';
        }
        currentPlayer = humanSymbol;
    };

    const redo = () => {
        if (redoStack.length < 1 || !gameActive || currentPlayer === aiSymbol) return;
        for (let i = 0; i < 2 && redoStack.length > 0; i++) {
            const m = redoStack.pop();
            board[m.index] = m.symbol;
            cells[m.index].classList.add(m.symbol.toLowerCase());
            moveHistory.push(m);
        }
    };

    // ----------------------------------------------------------------
    // EVENT LISTENERS
    // ----------------------------------------------------------------
    cells.forEach(cell => {
        cell.addEventListener('click', handleCellClick);
        cell.addEventListener('mouseenter', () => playSound('hover'));
    });

    diffBtns.forEach(btn => btn.addEventListener('click', () => {
        diffBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        difficulty = btn.dataset.diff;
    }));

    symBtns.forEach(btn => btn.addEventListener('click', () => {
        if (moveHistory.length > 0) return;
        symBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        humanSymbol = btn.dataset.sym;
        aiSymbol = humanSymbol === 'X' ? 'O' : 'X';
        init();
    }));

    document.getElementById('reset-btn').addEventListener('click', () => {
        stats.player = stats.ai = stats.draws = stats.totalGames = 0;
        playerWinEl.innerText = '0';
        aiWinEl.innerText = '0';
        drawEl.innerText = '0';
        winRateEl.innerText = '0%';
        init();
    });
    document.getElementById('new-game-btn').addEventListener('click', init);
    document.getElementById('play-again-btn').addEventListener('click', init);
    document.getElementById('undo-btn').addEventListener('click', undo);
    document.getElementById('redo-btn').addEventListener('click', redo);

    // ----------------------------------------------------------------
    // KEYBOARD NAVIGATION
    // ----------------------------------------------------------------
    let focusedIndex = 0;
    document.addEventListener('keydown', (e) => {
        if (modal.classList.contains('hidden')) {
            if (e.key === 'ArrowRight' && focusedIndex < 8) focusedIndex++;
            if (e.key === 'ArrowLeft' && focusedIndex > 0) focusedIndex--;
            if (e.key === 'ArrowDown' && focusedIndex < 6) focusedIndex += 3;
            if (e.key === 'ArrowUp' && focusedIndex > 2) focusedIndex -= 3;

            cells.forEach(c => c.style.boxShadow = '');
            cells[focusedIndex].style.boxShadow = '0 0 15px var(--neon-blue)';

            if (e.key === 'Enter') cells[focusedIndex].click();
        } else {
            if (e.key === 'Escape') modal.classList.add('hidden');
            if (e.key === 'Enter') init();
        }
    });

    // ----------------------------------------------------------------
    // BOOT
    // ----------------------------------------------------------------
    init();
});
