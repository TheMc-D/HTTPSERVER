"""
Phase 1 — Raw TCP socket server
--------------------------------
This is the very bottom of the stack. Before HTTP even exists,
a browser opens a TCP connection to your machine on a port.
This file accepts that connection and prints the raw bytes.

Run it:  python socket_server.py
Then open your browser to:  http://localhost:8080

You will see the raw HTTP request bytes printed in your terminal.
This is what every web framework in the world is built on top of.
"""

import socket

HOST = "127.0.0.1"
PORT = 8080


def run():
    # AF_INET  = IPv4 addresses
    # SOCK_STREAM = TCP (reliable, ordered, connection-based)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # SO_REUSEADDR lets us restart the server quickly without
    # "address already in use" errors during development
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # Bind: claim this IP + port for our process
    server_socket.bind((HOST, PORT))

    # Listen: allow up to 5 connections to queue up
    server_socket.listen(5)

    print(f"Listening on http://{HOST}:{PORT}")
    print("Open your browser to that URL and watch the raw bytes appear here\n")

    while True:
        # accept() blocks until a client connects
        # returns (connection_socket, client_address)
        client_socket, client_address = server_socket.accept()
        print(f"Connection from {client_address}")

        # recv(4096) reads up to 4096 bytes from the client
        raw_request = client_socket.recv(4096)
        print("--- RAW BYTES FROM BROWSER ---")
        print(raw_request.decode("utf-8", errors="replace"))
        print("------------------------------\n")

        # Send a minimal valid HTTP response so the browser doesn't hang
        response = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/plain\r\n"
            "Content-Length: 13\r\n"
            "\r\n"
            "Hello, world!"
        )
        client_socket.sendall(response.encode("utf-8"))
        client_socket.close()


if __name__ == "__main__":
    run()
