import argparse
import html
import json
import os
from datetime import datetime
from typing import Any


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
FRONTEND_FILE = os.path.join(BASE_DIR, "product.html")
PRODUCTS_START_MARKER = "<!-- PRODUCTS_START -->"
PRODUCTS_END_MARKER = "<!-- PRODUCTS_END -->"


def log_message(message: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")


def load_items() -> list[dict[str, Any]]:
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        log_message("Invalid JSON in data file. Starting with an empty list.")
        return []


def save_items(items: list[dict[str, Any]]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump([normalize_item_for_storage(item) for item in items], file, indent=2)


def next_id(items: list[dict[str, Any]]) -> int:
    return max((item.get("id", 0) for item in items), default=0) + 1


def normalize_item_ids(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    for index, item in enumerate(items, start=1):
        item["id"] = index
    return items


def normalize_item_for_storage(item: dict[str, Any]) -> dict[str, Any]:
    normalized: dict[str, Any] = {}

    if "id" in item:
        normalized["id"] = item["id"]

    for key, value in item.items():
        if key != "id":
            normalized[key] = value

    return normalized


def order_items_for_display(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(items, key=lambda item: item.get("id", 0))


def find_item(items: list[dict[str, Any]], item_id: int) -> dict[str, Any] | None:
    return next((item for item in items if item.get("id") == item_id), None)


def print_item(item: dict[str, Any]) -> None:
    print(json.dumps(normalize_item_for_storage(item), indent=2))


def print_items(items: list[dict[str, Any]]) -> None:
    ordered_items = order_items_for_display(items)

    if not ordered_items:
        print("No records found.")
        return

    for item in ordered_items:
        print_item(item)


def format_price(value: Any) -> str:
    try:
        return f"${float(value):.2f}"
    except (TypeError, ValueError):
        return "$0.00"


def build_product_cards_html(items: list[dict[str, Any]]) -> str:
    image_pool = [
        "https://lh3.googleusercontent.com/aida-public/AB6AXuASgVg3BPS9QF_RSF0KwH0JhdT8wtgYVwmCow_auzPPRUvJUm4FNpXvAKqZgqSnZ4qIQps-QQT1iQMrnh5Oeo5Uc8kn1AxGlHYPg24VEu-vr_zLgZiMJktQWzrC_rVm1BUGkcd1vz9OI15lkYonaAFxMXHHUNMV5nnbCT9J6ZsAy7shRZtGlHKTVcbNVOTtOQrKpfwfU6kba6lYnKDG8uP4ZLxGc_ZOji1DO41tQVq54Jy2OoR0ELvJzqhhC6QfeEpKF_Oeb0-rUTU",
        "https://lh3.googleusercontent.com/aida-public/AB6AXuCq4wFYcp1tyZ5cN7bks789_ue5pl-g9_zNqB7uXnXwROAHzWF9GJdRGJZ53nKGBXuRX_gQX6rF12umnZoPnDwniq4IZrHBaqVJhoJ-N6hzGw7_9vT2MOo4J-9scxQv_4rcZMPkqmtxYMqFkSrs-lidWZsdMIO5hOjfeh1E5secEM42G-Lorj3DHd6yfpdO233v9ykvn6I_dIrUSbv1aq1xBH1JBv_dbqWs_zLpbSx2dBXCKDXw7kfzEnErXWWKCYaZ7rvAE7DNxSw",
        "https://lh3.googleusercontent.com/aida-public/AB6AXuAxXspAzDmp8-aV49f6mCA3PlvQ3jREklYsjUR0JikXJU36TXpYiiwuipYdgiuoXnZuho0e0yVhqX2WdgCVz-ukX81IMy9IOKjyTPn8jDoxRLPIi5v4NL27R3zqMxC0y8e7cbPKz1lSflVHDSCWMYGrG3A6oF5S8VXIZ4kuO-lISSJc0oMRveJP7V3Q5J4AhSaPbhc3819Iz2LKn-K6iyVAwsHWOmV2R53ulLYuFGNK3gViAxxa3hd7ha7U-OHwxt2Fbf01VSX6HgQ",
        "https://lh3.googleusercontent.com/aida-public/AB6AXuCe0YuiS9D6mjjv8fIb431-xQRvR5WNf2wgadfM4dTf4PR2Au2K8pA1FL6R9ZsmXi3zSyhIeKk-_ibbwHOjz_OWovkS0bj4JUskc8faDTEt_2Xa1V_jJIcdVF8cF3tzMdPqdTJJP-kXBNznOZYbatVQBpAbpUll3LGHV8bNcpiiPVxeT3cC7adHO3jlapNqwdAw5EH8Hc8wC6Y2De7Q2A5L7s_QnB8jeBFjNv4DunLorjhdWM8yEzU5myxmQB0dhJpHokpNEMKNnaw",
    ]

    cards: list[str] = []
    for index, item in enumerate(order_items_for_display(items)):
        name = html.escape(str(item.get("name", "Unnamed")))
        category = html.escape(str(item.get("category", "Unknown")))
        price = format_price(item.get("price"))
        stock = item.get("stock")
        image_src = image_pool[index % len(image_pool)]
        top_padding_class = " pt-8" if index % 2 == 1 else ""

        badge = ""
        if stock == 0:
            badge = (
                "<div class=\"absolute top-4 left-4 bg-tertiary-container px-3 py-1 rounded-full\">"
                "<span class=\"text-[10px] font-inter font-black text-on-tertiary tracking-widest uppercase\">Sold Out</span>"
                "</div>"
            )
        elif isinstance(stock, int) and stock <= 5:
            badge = (
                "<div class=\"absolute top-4 right-4 bg-surface-container-lowest/80 backdrop-blur-md px-3 py-1 rounded-full border border-white/5\">"
                "<span class=\"text-[10px] font-inter font-bold text-primary tracking-widest uppercase\">Low Stock</span>"
                "</div>"
            )

        cards.append(
            "\n".join(
                [
                    f"<div class=\"group relative flex flex-col{top_padding_class}\">",
                    "<div class=\"aspect-[4/5] bg-surface-container-high rounded-lg overflow-hidden relative mb-6 transition-transform duration-500 group-hover:scale-[1.02]\">",
                    f"<img alt=\"{name}\" class=\"w-full h-full object-cover\" src=\"{image_src}\"/>",
                    badge,
                    "</div>",
                    "<div class=\"flex flex-col gap-1 px-2\">",
                    f"<h3 class=\"font-plus-jakarta text-xl font-bold tracking-tight group-hover:text-primary transition-colors\">{name}</h3>",
                    "<div class=\"flex justify-between items-center\">",
                    f"<span class=\"font-inter text-sm font-semibold text-on-surface-variant\">{price}</span>",
                    f"<span class=\"font-inter text-[10px] text-outline uppercase tracking-tighter\">{category}</span>",
                    "</div>",
                    "</div>",
                    "</div>",
                ]
            )
        )

    if not cards:
        return (
            "<div class=\"col-span-2 text-center text-on-surface-variant py-16\">"
            "No products available. Use backend create option to add one."
            "</div>"
        )

    return "\n".join(cards)


def sync_frontend_products(items: list[dict[str, Any]]) -> None:
    if not os.path.exists(FRONTEND_FILE):
        return

    with open(FRONTEND_FILE, "r", encoding="utf-8") as file:
        html_content = file.read()

    start_index = html_content.find(PRODUCTS_START_MARKER)
    end_index = html_content.find(PRODUCTS_END_MARKER)

    if start_index == -1 or end_index == -1 or end_index <= start_index:
        log_message("Skipping frontend sync: product markers not found in product.html")
        return

    start_index += len(PRODUCTS_START_MARKER)
    products_html = "\n" + build_product_cards_html(items) + "\n"
    updated_html = html_content[:start_index] + products_html + html_content[end_index:]

    with open(FRONTEND_FILE, "w", encoding="utf-8") as file:
        file.write(updated_html)


def parse_value(value: str) -> Any:
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"

    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def parse_fields(field_values: list[str]) -> dict[str, Any]:
    fields: dict[str, Any] = {}

    for field_value in field_values:
        if "=" not in field_value:
            raise ValueError(f"Invalid field '{field_value}'. Use key=value format.")

        key, raw_value = field_value.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("Field name cannot be empty.")

        fields[key] = parse_value(raw_value.strip())

    return fields


def validate_create_payload(payload: dict[str, Any]) -> None:
    required_fields = ["name", "category", "price"]
    missing_fields = [field for field in required_fields if field not in payload]

    if missing_fields:
        raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")

    if not isinstance(payload["name"], str) or not payload["name"].strip():
        raise ValueError("name must be a non-empty string")

    if not isinstance(payload["category"], str) or not payload["category"].strip():
        raise ValueError("category must be a non-empty string")

    if not isinstance(payload["price"], (int, float)):
        raise ValueError("price must be numeric")


def create_record(payload: dict[str, Any]) -> dict[str, Any]:
    items = load_items()
    validate_create_payload(payload)

    payload["id"] = next_id(items)
    items.append(payload)
    save_items(items)
    sync_frontend_products(items)
    return payload


def update_record(item_id: int, updates: dict[str, Any]) -> dict[str, Any]:
    items = load_items()
    item = find_item(items, item_id)

    if item is None:
        raise SystemExit(f"Record with id={item_id} was not found.")

    updates.pop("id", None)
    if "price" in updates and not isinstance(updates["price"], (int, float)):
        raise ValueError("price must be numeric")

    item.update(updates)
    save_items(items)
    sync_frontend_products(items)
    return item


def delete_record(item_id: int) -> None:
    items = load_items()
    item = find_item(items, item_id)

    if item is None:
        raise SystemExit(f"Record with id={item_id} was not found.")

    updated_items = [existing for existing in items if existing.get("id") != item_id]
    normalize_item_ids(updated_items)
    save_items(updated_items)
    sync_frontend_products(updated_items)


def cmd_list(_: argparse.Namespace) -> None:
    items = load_items()
    print_items(items)


def cmd_get(args: argparse.Namespace) -> None:
    items = load_items()
    item = find_item(items, args.id)

    if item is None:
        raise SystemExit(f"Record with id={args.id} was not found.")

    print_item(item)


def cmd_create(args: argparse.Namespace) -> None:
    payload = parse_fields(args.fields)
    created = create_record(payload)

    log_message(f"Created record id={created['id']}")
    print_item(created)


def cmd_update(args: argparse.Namespace) -> None:
    updates = parse_fields(args.fields)
    updated = update_record(args.id, updates)

    log_message(f"Updated record id={args.id}")
    print_item(updated)


def cmd_delete(args: argparse.Namespace) -> None:
    delete_record(args.id)

    log_message(f"Deleted record id={args.id}")
    print(json.dumps({"message": "Deleted", "id": args.id}, indent=2))


def prompt_input(label: str, allow_empty: bool = False) -> str:
    while True:
        value = input(label).strip()
        if value or allow_empty:
            return value
        print("Input cannot be empty.")


def prompt_fields(required_message: str) -> dict[str, Any]:
    print(required_message)
    print("Enter fields as key=value pairs separated by spaces.")
    print("Example: name=Air Max category=Performance price=199 stock=10")
    raw_fields = prompt_input("Fields: ")
    return parse_fields(raw_fields.split())


def prompt_float(label: str, allow_empty: bool = False) -> float | None:
    while True:
        value = input(label).strip()
        if not value and allow_empty:
            return None
        try:
            return float(value)
        except ValueError:
            print("Please enter a numeric value.")


def prompt_int(label: str, allow_empty: bool = False) -> int | None:
    while True:
        value = input(label).strip()
        if not value and allow_empty:
            return None
        try:
            return int(value)
        except ValueError:
            print("Please enter a whole number.")


def prompt_create_payload() -> dict[str, Any]:
    print("Create a new record")
    print("Leave optional fields empty if you do not need them.")

    payload: dict[str, Any] = {
        "name": prompt_input("Name: "),
        "category": prompt_input("Category: "),
        "price": prompt_float("Price: "),
    }

    rating = prompt_float("Rating (optional): ", allow_empty=True)
    stock = prompt_int("Stock (optional): ", allow_empty=True)
    release_date = prompt_input("Release Date (optional, YYYY-MM-DD): ", allow_empty=True)
    colorway = prompt_input("Colorway (optional): ", allow_empty=True)

    if rating is not None:
        payload["rating"] = rating
    if stock is not None:
        payload["stock"] = stock
    if release_date:
        payload["releaseDate"] = release_date
    if colorway:
        payload["colorway"] = colorway

    return payload


def prompt_update_payload() -> dict[str, Any]:
    print("Update record")
    print("Press Enter to skip any field.")

    updates: dict[str, Any] = {}

    name = prompt_input("Name (optional): ", allow_empty=True)
    category = prompt_input("Category (optional): ", allow_empty=True)
    price = prompt_float("Price (optional): ", allow_empty=True)
    rating = prompt_float("Rating (optional): ", allow_empty=True)
    stock = prompt_int("Stock (optional): ", allow_empty=True)
    release_date = prompt_input("Release Date (optional, YYYY-MM-DD): ", allow_empty=True)
    colorway = prompt_input("Colorway (optional): ", allow_empty=True)

    if name:
        updates["name"] = name
    if category:
        updates["category"] = category
    if price is not None:
        updates["price"] = price
    if rating is not None:
        updates["rating"] = rating
    if stock is not None:
        updates["stock"] = stock
    if release_date:
        updates["releaseDate"] = release_date
    if colorway:
        updates["colorway"] = colorway

    if not updates:
        raise ValueError("No update fields provided.")

    return updates


def show_home_page() -> None:
    print("=" * 50)
    print("  Python CRUD Backend")
    print("=" * 50)
    print("1. List all records")
    print("2. Get record by id")
    print("3. Create record")
    print("4. Update record")
    print("5. Delete record")
    print("6. Exit")


def run_menu() -> None:
    while True:
        show_home_page()
        choice = prompt_input("Choose an option (1-6): ")

        try:
            if choice == "1":
                cmd_list(argparse.Namespace())
            elif choice == "2":
                record_id = int(prompt_input("Enter record id: "))
                cmd_get(argparse.Namespace(id=record_id))
            elif choice == "3":
                payload = prompt_create_payload()
                created = create_record(payload)
                log_message(f"Created record id={created['id']}")
                print_item(created)
            elif choice == "4":
                record_id = int(prompt_input("Enter record id: "))
                updates = prompt_update_payload()
                updated = update_record(record_id, updates)
                log_message(f"Updated record id={record_id}")
                print_item(updated)
            elif choice == "5":
                record_id = int(prompt_input("Enter record id: "))
                delete_record(record_id)
                log_message(f"Deleted record id={record_id}")
                print(json.dumps({"message": "Deleted", "id": record_id}, indent=2))
            elif choice == "6":
                print("Exiting...")
                break
            else:
                print("Invalid option. Please choose between 1 and 6.")
        except ValueError as error:
            print(f"Error: {error}")
        except SystemExit as error:
            print(error)
        print()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Terminal CRUD backend for local JSON data storage."
    )
    subparsers = parser.add_subparsers(dest="command")

    list_parser = subparsers.add_parser("list", help="List all records")
    list_parser.set_defaults(func=cmd_list)

    get_parser = subparsers.add_parser("get", help="Get one record by id")
    get_parser.add_argument("id", type=int, help="Record id")
    get_parser.set_defaults(func=cmd_get)

    create_parser = subparsers.add_parser("create", help="Create a new record")
    create_parser.add_argument(
        "fields",
        nargs="+",
        help="Fields in key=value format, for example: name=Shoes category=Sport price=120",
    )
    create_parser.set_defaults(func=cmd_create)

    update_parser = subparsers.add_parser("update", help="Update an existing record")
    update_parser.add_argument("id", type=int, help="Record id")
    update_parser.add_argument(
        "fields",
        nargs="+",
        help="Fields in key=value format, for example: price=149 stock=20",
    )
    update_parser.set_defaults(func=cmd_update)

    delete_parser = subparsers.add_parser("delete", help="Delete a record by id")
    delete_parser.add_argument("id", type=int, help="Record id")
    delete_parser.set_defaults(func=cmd_delete)

    return parser


def main() -> None:
    sync_frontend_products(load_items())

    existing_items = load_items()
    if existing_items:
        save_items(existing_items)
        sync_frontend_products(existing_items)

    parser = build_parser()
    args = parser.parse_args()

    if not getattr(args, "command", None):
        run_menu()
        return

    try:
        args.func(args)
    except ValueError as error:
        raise SystemExit(str(error))


if __name__ == "__main__":
    main()