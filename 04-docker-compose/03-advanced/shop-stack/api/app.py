"""A tiny products API for the Compose lessons.

The same API as in level 02, with one change: the database password comes from a file, not from a variable.
"""

import json
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psycopg


def read_password():
    # Read on every connection, so a new password in the file is used without a restart.
    # strip(): most editors and commands end the file with a newline, which is not part of the password.
    return Path(os.environ["POSTGRES_PASSWORD_FILE"]).read_text().strip()


def connect():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=read_password(),
        connect_timeout=2,
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == "/health":
                with connect() as conn:
                    conn.execute("select 1")
                self.reply(200, {"status": "ok"})
            elif self.path == "/products":
                with connect() as conn:
                    rows = conn.execute("select id, name, price from products order by id").fetchall()
                products = [{"id": i, "name": n, "price": float(p)} for i, n, p in rows]
                self.reply(200, products)
            else:
                self.reply(404, {"error": "not found"})
        except psycopg.Error as error:
            self.reply(503, {"error": type(error).__name__})

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    # As PID 1, Python gets no default SIGTERM handler: exit cleanly so `docker compose stop` is fast.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    print("shop-api listening on port 8000", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
