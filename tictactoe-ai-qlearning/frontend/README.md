# Frontend

Cyberpunk-styled web client for the Tic-Tac-Toe AI.

## Configuration

By default, the frontend talks to the backend at `http://127.0.0.1:5000`.
To point it to another URL, expose `window.API_BASE` **before** loading `js/script.js`:

```html
<script>window.API_BASE = 'https://my-backend.example.com';</script>
<script src="js/script.js"></script>
```

## Running locally

```bash
python serve.py            # http://localhost:8000
python serve.py --port 8080
```

…or just open `index.html` directly in your browser (CORS is enabled on the backend).

## File overview

| File | Purpose |
|---|---|
| `index.html` | Main page |
| `css/style.css` | Cyberpunk theme, glitch animations, glass-morphism |
| `js/script.js` | Game state machine + REST client |
| `js/particles-config.js` | Particle.js background configuration |
| `assets/sounds/*.mp3` | Move / win / draw / hover sound effects |
