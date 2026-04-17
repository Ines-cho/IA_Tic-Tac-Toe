"""
Tiny static file server for the frontend.

Run with:
    python frontend/serve.py            # Serves on http://localhost:8000
    python frontend/serve.py --port 8080
"""
import argparse
import http.server
import socketserver
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Serve the Tic-Tac-Toe frontend")
    parser.add_argument("--port", type=int, default=8000, help="Port (default: 8000)")
    parser.add_argument("--host", type=str, default="localhost", help="Host (default: localhost)")
    args = parser.parse_args()

    # Serve from the directory that contains this script
    web_dir = Path(__file__).resolve().parent
    handler = lambda *a, **kw: http.server.SimpleHTTPRequestHandler(
        *a, directory=str(web_dir), **kw
    )

    with socketserver.TCPServer((args.host, args.port), handler) as httpd:
        print(f"🌐 Frontend available at: http://{args.host}:{args.port}")
        print("   Press Ctrl+C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n👋 Server stopped.")


if __name__ == "__main__":
    main()
