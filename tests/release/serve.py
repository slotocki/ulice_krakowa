"""Static dev server for the repository root.

python tests/release/serve.py [port]             serves files from tests/release/fixture/ over data/
python tests/release/serve.py [port] --overlay DIR   overlays another directory, e.g. staging/<release>/data
python tests/release/serve.py [port] --real      serves data/ unchanged
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).resolve().parent / 'fixture'


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, overlay=None, quiet=False, **kwargs):
        self.overlay, self.quiet = overlay, quiet
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def translate_path(self, path):
        target = Path(super().translate_path(path))
        if self.overlay and target.is_relative_to(ROOT / 'data'):
            replacement = self.overlay / target.relative_to(ROOT / 'data')
            if replacement.is_file():
                return str(replacement)
        return str(target)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, *args):
        if not self.quiet:
            super().log_message(*args)


def server(port, overlay=FIXTURE, quiet=False):
    return ThreadingHTTPServer(('127.0.0.1', port), partial(Handler, overlay=overlay, quiet=quiet))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('port', nargs='?', type=int, default=8123)
    parser.add_argument('--overlay', type=Path, default=FIXTURE)
    parser.add_argument('--real', action='store_true')
    args = parser.parse_args()
    print(f'http://127.0.0.1:{args.port}/')
    server(args.port, None if args.real else args.overlay.resolve()).serve_forever()
