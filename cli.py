import argparse
import requests

API_URL = "http://localhost:5000"

def request_api(method, endpoint, **kwargs):
    r = requests.request(method, f"{API_URL}{endpoint}", **kwargs)
    r.raise_for_status()
    return r.json()


def list_items(args):
    for i in request_api("GET", "/inventory").get("items", []):
        print(f"[{i['id']}] {i['product_name']} - Qty:{i['quantity']} - ${i['price']}")


def show_item(args):
    print(request_api("GET", f"/inventory/{args.id}")["item"])


def add_item(args):
    data = request_api("POST", "/inventory", json=vars(args))
    print("Added:", data["item"]["product_name"])


def update_item(args):
    payload = {k: v for k, v in vars(args).items() if k in ["quantity", "price"] and v is not None}
    if not payload:
        print("Nothing to update")
        return
    print("Updated:", request_api("PATCH", f"/inventory/{args.id}", json=payload)["item"])


def delete_item(args):
    request_api("DELETE", f"/inventory/{args.id}")
    print("Deleted", args.id)


def fetch_product(args):
    params = {"barcode": args.barcode} if args.barcode else {"name": args.name}
    print(request_api("GET", "/inventory/fetch", params=params)["product"])

#The user must provide ONLY ONE of these options — not both — when running the fetch command.
def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)

    sp.add_parser("list")
    s = sp.add_parser("show")
    s.add_argument("id", type=int)

    a = sp.add_parser("add")
    a.add_argument("product_name")
    a.add_argument("barcode")
    a.add_argument("--brand", default="")
    a.add_argument("--quantity", type=int, default=0)
    a.add_argument("--price", type=float, default=0.0)

    u = sp.add_parser("update")
    u.add_argument("id", type=int)
    u.add_argument("--quantity", type=int)
    u.add_argument("--price", type=float)

    d = sp.add_parser("delete")
    d.add_argument("id", type=int)

    f = sp.add_parser("fetch")
    g = f.add_mutually_exclusive_group(required=True)
    g.add_argument("--barcode")
    g.add_argument("--name")

    args = p.parse_args()

    commands = {
        "list": list_items,
        "show": show_item,
        "add": add_item,
        "update": update_item,
        "delete": delete_item,
        "fetch": fetch_product,
    }

    try:
        commands[args.cmd](args)
    except Exception as e:
        print("Error:", e)


if __name__ == "__main__":
    main()