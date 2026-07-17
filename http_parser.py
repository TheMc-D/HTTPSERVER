"""
Phase 2 — HTTP parser
-----------------------
Now we actually read and understand what the browser sent us.

HTTP/1.1 requests look exactly like this over the wire:

    GET /users?page=2 HTTP/1.1\r\n
    Host: localhost:8080\r\n
    User-Agent: Mozilla/5.0\r\n
    Accept: text/html\r\n
    \r\n

Rules:
  - Every line ends with \r\n (carriage return + newline)
  - A blank line (\r\n on its own) separates headers from body
  - First line is always: METHOD PATH HTTP-VERSION
  - Everything after the blank line is the body (POST/PUT only)
"""


class HTTPRequest:
    """A parsed HTTP request."""

    def __init__(self, method, path, query_params, headers, body):
        self.method = method            # "GET", "POST", etc.
        self.path = path                # "/users"
        self.query_params = query_params  # {"page": "2"}
        self.headers = headers          # {"host": "localhost:8080", ...}
        self.body = body                # raw body string (empty for GET)

    def __repr__(self):
        return (
            f"HTTPRequest(method={self.method!r}, path={self.path!r}, "
            f"query_params={self.query_params}, headers={list(self.headers.keys())})"
        )


class HTTPParser:
    """Parses raw bytes into an HTTPRequest."""

    @staticmethod
    def parse(raw: bytes) -> HTTPRequest:
        text = raw.decode("utf-8", errors="replace")

        # Split headers from body at the first blank line
        if "\r\n\r\n" in text:
            header_section, body = text.split("\r\n\r\n", 1)
        else:
            header_section, body = text, ""

        lines = header_section.split("\r\n")

        # --- Parse the request line ---
        request_line = lines[0]  # e.g. "GET /search?q=hello HTTP/1.1"
        parts = request_line.split(" ", 2)
        if len(parts) < 3:
            raise ValueError(f"Malformed request line: {request_line!r}")

        method = parts[0].upper()       # "GET"
        raw_path = parts[1]             # "/search?q=hello"

        # --- Split path from query string ---
        if "?" in raw_path:
            path, query_string = raw_path.split("?", 1)
        else:
            path, query_string = raw_path, ""

        # --- Parse query params into a dict ---
        query_params = {}
        if query_string:
            for pair in query_string.split("&"):
                if "=" in pair:
                    key, value = pair.split("=", 1)
                    query_params[key] = value
                else:
                    query_params[pair] = ""

        # --- Parse headers into a dict ---
        # Headers are case-insensitive per the HTTP spec,
        # so we lowercase all keys
        headers = {}
        for line in lines[1:]:
            if ":" in line:
                key, value = line.split(":", 1)
                headers[key.strip().lower()] = value.strip()

        return HTTPRequest(method, path, query_params, headers, body)


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    sample = (
        b"GET /search?q=hello&page=2 HTTP/1.1\r\n"
        b"Host: localhost:8080\r\n"
        b"User-Agent: TestClient/1.0\r\n"
        b"Accept: text/html\r\n"
        b"\r\n"
    )

    req = HTTPParser.parse(sample)
    print(req)
    print(f"  path:         {req.path}")
    print(f"  query_params: {req.query_params}")
    print(f"  host header:  {req.headers.get('host')}")

    post_sample = (
        b"POST /users HTTP/1.1\r\n"
        b"Host: localhost:8080\r\n"
        b"Content-Type: application/json\r\n"
        b"Content-Length: 27\r\n"
        b"\r\n"
        b'{"name": "Alice", "age": 30}'
    )

    post_req = HTTPParser.parse(post_sample)
    print(f"\nPOST body: {post_req.body}")
