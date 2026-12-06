"""Business rules for the existing Sprint 2 product-listing BPMN."""
from datetime import date
from decimal import Decimal, InvalidOperation
import json
import sqlite3
from contextlib import closing

CATEGORIES = {"Fruit and vegetables", "Meat and poultry", "Dairy and eggs", "Bakery", "Preserves and other"}
FIELDS = ("productName", "description", "category", "price", "quantity", "availableFrom", "availableTo", "farmOrigin", "harvestDate", "bestBefore", "allergenDetails", "organicClaimed", "certificationCode")


def parse_date(value):
    if not isinstance(value, str):
        raise ValueError("Date must be YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Date must be YYYY-MM-DD")
    return parsed


def number(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not a number")
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError("Number must be finite")
    return result


def validate_product(v):
    errors = []
    for key in ("productName", "description", "farmOrigin"):
        if not isinstance(v.get(key), str) or not v[key].strip():
            errors.append(f"{key} is required")
    if not isinstance(v.get("category"), str) or v["category"] not in CATEGORIES:
        errors.append("Select a valid category")
    try:
        if number(v.get("price")) <= 0:
            raise ValueError()
    except (InvalidOperation, ValueError):
        errors.append("Price must be positive")
    try:
        quantity = number(v.get("quantity"))
        if quantity < 0 or quantity != quantity.to_integral_value():
            raise ValueError()
    except (InvalidOperation, ValueError):
        errors.append("Quantity must be a non-negative whole number")
    try:
        if parse_date(v.get("availableFrom")) > parse_date(v.get("availableTo")):
            errors.append("Available from must precede or equal available until")
    except ValueError:
        errors.append("Availability dates must use YYYY-MM-DD")
    for key in ("harvestDate", "bestBefore"):
        if v.get(key) not in (None, ""):
            try:
                parse_date(v[key])
            except ValueError:
                errors.append(f"{key} must use YYYY-MM-DD")
    organic = v.get("organicClaimed", False)
    if not isinstance(organic, bool):
        errors.append("Organic claim must be true or false")
    if organic is True and (not isinstance(v.get("certificationCode"), str) or not v["certificationCode"].strip()):
        errors.append("Organic claim requires a certification code")
    return {"detailsValid": not errors, "validationErrors": "; ".join(errors), "organicClaimed": organic is True, "verificationStatus": "NOT_CHECKED" if organic is True else "NOT_REQUIRED"}


def verify_organic(v):
    """DEMO ONLY: exact fixture codes, not a real certification service."""
    code = str(v.get("certificationCode", "")).strip().upper()
    status = {"DEMO-VALID": "VERIFIED", "DEMO-OFFLINE": "UNAVAILABLE"}.get(code, "REJECTED")
    message = {"VERIFIED": "", "UNAVAILABLE": "Demo verification service unavailable", "REJECTED": "Demo certification code rejected"}[status]
    return {"verificationStatus": status, "validationErrors": message}


def store_listing(v, process_key, db_path, pending=False, today=None):
    if not validate_product(v)["detailsValid"]:
        raise ValueError("Cannot store an invalid listing")
    if v.get("organicClaimed") is True:
        expected = "UNAVAILABLE" if pending else "VERIFIED"
        if v.get("verificationStatus") != expected:
            raise ValueError("Unexpected certification status")
    elif pending:
        raise ValueError("Cannot record pending verification for a non-organic listing")
    today = today or date.today()
    quantity = int(number(v["quantity"]))
    within_season = parse_date(v["availableFrom"]) <= today <= parse_date(v["availableTo"])
    status = "PENDING_VERIFICATION" if pending else "PUBLISHED"
    available = not pending and quantity > 0 and within_season
    product_id = str(process_key)  # stable on retries within this process instance
    if not product_id or process_key is None:
        raise ValueError("Process instance key is required")
    data = {key: v.get(key) for key in FIELDS}
    data["quantity"] = quantity
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS products (
            product_id TEXT PRIMARY KEY, details_json TEXT NOT NULL,
            quantity INTEGER NOT NULL, within_season INTEGER NOT NULL,
            available INTEGER NOT NULL, listing_status TEXT NOT NULL,
            verification_status TEXT NOT NULL)""")
        db.execute("""INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(product_id) DO NOTHING""",
            (product_id, json.dumps(data), quantity, within_season, available, status,
             v.get("verificationStatus", "NOT_REQUIRED")))
        stored = db.execute("SELECT quantity, within_season, available, listing_status FROM products WHERE product_id=?", (product_id,)).fetchone()
    return {"productId": product_id, "quantity": stored[0], "withinSeason": bool(stored[1]), "available": bool(stored[2]), "listingStatus": stored[3]}


def handle(job_type, variables, process_key, db_path):
    if job_type == "s2-validate-product":
        return validate_product(variables)
    if job_type == "s2-verify-organic":
        return verify_organic(variables)
    if job_type == "s2-publish-product":
        return store_listing(variables, process_key, db_path)
    if job_type == "s2-record-pending":
        return store_listing(variables, process_key, db_path, pending=True)
    raise ValueError(f"Unknown job type: {job_type}")


JOB_TYPES = ("s2-validate-product", "s2-verify-organic", "s2-publish-product", "s2-record-pending")
