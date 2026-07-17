"""
Phase 4 — Router
------------------
The router's job is simple:
  Given a METHOD + PATH, find and call the right handler function.

We support:
  - Exact paths:    GET /users
  - Dynamic params: GET /users/:id  →  {"id": "42"}
  - 404 if no route matches
  - 405 if the path matches but the method doesn't

Example usage:

    router = Router()

    @router.get("/")
    def home(req):
        return HTTPResponse.html("<h1>Welcome</h1>")

    @router.get("/users/:id")
    def get_user(req):
        user_id = req.params["id"]
        return HTTPResponse.json({"id": user_id})
"""

from http_response import HTTPResponse


class Router:

    def __init__(self):
        # List of (method, pattern_parts, handler) tuples
        # pattern_parts = ["/", "users", ":id"]
        self._routes = []

    # ── Registration decorators ────────────────────────────────────────────────

    def get(self, path: str):
        return self._register("GET", path)

    def post(self, path: str):
        return self._register("POST", path)

    def put(self, path: str):
        return self._register("PUT", path)

    def delete(self, path: str):
        return self._register("DELETE", path)

    def _register(self, method: str, path: str):
        def decorator(func):
            pattern_parts = self._split_path(path)
            self._routes.append((method.upper(), pattern_parts, func))
            return func
        return decorator

    # ── Dispatch ──────────────────────────────────────────────────────────────

    def dispatch(self, request) -> HTTPResponse:
        """
        Find the right handler for this request and call it.
        Attaches matched URL params to request.params before calling.
        """
        request_parts = self._split_path(request.path)
        matched_handlers = []  # handlers whose path matches but wrong method

        for method, pattern_parts, handler in self._routes:
            params = self._match(pattern_parts, request_parts)
            if params is None:
                continue  # path doesn't match

            if method != request.method:
                matched_handlers.append(handler)
                continue  # path matches, method doesn't

            # Full match — attach params and call handler
            request.params = params
            try:
                return handler(request)
            except Exception as e:
                print(f"Handler error: {e}")
                return HTTPResponse.server_error(str(e))

        if matched_handlers:
            return HTTPResponse.method_not_allowed()

        return HTTPResponse.not_found(f"No route for {request.method} {request.path}")

    # ── Path matching ─────────────────────────────────────────────────────────

    @staticmethod
    def _split_path(path: str) -> list:
        """Split "/users/:id/posts" into ["users", ":id", "posts"]"""
        return [p for p in path.strip("/").split("/") if p]

    @staticmethod
    def _match(pattern_parts: list, request_parts: list) -> dict | None:
        """
        Try to match request_parts against pattern_parts.
        Returns a dict of {param_name: value} on match, None on no match.

        Pattern ":id" matches any single segment and captures its value.
        Pattern "users" only matches the literal string "users".
        """
        if len(pattern_parts) != len(request_parts):
            return None

        params = {}
        for pattern_seg, request_seg in zip(pattern_parts, request_parts):
            if pattern_seg.startswith(":"):
                # Dynamic segment — capture the value
                param_name = pattern_seg[1:]   # ":id" -> "id"
                params[param_name] = request_seg
            elif pattern_seg != request_seg:
                # Literal segment — must match exactly
                return None

        return params


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from http_parser import HTTPRequest

    router = Router()

    @router.get("/")
    def home(req):
        return HTTPResponse.html("<h1>Home page</h1>")

    @router.get("/users/:id")
    def get_user(req):
        return HTTPResponse.json({"user_id": req.params["id"]})

    @router.post("/users")
    def create_user(req):
        return HTTPResponse.json({"created": True}, status=201)

    # Simulate some requests
    def fake_request(method, path):
        req = HTTPRequest(method, path, {}, {}, "")
        return router.dispatch(req)

    print(fake_request("GET",  "/"))
    r = fake_request("GET", "/users/42")
    print(r.to_bytes().decode())

    r404 = fake_request("GET", "/nonexistent")
    print(f"Status: {r404.status}")

    r405 = fake_request("DELETE", "/users")
    print(f"Status: {r405.status}")
