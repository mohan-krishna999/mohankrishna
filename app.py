
from flask import Flask, jsonify, render_template_string, request
import os

app = Flask(__name__)

products = [
    {"id": 1, "name": "Rice", "price": 60, "emoji": "🍚"},
    {"id": 2, "name": "Milk", "price": 30, "emoji": "🥛"},
    {"id": 3, "name": "Sugar", "price": 45, "emoji": "🍬"},
    {"id": 4, "name": "Tomatoes", "price": 40, "emoji": "🍅"},
    {"id": 5, "name": "Potatoes", "price": 35, "emoji": "🥔"},
]

cart = []
orders = []

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Online Grocery Delivery</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
    font-family: Arial;
    background: #f1f8f4;
    margin: 0;
    text-align: center;
}
header {
    background: #16834a;
    color: white;
    padding: 25px;
}
.container {
    padding: 20px;
}
.products {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 20px;
}
.card {
    background: white;
    padding: 20px;
    width: 180px;
    border-radius: 12px;
    box-shadow: 0 3px 10px #ccc;
}
.emoji {
    font-size: 40px;
}
button {
    background: #16834a;
    color: white;
    padding: 10px 15px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    margin: 5px;
}
button:hover {
    background: #095c30;
}
.widget {
    background: white;
    padding: 20px;
    margin: 20px auto;
    max-width: 600px;
    border-radius: 12px;
    box-shadow: 0 3px 10px #ccc;
}
input {
    padding: 8px;
    width: 50px;
}
</style>
</head>

<body>

<header>
<h1>🛒 ONLINE GROCERY DELIVERY</h1>
<h3>Welcome to Grocery Store</h3>
<p>Python Flask Cloud Application</p>
</header>

<div class="container">

<h2>Our Grocery Products</h2>

<div class="products">
{% for p in products %}
<div class="card">
    <div class="emoji">{{p.emoji}}</div>
    <h3>{{p.name}}</h3>
    <h3>₹{{p.price}}</h3>

    <input type="number" id="qty{{p.id}}"
    value="1" min="1" max="99">

    <br>

    <button onclick="addCart({{p.id}})">
        Add to Cart
    </button>
</div>
{% endfor %}
</div>

<div class="widget">
<h2>🛒 Shopping Cart</h2>
<div id="cart">Your cart is empty</div>
<h3 id="total">Total: ₹0</h3>
<button onclick="loadCart()">Refresh Cart</button>
<button onclick="clearCart()">Clear Cart</button>
</div>

<div class="widget">
<h2>📦 Place Your Order</h2>
<button onclick="placeOrder()">Confirm Order</button>
<p id="orderMessage"></p>
</div>

<div class="widget">
<h2>📋 Order History</h2>
<div id="orders">No orders yet</div>
<button onclick="loadOrders()">Refresh Orders</button>
</div>

</div>

<script>
async function addCart(id) {
    let qty = document.getElementById("qty" + id).value;

    let response = await fetch("/cart/add", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            id: id,
            quantity: Number(qty)
        })
    });

    let data = await response.json();
    alert(data.message);
    loadCart();
}

async function loadCart() {
    let response = await fetch("/cart");
    let data = await response.json();

    let html = "";

    data.cart.forEach(item => {
        html += `<p>${item.name} × ${item.quantity}
        = ₹${item.price * item.quantity}</p>`;
    });

    document.getElementById("cart").innerHTML =
        html || "Your cart is empty";

    document.getElementById("total").innerText =
        "Total: ₹" + data.total;
}

async function clearCart() {
    await fetch("/cart/clear", {method: "POST"});
    loadCart();
}

async function placeOrder() {
    let response = await fetch("/orders", {
        method: "POST"
    });

    let data = await response.json();

    document.getElementById("orderMessage").innerText =
        data.message;

    loadCart();
    loadOrders();
}

async function loadOrders() {
    let response = await fetch("/orders");
    let data = await response.json();

    let html = "";

    data.forEach(order => {
        html += `<p>Order #${order.order_id}
        | Total: ₹${order.total}
        | ${order.status}</p>`;
    });

    document.getElementById("orders").innerHTML =
        html || "No orders yet";
}

loadCart();
loadOrders();
</script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML, products=products)


@app.route("/products")
def view_products():
    return jsonify(products)


@app.route("/cart")
def view_cart():
    total = sum(
        item["price"] * item["quantity"]
        for item in cart
    )

    return jsonify({
        "cart": cart,
        "total": total
    })


@app.route("/cart/add", methods=["POST"])
def add_cart():
    data = request.get_json()
    product_id = data.get("id")
    quantity = data.get("quantity", 1)

    if not isinstance(product_id, int):
        return jsonify({"message": "Invalid product ID"}), 400

    if not isinstance(quantity, int) or not 1 <= quantity <= 99:
        return jsonify({"message": "Invalid quantity"}), 400

    product = next(
        (p for p in products if p["id"] == product_id),
        None
    )

    if not product:
        return jsonify({"message": "Product not found"}), 404

    existing = next(
        (item for item in cart if item["id"] == product_id),
        None
    )

    if existing:
        if existing["quantity"] + quantity > 99:
            return jsonify({"message": "Maximum quantity is 99"}), 400
        existing["quantity"] += quantity
    else:
        cart.append({
            **product,
            "quantity": quantity
        })

    return jsonify({"message": product["name"] + " added to cart"})


@app.route("/cart/clear", methods=["POST"])
def clear_cart():
    cart.clear()
    return jsonify({"message": "Cart cleared"})


@app.route("/orders", methods=["GET", "POST"])
def place_orders():

    if request.method == "GET":
        return jsonify(orders)

    if not cart:
        return jsonify({"message": "Cart is empty"})

    total = sum(
        item["price"] * item["quantity"]
        for item in cart
    )

    order = {
        "order_id": len(orders) + 1,
        "items": [item.copy() for item in cart],
        "total": total,
        "status": "Order Confirmed"
    }

    orders.append(order)
    cart.clear()

    return jsonify({
        "message": "Order placed successfully!",
        "order": order
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
