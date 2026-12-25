import os
from flask import Flask, jsonify, request, redirect
from prometheus_flask_exporter import PrometheusMetrics
app = Flask(__name__)
PrometheusMetrics(app)
@app.get("/health")
def health(): return "ok"
import requests
import psycopg2
def query(sql, args=()):
    con = psycopg2.connect(os.environ["DB_URL"], connect_timeout=3)
    try:
        with con, con.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()
    finally:
        con.close()
PRODUCTS = os.getenv("PRODUCTS_URL", "http://products:5000")
@app.get("/orders")
def orders():
    rows = query("SELECT id,product,price FROM orders ORDER BY id DESC LIMIT 10")
    return jsonify([dict(id=i, product=n, price=p) for i, n, p in rows])
@app.post("/orders")
def create():
    r = requests.get(f"{PRODUCTS}/products/{int(request.json['product_id'])}", timeout=5)
    if r.status_code != 200: return jsonify(error="unknown product"), 404
    p = r.json()
    rows = query("INSERT INTO orders(product,price) VALUES(%s,%s) RETURNING id", (p["name"], p["price"]))
    return jsonify(id=rows[0][0]), 201
