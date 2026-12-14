import os
import socket

from flask import Flask, Response, redirect, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)

VERSION = os.environ.get("APP_VERSION", "v1")
TITLE = os.environ.get("APP_TITLE", "Cats vs Dogs - Updated by CI/CD")
DB_USER = os.environ.get("DB_USER", "")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
COLOR = {"v1": "#2563eb", "v2": "#16a34a"}.get(VERSION, "#9333ea")

votes = {"cats": 0, "dogs": 0}
REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["endpoint", "status"])

PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Cats vs Dogs</title>
<style>
body{font-family:Arial,sans-serif;background:#0f172a;color:#e2e8f0;text-align:center;padding:30px}
.card{background:#1e293b;border-top:6px solid __COLOR__;max-width:520px;margin:auto;padding:24px;border-radius:12px}
a.btn{display:inline-block;margin:10px;padding:12px 26px;background:__COLOR__;color:#fff;border-radius:8px;text-decoration:none;font-size:20px}
small{color:#94a3b8}
</style></head><body><div class="card">
<h1>__TITLE__</h1>
<p>Version: <b>__VERSION__</b></p>
<p>Cats: <b>__CATS__</b> &nbsp; Dogs: <b>__DOGS__</b></p>
<a class="btn" href="/vote/cats">Vote Cat</a><a class="btn" href="/vote/dogs">Vote Dog</a>
<p><small>Served by pod/container: __HOST__</small></p>
<p><small>DB user: __DBUSER__ | DB password: __DBPASS__</small></p>
</div></body></html>"""


@app.after_request
def count(response):
    if request.path != "/metrics":
        REQUESTS.labels(request.path if request.path in ("/", "/health") else "/vote", response.status_code).inc()
    return response


@app.route("/")
def home():
    page = PAGE
    for key, value in {
        "__COLOR__": COLOR, "__TITLE__": TITLE, "__VERSION__": VERSION,
        "__CATS__": str(votes["cats"]), "__DOGS__": str(votes["dogs"]),
        "__HOST__": socket.gethostname(),
        "__DBUSER__": DB_USER or "not set",
        "__DBPASS__": "loaded from Secret" if DB_PASSWORD else "not set",
    }.items():
        page = page.replace(key, value)
    return page


@app.route("/vote/<pet>")
def vote(pet):
    if pet in votes:
        votes[pet] += 1
    return redirect("/")


@app.route("/health")
def health():
    return "OK", 200


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)