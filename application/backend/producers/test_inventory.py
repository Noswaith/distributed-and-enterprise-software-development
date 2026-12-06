import unittest
import tempfile
import sqlite3
import json
from pathlib import Path
from contextlib import closing
from datetime import date
from logic import store_listing
from inventory_logic import record_update, set_availability
from test_logic import BASE

TODAY = date(2026,12,6)
PID = '4503599684391268'

class TestInventory(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name)/'test.sqlite3'
        store_listing(dict(BASE, quantity=20), PID, self.db, today=TODAY)
        self.v = dict(productId=PID, quantity=100, availableFrom='2026-01-01', availableTo='2027-12-31')

    def update(self, **changes):
        return record_update(self.v | changes, self.db, TODAY)

    def row(self):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute('SELECT details_json, quantity, within_season, available, listing_status, verification_status FROM products WHERE product_id=?', (PID,)).fetchone()

    def test_zero(self):
        r = self.update(quantity=0)
        self.assertEqual((r['quantity'],r['withinSeason'],r['available']), (0,True,False))
        self.assertFalse(set_availability(self.v, self.db, TODAY)['available'])

    def test_replenish(self):
        self.update(quantity=0)
        self.assertTrue(self.update()['available'])
        self.assertTrue(set_availability(self.v, self.db, TODAY)['available'])

    def test_expired(self):
        r = self.update(availableTo='2026-11-30')
        self.assertFalse(r['withinSeason'])
        self.assertFalse(r['available'])

    def test_future(self):
        self.assertFalse(self.update(availableFrom='2027-01-01')['available'])

    def test_restore(self):
        self.update(availableTo='2026-11-30')
        self.assertTrue(self.update()['available'])

    def test_invalid_quantity(self):
        for qty in [-1, 1.5, True, 'NaN', 2**63]:
            self.assertFalse(self.update(quantity=qty)['inventoryValid'])
        self.assertEqual(self.row()[1],20)

    def test_invalid_dates(self):
        self.assertFalse(self.update(availableFrom='bad')['inventoryValid'])
        self.assertFalse(self.update(availableFrom='2028-01-01')['inventoryValid'])
        self.assertEqual(self.row()[1],20)

    def test_unknown_id(self):
        self.assertFalse(self.update(productId='missing')['inventoryValid'])

    def test_pending(self):
        store_listing(dict(BASE, organicClaimed=True, certificationCode='DEMO-OFFLINE', verificationStatus='UNAVAILABLE'), 'pending', self.db, pending=True, today=TODAY)
        self.assertFalse(self.update(productId='pending')['inventoryValid'])
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT available FROM products WHERE product_id='pending'").fetchone()[0],0)

    def test_json_and_columns(self):
        self.update()
        row=self.row()
        data=json.loads(row[0])
        self.assertEqual((data['quantity'],data['availableTo'],row[1:]), (100,'2027-12-31',(100,1,1,'PUBLISHED','NOT_REQUIRED')))
        self.assertEqual(data['productName'],'Apple')

    def test_repeat_update(self):
        self.assertEqual(self.update(), self.update())
        self.assertEqual(self.row()[1],100)

    def test_final_worker_uses_current_stock(self):
        self.update()
        self.update(quantity=0)
        self.assertFalse(set_availability(self.v,self.db,TODAY)['available'])

if __name__ == '__main__':
    unittest.main()
