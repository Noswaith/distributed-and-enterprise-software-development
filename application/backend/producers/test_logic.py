import unittest
import tempfile
import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import date
from logic import validate_product, verify_organic, store_listing

BASE = dict(productName='Apple', description='Local apples', category='Fruit and vegetables', price=1.2, quantity=10, availableFrom='2026-01-01', availableTo='2026-12-31', farmOrigin='Demo Farm', organicClaimed=False)
TODAY = date(2026, 12, 3)

class TestListing(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(validate_product(BASE)['detailsValid'])
    def test_missing_name(self):
        self.assertFalse(validate_product(dict(BASE, productName=''))['detailsValid'])
    def test_negative_price(self):
        self.assertFalse(validate_product(dict(BASE, price=-1))['detailsValid'])
    def test_bad_quantity(self):
        for quantity in [-1, 1.5, True, 'NaN']:
            with self.subTest(quantity=quantity):
                self.assertFalse(validate_product(dict(BASE, quantity=quantity))['detailsValid'])
    def test_zero_stock_valid(self):
        self.assertTrue(validate_product(dict(BASE, quantity=0))['detailsValid'])
    def test_bad_dates(self):
        self.assertFalse(validate_product(dict(BASE, availableFrom='2027-01-01'))['detailsValid'])
        self.assertFalse(validate_product(dict(BASE, availableFrom='bad'))['detailsValid'])
    def test_organic_requires_code(self):
        self.assertFalse(validate_product(dict(BASE, organicClaimed=True))['detailsValid'])
    def test_demo_verification(self):
        for code, status in [('DEMO-VALID','VERIFIED'), ('DEMO-OFFLINE','UNAVAILABLE'), ('wrong','REJECTED')]:
            with self.subTest(code=code):
                self.assertEqual(verify_organic({'certificationCode': code})['verificationStatus'], status)
    def test_publish_retry(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder)/'test.sqlite3'
            v = BASE | validate_product(BASE)
            a = store_listing(v, '123', db, today=TODAY)
            b = store_listing(v, '123', db, today=TODAY)
            self.assertEqual(a,b)
            self.assertTrue(a['available'])
            with closing(sqlite3.connect(db)) as con:
                self.assertEqual(con.execute('SELECT count(*) FROM products').fetchone()[0], 1)
    def test_unavailable(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder)/'test.sqlite3'
            self.assertFalse(store_listing(dict(BASE, quantity=0), '1', db, today=TODAY)['available'])
            self.assertFalse(store_listing(dict(BASE, availableTo='2026-11-30'), '2', db, today=TODAY)['available'])
    def test_pending(self):
        with tempfile.TemporaryDirectory() as folder:
            v = dict(BASE, organicClaimed=True, certificationCode='DEMO-OFFLINE', verificationStatus='UNAVAILABLE')
            result = store_listing(v, '1', Path(folder)/'test.sqlite3', pending=True, today=TODAY)
            self.assertFalse(result['available'])
            self.assertEqual(result['listingStatus'], 'PENDING_VERIFICATION')
    def test_unverified_cannot_publish(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                store_listing(dict(BASE, organicClaimed=True, certificationCode='wrong'), '1', Path(folder)/'test.sqlite3', today=TODAY)

if __name__ == '__main__':
    unittest.main()
