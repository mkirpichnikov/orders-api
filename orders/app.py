import os

from flask import Flask, jsonify, request

from authsdk import AuthError, has_scope, verify_token


def create_app(secret=None):
    secret = secret or os.environ.get("AUTH_SECRET", "dev-secret")
    app = Flask(__name__)
    orders = {}

    def authorize(scope):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return None, (jsonify(error="missing token"), 401)
        try:
            claims = verify_token(secret, header[len("Bearer "):])
        except AuthError as exc:
            return None, (jsonify(error=str(exc)), 401)
        if not has_scope(claims, scope):
            return None, (jsonify(error="forbidden"), 403)
        return claims, None

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/orders")
    def list_orders():
        claims, error = authorize("orders:read")
        if error:
            return error
        mine = [order for order in orders.values() if order["owner"] == claims["sub"]]
        return jsonify(orders=mine)

    @app.post("/orders")
    def create_order():
        claims, error = authorize("orders:write")
        if error:
            return error
        data = request.get_json(silent=True) or {}
        if not data.get("sku"):
            return jsonify(error="sku is required"), 400
        order = {
            "id": len(orders) + 1,
            "sku": data["sku"],
            "quantity": int(data.get("quantity", 1)),
            "owner": claims["sub"],
        }
        orders[order["id"]] = order
        return jsonify(order), 201

    return app
