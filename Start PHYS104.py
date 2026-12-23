"""Run the offline platform on this computer with Python 3.9+."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen
import webbrowser

ROOT = Path(__file__).resolve().parent


class CourseFiles(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript"}


class LocalServer(ThreadingHTTPServer):
    allow_reuse_address = False
    allow_reuse_port = False


def start():
    handler = partial(CourseFiles, directory=str(ROOT))
    for port in range(8104, 8120):
        url = f"http://127.0.0.1:{port}/"
        try:
            server = LocalServer(("127.0.0.1", port), handler)
        except OSError:
            try:
                with urlopen(url, timeout=1) as response:
                    if response.read(65536) == (ROOT / "index.html").read_bytes():
                        webbrowser.open(url)
                        return
            except OSError:
                pass
            continue
        with server:
            print(f"PHYS 104 by Rayan | {url}\nKeep this window open. Press Ctrl+C to stop.")
            webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                return
    raise RuntimeError("No available port between 8104 and 8119.")


if __name__ == "__main__":
    start()
