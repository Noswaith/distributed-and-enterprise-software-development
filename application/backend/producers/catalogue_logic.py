"""Read-only catalogue workers against the existing producer database."""
from contextlib import closing
from datetime import date
from pathlib import Path
import json
import sqlite3
from logic import parse_date, CATEGORIES

JOB_TYPES = ('load-category', 'query-product-keywords', 'retrieve-product-details',
             'apply-product-sales-rules', 'check-stock', 'flag-out-of-stock')


def _rows(db_path):
    # Read-only prevents accidentally creating a second, empty database.
    uri = Path(db_path).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        rows = db.execute('SELECT product_id, details_json, quantity, available, listing_status, verification_status FROM products WHERE listing_status=? ORDER BY product_id', ('PUBLISHED',)).fetchall()
    products = []
    for pid, raw, qty, available, status, verification in rows:
        d = json.loads(raw)
        if d.get('organicClaimed') and verification != 'VERIFIED':
            continue
        products.append(dict(productId=str(pid), productName=d['productName'], description=d['description'],
                             category=d['category'], price=float(d['price']), quantity=qty,
                             availableFrom=d['availableFrom'], availableTo=d['availableTo'],
                             farmOrigin=d['farmOrigin'], available=bool(available),
                             organicClaimed=bool(d.get('organicClaimed')), verificationStatus=verification))
    return products


def _error():
    return {'catalogueOk': False, 'catalogueError': 'The catalogue could not be retrieved. Please try again later.',
            'productIds': [], 'results': [], 'resultsFound': False, 'inStock': False,
            'resultsCount': 0, 'resultsSummary': '', 'dataVerified': False}


def _summary(products):
    return '\n'.join(f"{p['productName']} — £{p['price']:.2f} | {p['quantity']} units | "
                     f"{'Available' if p.get('inStock') else 'Unavailable'} | {p['farmOrigin']}" for p in products)


def _result(products):
    return {'results': products, 'resultsFound': bool(products), 'resultsCount': len(products),
            'inStock': any(p.get('inStock', False) for p in products), 'resultsSummary': _summary(products)}


def handle(job_type, v, db_path, today=None):
    today = today or date.today()
    if job_type in ('load-category', 'query-product-keywords', 'retrieve-product-details'):
        # Preserve an upstream retrieval failure rather than masking it with an empty search.
        if job_type == 'retrieve-product-details' and v.get('catalogueOk') is False:
            return _error()
        try:
            products = _rows(db_path)
            if job_type == 'load-category':
                category = v.get('category')
                if category == 'Other':
                    category = 'Preserves and other'
                matches = [p for p in products if category in CATEGORIES and p['category'] == category]
            elif job_type == 'query-product-keywords':
                term = str(v.get('searchTerm') or '').strip().casefold()
                words = term.split()
                matches = [p for p in products if words and all(w in ' '.join(str(p[k]) for k in ('productName','description','category','farmOrigin')).casefold() for w in words)]
            else:
                ids = set(v.get('productIds') or [])
                matches = [p for p in products if p['productId'] in ids]
                return {'catalogueOk': True, 'catalogueError': '', 'dataVerified': False, **_result(matches)}
            return {'catalogueOk': True, 'catalogueError': '', 'productIds': [p['productId'] for p in matches],
                    'results': [], 'resultsFound': False, 'resultsCount': 0, 'resultsSummary': '', 'inStock': False, 'dataVerified': False}
        except (sqlite3.Error, ValueError, KeyError, TypeError, OSError):
            return _error()
    products = [dict(p) for p in v.get('results', [])]
    if job_type == 'apply-product-sales-rules':
        for p in products:
            # No discount engine is connected: preserve producer price.
            p['salesPrice'] = p['price']
        return {'results': products}
    if job_type == 'check-stock':
        for p in products:
            # No reservation subsystem yet: reserved quantity is assumed zero.
            p['reservedQuantity'] = 0
            p['netStock'] = p['quantity']
            p['withinSeason'] = parse_date(p['availableFrom']) <= today <= parse_date(p['availableTo'])
            p['inStock'] = bool(p['available'] and p['withinSeason'] and p['netStock'] > 0)
        return {'dataVerified': True, **_result(products)}
    if job_type == 'flag-out-of-stock':
        for p in products:
            p['availabilityLabel'] = 'Available' if p.get('inStock') else 'Unavailable'
        return _result(products)
    raise ValueError(f'Unknown catalogue job: {job_type}')
