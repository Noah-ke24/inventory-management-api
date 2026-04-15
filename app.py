from flask import Flask, jsonify, request, abort
import requests

app = Flask(__name__)

inventory = [
    {
        "id": 1,
        "product_name": "california almond milk",
        "brand": "Almond Breeze",
        "barcode": "033383147000",
        "quantity": 20,
        "price": 3.99,
        "categories": "Beverages, milk alternatives",
        "ingredients_text": "Filtered water, cane sugar, calcium carbonate, sea salt, potassium citrate, sunflower lecithin, natural flavor, vitamin E , vitamin A palmitate, vitamin D2",
    },
    {
        "id": 2,
        "product_name": "Whole Grain Bread",
        "brand": "Nature's Own",
        "barcode": "054000025812",
        "quantity": 35,
        "price": 2.49,
        "categories": "Bakery, Bread",
        "ingredients_text": "Whole wheat flour, water, yeast, sugar, soybean oil, salt",
    },
]


def _next_id():
    return max((item["id"] for item in inventory), default=0) + 1


def _find_item(item_id):
    return next((item for item in inventory if item["id"] == item_id), None)


@app.route("/inventory", methods=["GET"])
def get_inventory():
    return jsonify({"status": 1, "items": inventory})


@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_inventory_item(item_id):
    item = _find_item(item_id)
    if item is None:
        abort(404, description="Item not found")
    return jsonify({"status": 1, "item": item})


@app.route("/inventory", methods=["POST"])
def create_inventory_item():
    payload = request.get_json(force=True, silent=True)
    if not payload or "product_name" not in payload or "barcode" not in payload:
        abort(400, description="Missing required fields: product_name, barcode")

    item = {
        "id": _next_id(),
        "product_name": payload["product_name"],
        "brand": payload.get("brand", ""),
        "barcode": payload["barcode"],
        "quantity": int(payload.get("quantity", 0)),
        "price": float(payload.get("price", 0.0)),
        "categories": payload.get("categories", ""),
        "ingredients_text": payload.get("ingredients_text", ""),
    }

    product_data = fetch_product_info(barcode=item["barcode"])
    if product_data:
        item.update({
            "product_name": product_data.get("product_name", item["product_name"]),
            "brand": product_data.get("brands", item["brand"]),
            "categories": product_data.get("categories", item["categories"]),
            "ingredients_text": product_data.get("ingredients_text", item["ingredients_text"]),
        })

    inventory.append(item)
    return jsonify({"status": 1, "item": item}), 201


@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_inventory_item(item_id):
    item = _find_item(item_id)
    if item is None:
        abort(404, description="Item not found")

    payload = request.get_json(force=True, silent=True)
    if not payload:
        abort(400, description="No data provided")

    for key in ["product_name", "brand", "barcode", "categories", "ingredients_text"]:
        if key in payload:
            item[key] = payload[key]

    if "quantity" in payload:
        item["quantity"] = int(payload["quantity"])
    if "price" in payload:
        item["price"] = float(payload["price"])

    return jsonify({"status": 1, "item": item})


@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_inventory_item(item_id):
    item = _find_item(item_id)
    if item is None:
        abort(404, description="Item not found")

    inventory.remove(item)
    return jsonify({"status": 1, "deleted_id": item_id})


@app.route("/inventory/fetch", methods=["GET"])
def fetch_inventory_details():
    barcode = request.args.get("barcode")
    name = request.args.get("name")
    if barcode:
        product_data = fetch_product_info(barcode=barcode)
    elif name:
        product_data = fetch_product_info(name=name)
    else:
        abort(400, description="Provide either barcode or name")

    if not product_data:
        abort(404, description="Product not found")

    return jsonify({"status": 1, "product": product_data})


def fetch_product_info(barcode=None, name=None):
    if barcode:
        url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()
            if data.get("status") == 1:
                return data.get("product")
        except requests.RequestException:
            return None
    elif name:
        url = "https://world.openfoodfacts.org/cgi/search.pl"
        params = {"search_terms": name, "search_simple": 1, "action": "process", "json": 1, "page_size": 1}
        try:
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            products = data.get("products", [])
            if products:
                return products[0]
        except requests.RequestException:
            return None
    return None


if __name__ == "__main__":
    app.run(debug=True)
