from flask import Flask, jsonify
import os

app = Flask(__name__)

products = [
    {"id": 1, "name": "rice", "price": 60},
    {"id": 2, "name": "milk", "price": 30},
    {"id": 3, "name": "sugar", "price": 45},
    {"id": 4, "name": "tomatoes", "price": 40},
    {"id": 5, "name": "potatoes", "price": 35},
]

cart = []
orders = []


@app.route("/")
def home():
    return """
    <h1>ONLINE GROCERY DELIVERY</h1>
    <h2>Welcome to Grocery Store</h2>
    <p>Python Flask Cloud Application</p>
    <a href="/products">View Products</a><br><br>
    <a href="/cart">Add to Cart</a><br><br>
    <a href="/orders">Place Orders</a>
    """


@app.route("/products")
def view_products():
    return jsonify(products)


@app.route("/cart")
def add_cart():
    cart.append(products[0])

    return jsonify({
        "message": "Rice added to cart",
        "cart": cart
    })


@app.route("/orders")
def place_orders():

    if not cart:
        return jsonify({"message": "Cart is empty"})

    total = sum(item["price"] for item in cart)

    order = {
        "order_id": len(orders) + 1,
        "total": total,
        "status": "Order Confirmed"
    }

    orders.append(order)
    cart.clear()

    return jsonify(orders)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )