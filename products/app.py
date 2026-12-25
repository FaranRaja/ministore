import os
from flask import Flask, jsonify, request, redirect
from prometheus_flask_exporter import PrometheusMetrics
app = Flask(__name__)
PrometheusMetrics(app)
@app.get("/health")
def health(): return "ok"
import psycopg2
def query(sql, args=()):
    con = psycopg2.connect(os.environ["DB_URL"], connect_timeout=3)
    try:
        with con, con.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()
    finally:
        con.close()
@app.get("/products")
def products():
    sum(range(200000))  # simulated CPU work so autoscaling is visible
    rows = query("SELECT id,name,price FROM products ORDER BY id")
    return jsonify([dict(id=i, name=n, price=p) for i, n, p in rows])
@app.get("/products/<int:pid>")
def product(pid):
    rows = query("SELECT id,name,price FROM products WHERE id=%s", (pid,))
    if not rows: return jsonify(error="not found"), 404
    return jsonify(dict(zip(("id","name","price"), rows[0])))
