"""
Phase 5 — Concurrency
-----------------------
This is the hardest and most interview-relevant part.

THE PROBLEM:
  Our socket_server.py handles one request at a time.
  While we're reading request A, request B is stuck waiting.
  At any real scale this is a disaster.

THE THREE MODELS (this is a classic interview question):

  1. THREAD PER REQUEST
     Spawn a new OS thread for every incoming connection.
     Simple but expensive — threads use ~1MB of memory each.
     At 10,000 connections you're using 10GB just for threads.
     This is the "C10K problem" — it killed early web servers.

  2. THREAD POOL (what we build here)
     Pre-create N threads at startup. Queue incoming connections.
     Worker threads pull from the queue and handle them.
     Memory cost is fixed: N threads regardless of traffic.
     This is how Apache, Gunicorn, and most production servers work.

  3. ASYNC / EVENT LOOP
     Single thread, but switches between connections when they're
     waiting on I/O (reading from disk, waiting for DB, etc).
     This is how Node.js works, and Python's asyncio.
     Great for I/O-bound workloads, bad for CPU-bound.

WE BUILD: Thread pool. It's the most teachable and most
asked-about in system design interviews.
"""

import socket
import threading
from queue import Queue


class ThreadPool:
    """
    A fixed-size pool of worker threads.
    Incoming connections go into a queue.
    Workers pull connections off the queue and process them.
    """

    def __init__(self, num_threads: int = 10):
        self.num_threads = num_threads
        self._queue = Queue()     # thread-safe connection queue
        self._threads = []
        self._handler = None      # set in start()

    def start(self, handler_func):
        """Spin up worker threads. handler_func(client_socket) handles one request."""
        self._handler = handler_func
        for i in range(self.num_threads):
            t = threading.Thread(target=self._worker, daemon=True, name=f"worker-{i}")
            t.start()
            self._threads.append(t)
        print(f"Thread pool started with {self.num_threads} workers")

    def submit(self, client_socket: socket.socket):
        """Add a connection to the queue. Called from the accept loop."""
        self._queue.put(client_socket)

    def _worker(self):
        """
        Worker loop — runs forever on its thread.
        Blocks on queue.get() until a connection arrives,
        then calls the handler, then loops back.
        """
        while True:
            client_socket = self._queue.get()  # blocks until work available
            try:
                self._handler(client_socket)
            except Exception as e:
                print(f"[{threading.current_thread().name}] Error: {e}")
            finally:
                self._queue.task_done()
