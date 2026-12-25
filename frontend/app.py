import os
from flask import Flask, jsonify, request, redirect
from prometheus_flask_exporter import PrometheusMetrics
app = Flask(__name__)
PrometheusMetrics(app)
@app.get("/health")
def health(): return "ok"
import requests
P = os.getenv("PRODUCTS_URL", "http://products:5000")
O = os.getenv("ORDERS_URL", "http://orders:5000")
@app.get("/")
def home():
    items = requests.get(P + "/products", timeout=5).json()
    orders = requests.get(O + "/orders", timeout=5).json()
    buy = "".join(f'<li>{i["name"]} - Rs {i["price"]} <form method="post" action="/order" style="display:inline"><button id="buy-{i["id"]}" name="id" value="{i["id"]}">Buy</button></form></li>' for i in items)
    done = "".join(f'<li>#{o["id"]} {o["product"]}</li>' for o in orders)
    return f'<h1>Mini Store v2</h1><ul>{buy}</ul><h2>Recent orders</h2><ul id="orders">{done}</ul>'
@app.post("/order")
def order():
    requests.post(O + "/orders", json={"product_id": request.form["id"]}, timeout=5).raise_for_status()
    return redirect("/")
