"""
Phase 6 — The complete server
-------------------------------
This is where everything comes together:

  TCP socket  →  thread pool  →  HTTP parser  →  router  →  handler
                                                              ↓
                                              HTTP response  ←

This file IS the framework. Every web framework you've ever used
(Express, FastAPI, Flask, Rails) is doing exactly this under the hood.
"""

import socket
import threading
from http_parser import HTTPParser
from http_response import HTTPResponse
from router import Router
from thread_pool import ThreadPool


class Server:

    def __init__(self, host: str = "127.0.0.1", port: int = 8080, num_threads: int = 10):
        self.host = host
        self.port = port
        self.router = Router()
        self._pool = ThreadPool(num_threads)

        # Expose router methods directly on server for cleaner API:
        # @server.get("/") instead of @server.router.get("/")
        self.get    = self.router.get
        self.post   = self.router.post
        self.put    = self.router.put
        self.delete = self.router.delete

    # ── Middleware-style logging ───────────────────────────────────────────────

    def _handle_connection(self, client_socket: socket.socket):
        """
        Called by a worker thread for each incoming connection.
        This is the full request-response cycle for one request.
        """
        try:
            raw = client_socket.recv(4096)
            if not raw:
                return

            request = HTTPParser.parse(raw)

            # Log every request like real servers do
            print(
                f"[{threading.current_thread().name}] "
                f"{request.method} {request.path}"
            )

            response = self.router.dispatch(request)

        except Exception as e:
            print(f"Parse error: {e}")
            response = HTTPResponse.bad_request(str(e))

        finally:
            try:
                client_socket.sendall(response.to_bytes())
            except Exception:
                pass
            client_socket.close()

    # ── Main accept loop ──────────────────────────────────────────────────────

    def run(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(100)  # backlog of 100 queued connections

        self._pool.start(self._handle_connection)

        print(f"\n  PyHTTP server running")
        print(f"  http://{self.host}:{self.port}\n")

        try:
            while True:
                # accept() blocks until a client connects
                client_socket, addr = server_socket.accept()
                # Hand off to the thread pool immediately
                # The main thread never does the actual work —
                # it just accepts and delegates
                self._pool.submit(client_socket)
        except KeyboardInterrupt:
            print("\nShutting down.")
        finally:
            server_socket.close()
