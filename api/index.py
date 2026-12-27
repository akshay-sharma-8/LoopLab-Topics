import os
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request, send_file

from server import TOKEN, LOCK, pack, process, status

app = Flask(__name__)
ROOT = Path(__file__).resolve().parent.parent / "dist"


def json_response(body, status_code=200):
    response = jsonify(body)
    response.status_code = status_code
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    return response


@app.get("/api/session")
def session():
    return json_response(dict(token=TOKEN, **status()))


@app.post("/api/run")
def run():
    if (request.headers.get("X-LoopLab") != TOKEN
            or request.content_type != "application/json"):
        return json_response(dict(error="Session expired. Refresh this page."), 403)

    if not LOCK.acquire(False):
        return json_response(dict(error="Runner busy. Try again shortly."), 429)
    try:
        body = request.get_data(cache=True)
        if not 0 < len(body) <= 200000:
            return json_response(dict(error="Request too large."), 200)
        data = request.get_json(silent=False)
        if not isinstance(data, dict):
            return json_response(dict(error="Invalid request."), 200)
        out = process(data, hosted=True)
    except (ValueError, TypeError, RecursionError, OSError, OverflowError, sqlite3.Error) as exc:
        out = dict(error=str(exc)[:4000])
    finally:
        LOCK.release()
    return json_response(out)


@app.get("/")
@app.get("/<path:path>")
def static_file(path="index.html"):
    file = (ROOT / path).resolve()
    if ROOT not in file.parents or not file.is_file():
        return json_response({}, 404)
    response = send_file(file)
    response.headers["Cache-Control"] = "no-store" if file.suffix in (".html", ".js") else "public, max-age=86400"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    return response
