# PyHTTP — HTTP Server from Scratch

A working HTTP/1.1 server built from raw TCP sockets.
No Flask. No FastAPI. No Express. No frameworks at all.

---

## What this demonstrates

Every layer built by hand:

```
Browser  →  TCP socket  →  HTTP parser  →  Router  →  Handler
                                                         ↓
                                         HTTP response  ←
```

- **socket_server.py** — raw TCP, see exactly what the browser sends
- **http_parser.py** — turn raw bytes into a structured request object
- **http_response.py** — format a proper HTTP response with status + headers
- **router.py** — match URLs to handler functions, including `:id` params
- **thread_pool.py** — handle multiple connections at once (the hard part)
- **server.py** — wire all layers together
- **app.py** — a real working API built on top of everything above

---

## Run it

No dependencies. Pure Python standard library.

```bash
# Start the server
python app.py

# Test with curl
curl http://localhost:8080/
curl http://localhost:8080/users
curl http://localhost:8080/users/1
curl -X POST http://localhost:8080/users \
     -H "Content-Type: application/json" \
     -d '{"name": "Charlie", "email": "charlie@example.com"}'
curl -X DELETE http://localhost:8080/users/1
```

Or open `http://localhost:8080` in your browser.

---

## Learn the layers individually

Run each file on its own to see that layer in isolation:

```bash
# See raw HTTP bytes from your browser
python socket_server.py

# Test the HTTP parser
python http_parser.py

# Test the response builder
python http_response.py

# Test the router
python router.py
```

---

## The concurrency question

This is the most common system design question this project enables:

**"How does your server handle multiple requests at once?"**

Answer: thread pool. Pre-create N threads at startup. Incoming connections
go into a thread-safe queue. Workers pull from the queue and handle them.

The tradeoffs to know:
- Thread per request: simple but blows up at scale (~1MB per thread)
- Thread pool: fixed memory, good for CPU-bound work
- Async event loop: single thread, great for I/O-bound work (Node.js model)

---

## What to build next

1. **Keep-alive connections** — reuse the TCP connection for multiple requests
2. **Static file serving** — serve HTML/CSS/JS files from a directory
3. **Middleware** — run code before/after every request (logging, auth)
4. **HTTPS / TLS** — wrap the socket with ssl.wrap_socket()
5. **Deploy to a VPS** — $5/month DigitalOcean droplet, point a domain at it

---

## Resume description

> Built an HTTP/1.1 web server from raw TCP sockets in Python with zero
> external dependencies. Implemented HTTP request parsing, URL routing with
> dynamic path parameters, response formatting, and a fixed-size thread pool
> for concurrent request handling.
