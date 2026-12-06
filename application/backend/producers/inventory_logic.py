"""Inventory update workers for G43. Uses the existing products table."""
from contextlib import closing
from datetime import date
from decimal import InvalidOperation
import json
import sqlite3
from logic import number, parse_date

JOB_TYPES = ('record-inventory-update', 'set-product-available', 'set-product-unavailable')


def _id(v):
    value = v.get('productId')
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Enter the product ID as text')
    return value.strip()


def _eligible(row, today):
    details = json.loads(row[0])
    within = parse_date(details['availableFrom']) <= today <= parse_date(details['availableTo'])
    published = row[2] == 'PUBLISHED'
    certified = not details.get('organicClaimed', False) or row[3] == 'VERIFIED'
    return within, bool(within and row[1] > 0 and published and certified)


def _get(db, product_id):
    return db.execute('SELECT details_json, quantity, listing_status, verification_status FROM products WHERE product_id=?', (product_id,)).fetchone()


def _result(product_id, quantity, within, available):
    return {'productId': product_id, 'quantity': quantity, 'withinSeason': within,
            'available': available, 'inventoryValid': True, 'inventoryErrors': '',
            'inventoryStatus': 'AVAILABLE' if available else 'UNAVAILABLE'}


def record_update(v, db_path, today=None):
    today = today or date.today()
    try:
        product_id = _id(v)
        qty = number(v.get('quantity'))
        if qty < 0 or qty != qty.to_integral_value() or qty > 2**63-1:
            raise ValueError('Quantity must be a non-negative whole number within SQLite limits')
        qty = int(qty)
        start, end = parse_date(v.get('availableFrom')), parse_date(v.get('availableTo'))
        if start > end:
            raise ValueError('Available from must precede or equal available until')
    except (ValueError, InvalidOperation) as e:
        return {'inventoryValid': False, 'inventoryErrors': str(e) or 'Invalid quantity or date'}
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        row = _get(db, product_id)
        if row is None or row[2] != 'PUBLISHED':
            return {'inventoryValid': False, 'inventoryErrors': 'Product not found or not published'}
        details = json.loads(row[0])
        details.update(quantity=qty, availableFrom=start.isoformat(), availableTo=end.isoformat())
        data = json.dumps(details)
        within, available = _eligible((data, qty, row[2], row[3]), today)
        # Keep both representations and the availability flag consistent atomically.
        db.execute('UPDATE products SET details_json=?, quantity=?, within_season=?, available=? WHERE product_id=?',
                   (data, qty, within, available, product_id))
        return _result(product_id, qty, within, available)


def set_availability(v, db_path, today=None):
    """Confirm current eligibility, rather than blindly overwriting a newer stock update."""
    today = today or date.today()
    product_id = _id(v)
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        row = _get(db, product_id)
        if row is None or row[2] != 'PUBLISHED':
            raise ValueError('Product not found or not published')
        within, available = _eligible(row, today)
        db.execute('UPDATE products SET within_season=?, available=? WHERE product_id=?', (within, available, product_id))
        return _result(product_id, row[1], within, available)


def handle(job_type, variables, db_path):
    if job_type == 'record-inventory-update':
        return record_update(variables, db_path)
    if job_type in ('set-product-available', 'set-product-unavailable'):
        return set_availability(variables, db_path)
    raise ValueError(f'Unknown inventory job type: {job_type}')
