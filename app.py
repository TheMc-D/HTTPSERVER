"""
app.py — A real API built on our hand-rolled HTTP server
---------------------------------------------------------
This is the proof that the whole stack works end-to-end.
No Flask, no FastAPI, no Express — just our own code.

Run it:   python app.py
Test it:  open http://localhost:8080 in your browser
          or use curl:
            curl http://localhost:8080/
            curl http://localhost:8080/users
            curl http://localhost:8080/users/42
            curl -X POST http://localhost:8080/users -d '{"name":"Alice"}'
"""

import json
from server import Server
from http_response import HTTPResponse

app = Server(host="127.0.0.1", port=8080, num_threads=10)

# ── In-memory "database" (a plain Python dict) ────────────────────────────────
# In a real app this would be PostgreSQL, but this keeps the demo self-contained
_users = {
    1: {"id": 1, "name": "Alice", "email": "alice@example.com"},
    2: {"id": 2, "name": "Bob",   "email": "bob@example.com"},
}
_next_id = 3

# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/")
def home(req):
    html = """
    <!DOCTYPE html>
    <html>
    <head>
      <title>PyHTTP Server</title>
      <style>
        body { font-family: monospace; max-width: 600px; margin: 60px auto; background: #0a0a0f; color: #e8e8f0; }
        h1   { color: #7c6af7; }
        a    { color: #7c6af7; }
        pre  { background: #1c1c28; padding: 16px; border-radius: 8px; overflow-x: auto; }
        .tag { background: rgba(124,106,247,0.15); color: #7c6af7; padding: 2px 8px; border-radius: 4px; font-size: 12px; }
      </style>
    </head>
    <body>
      <h1>PyHTTP Server <span class="tag">no frameworks</span></h1>
      <p>Built from raw TCP sockets. No Flask, no FastAPI, no Express.</p>
      <h2>Try these endpoints:</h2>
      <pre>GET  /              this page
GET  /users         list all users
GET  /users/:id     get one user
POST /users         create a user (body: {"name": "...", "email": "..."})
GET  /stats         server stats</pre>
      <p>
        <a href="/users">→ GET /users</a><br>
        <a href="/users/1">→ GET /users/1</a><br>
        <a href="/stats">→ GET /stats</a>
      </p>
    </body>
    </html>
    """
    return HTTPResponse.html(html)


@app.get("/users")
def list_users(req):
    return HTTPResponse.json({"users": list(_users.values()), "count": len(_users)})


@app.get("/users/:id")
def get_user(req):
    user_id = int(req.params["id"])
    user = _users.get(user_id)
    if not user:
        return HTTPResponse.not_found(f"User {user_id} not found")
    return HTTPResponse.json(user)


@app.post("/users")
def create_user(req):
    global _next_id
    try:
        data = json.loads(req.body)
    except json.JSONDecodeError:
        return HTTPResponse.bad_request("Body must be valid JSON")

    if "name" not in data:
        return HTTPResponse.bad_request("Field 'name' is required")

    user = {"id": _next_id, "name": data["name"], "email": data.get("email", "")}
    _users[_next_id] = user
    _next_id += 1
    return HTTPResponse.json(user, status=201)


@app.delete("/users/:id")
def delete_user(req):
    user_id = int(req.params["id"])
    if user_id not in _users:
        return HTTPResponse.not_found(f"User {user_id} not found")
    del _users[user_id]
    return HTTPResponse(204)


@app.get("/stats")
def stats(req):
    import threading
    return HTTPResponse.json({
        "server": "PyHTTP/1.0",
        "active_threads": threading.active_count(),
        "users_in_db": len(_users),
        "note": "Built from raw TCP sockets — no frameworks"
    })


# ── Start ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run()
