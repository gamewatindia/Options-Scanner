"""Options scanner ka local server. Isi folder mein options_scanner.html rakhein, phir chalayein:
    python options_scanner_server.py
Sirf public market data leta hai. Koi API key nahi."""
import http.server, urllib.request, urllib.error, webbrowser
from pathlib import Path

PORT = 8765
PAGE = Path(__file__).with_name("options_scanner.html")
UPSTREAM = {
    "/delta/v2/tickers?": ["https://api.india.delta.exchange/v2/tickers?"],
    "/bybit/v5/market/tickers?": ["https://api.bybit.com/v5/market/tickers?",
                                  "https://api.bytick.com/v5/market/tickers?"],
}

class Handler(http.server.BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/options_scanner.html"):
            return self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        for prefix, targets in UPSTREAM.items():
            if not self.path.startswith(prefix):
                continue
            error = "unknown"
            for base in targets:
                try:
                    req = urllib.request.Request(base + self.path[len(prefix):],
                                                 headers={"User-Agent": "options-scanner"})
                    with urllib.request.urlopen(req, timeout=8) as r:
                        return self.reply(200, r.read())
                except (urllib.error.URLError, OSError) as e:
                    error = str(e)
            return self.reply(502, error.encode())
        self.reply(404, b"not found", "text/plain")

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://localhost:{PORT}/"
    print("Scanner chal raha hai:", url, "(band karne ke liye Ctrl+C)")
    webbrowser.open(url)
    server.serve_forever()
