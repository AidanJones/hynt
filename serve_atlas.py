"""Start the static atlas over loopback HTTP; no third-party packages required."""
import argparse
import functools
import hashlib
import http.server
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ATLAS = ROOT / 'atlas'
IDENTITY = hashlib.sha256(str(ATLAS.resolve()).encode()).hexdigest()


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_request(self, code='-', size='-'):
        # Hundreds of map-shard requests should not fill the launcher's output pipe.
        if isinstance(code, int) and code >= 400:
            super().log_request(code, size)

    def end_headers(self):
        self.send_header('X-Hynt-Workspace', IDENTITY)
        super().end_headers()


class AtlasServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = False


def existing_workspace(url):
    try:
        request = urllib.request.Request(url, method='HEAD')
        with urllib.request.urlopen(request, timeout=1) as response:
            return response.headers.get('X-Hynt-Workspace') == IDENTITY
    except (OSError, ValueError):
        return False


def main():
    parser = argparse.ArgumentParser(description='Open Hynt in your browser using a local web server.')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    handler = functools.partial(Handler, directory=str(ATLAS))
    for port in range(args.port, min(args.port + 10, 65536)):
        url = f'http://127.0.0.1:{port}/'
        if existing_workspace(url):
            print(f'Atlas is already running: {url}', flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            return
        try:
            server = AtlasServer(('127.0.0.1', port), handler)
        except OSError:
            # Reuse only this workspace's launcher, never an unrelated local service.
            try:
                with urllib.request.urlopen(url, timeout=1) as response:
                    own_server = response.headers.get('X-Hynt-Workspace') == IDENTITY
                if own_server:
                    print(f'Atlas is already running: {url}', flush=True)
                    if not args.no_browser:
                        webbrowser.open(url)
                    return
            except (OSError, ValueError):
                pass
            continue
        print(f'Hynt is running: {url}\nKeep this process running. Press Ctrl+C to stop.', flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print('\nAtlas server stopped.')
        finally:
            server.server_close()
        return
    raise SystemExit('No available local port. Close an older atlas launcher or choose --port NUMBER.')


if __name__ == '__main__':
    main()
