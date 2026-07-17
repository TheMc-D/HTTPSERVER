"""
Phase 3 — HTTP response builder
---------------------------------
HTTP responses look like this over the wire:

    HTTP/1.1 200 OK\r\n
    Content-Type: application/json\r\n
    Content-Length: 27\r\n
    Connection: close\r\n
    \r\n
    {"message": "hello world"}

Rules:
  - First line is always: HTTP-VERSION STATUS-CODE REASON-PHRASE
  - Then headers, one per line, each ending with \r\n
  - Then a blank line \r\n
  - Then the body (can be empty)
  - Content-Length MUST match the actual byte length of the body
    or the browser will hang waiting for more data
"""

import json
from typing import Optional


# Standard HTTP status codes
STATUS_PHRASES = {
    200: "OK",
    201: "Created",
    204: "No Content",
    301: "Moved Permanently",
    302: "Found",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    500: "Internal Server Error",
}


class HTTPResponse:
    """Builds an HTTP response ready to send over a socket."""

    def __init__(
        self,
        status: int = 200,
        body: str = "",
        content_type: str = "text/plain",
        headers: Optional[dict] = None,
    ):
        self.status = status
        self.body = body
        self.content_type = content_type
        self.extra_headers = headers or {}

    def to_bytes(self) -> bytes:
        """Serialize the response to raw bytes for sending over the socket."""
        reason = STATUS_PHRASES.get(self.status, "Unknown")
        body_bytes = self.body.encode("utf-8")

        # Build header lines
        header_lines = [
            f"HTTP/1.1 {self.status} {reason}",
            f"Content-Type: {self.content_type}; charset=utf-8",
            f"Content-Length: {len(body_bytes)}",
            "Connection: close",
            "Server: PyHTTP/1.0",
        ]

        for key, value in self.extra_headers.items():
            header_lines.append(f"{key}: {value}")

        # Join headers, add blank line, add body
        response = "\r\n".join(header_lines) + "\r\n\r\n"
        return response.encode("utf-8") + body_bytes

    # ── Convenience constructors ───────────────────────────────────────────────

    @classmethod
    def ok(cls, body: str = "", content_type: str = "text/plain") -> "HTTPResponse":
        return cls(200, body, content_type)

    @classmethod
    def json(cls, data: dict, status: int = 200) -> "HTTPResponse":
        return cls(status, json.dumps(data), "application/json")

    @classmethod
    def html(cls, body: str, status: int = 200) -> "HTTPResponse":
        return cls(status, body, "text/html")

    @classmethod
    def not_found(cls, message: str = "Not found") -> "HTTPResponse":
        return cls(404, message, "text/plain")

    @classmethod
    def method_not_allowed(cls) -> "HTTPResponse":
        return cls(405, "Method not allowed", "text/plain")

    @classmethod
    def bad_request(cls, message: str = "Bad request") -> "HTTPResponse":
        return cls(400, message, "text/plain")

    @classmethod
    def server_error(cls, message: str = "Internal server error") -> "HTTPResponse":
        return cls(500, message, "text/plain")


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    r = HTTPResponse.json({"message": "hello", "status": "ok"})
    raw = r.to_bytes()
    print(raw.decode("utf-8"))
    print(f"\nTotal bytes: {len(raw)}")
