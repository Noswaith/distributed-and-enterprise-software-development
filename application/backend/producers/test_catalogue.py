import tempfile
import unittest
from pathlib import Path
from datetime import date
from logic import store_listing
from inventory_logic import record_update
from catalogue_logic import handle

TODAY = date(2026, 12, 6)

class TestCatalogue(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / 'products.sqlite3'
        for pid, name, qty, cat, pending in [('1','Apple',20,'Fruit and vegetables',False), ('2','Onion',0,'Fruit and vegetables',False), ('3','Strawberry',25,'Fruit and vegetables',True), ('4','Jam',5,'Preserves and other',False)]:
            d = dict(productName=name, description='Local produce', farmOrigin='Demo Farm', category=cat, price=1.2, quantity=qty, availableFrom='2026-01-01', availableTo='2027-12-31', organicClaimed=pending, certificationCode='DEMO-OFFLINE' if pending else '', verificationStatus='UNAVAILABLE' if pending else 'NOT_REQUIRED')
            store_listing(d,pid,self.db,pending=pending,today=TODAY)

    def run_search(self, term='', category=None):
        v = {'searchTerm': term, 'category': category}
        for task in [('load-category' if category else 'query-product-keywords'), 'retrieve-product-details', 'apply-product-sales-rules', 'check-stock']:
            v.update(handle(task,v,self.db,TODAY))
        if not v['inStock']:
            v.update(handle('flag-out-of-stock',v,self.db,TODAY))
        return v

    def test_search_case_insensitive(self):
        v=self.run_search('APPLE'); self.assertEqual(v['resultsCount'],1); self.assertTrue(v['inStock'])
    def test_browse(self):
        v=self.run_search(category='Fruit and vegetables'); self.assertEqual({p['productName'] for p in v['results']},{'Apple','Onion'})
    def test_pending_hidden(self):
        self.assertFalse(self.run_search('Strawberry')['resultsFound'])
    def test_zero_stock(self):
        v=self.run_search('onion'); self.assertTrue(v['resultsFound']); self.assertFalse(v['inStock']); self.assertIn('Unavailable',v['resultsSummary'])
    def test_no_matches(self):
        self.assertFalse(self.run_search('Dragonfruit')['resultsFound'])
    def test_empty_term(self):
        self.assertFalse(self.run_search('  ')['resultsFound'])
    def test_other_category(self):
        self.assertEqual(self.run_search(category='Other')['results'][0]['productName'],'Jam')
    def test_updated_stock(self):
        record_update(dict(productId='1',quantity=100,availableFrom='2026-01-01',availableTo='2027-12-31'),self.db,TODAY)
        self.assertEqual(self.run_search('apple')['results'][0]['quantity'],100)
    def test_expired_season(self):
        record_update(dict(productId='1',quantity=100,availableFrom='2026-01-01',availableTo='2026-11-30'),self.db,TODAY)
        self.assertFalse(self.run_search('apple')['inStock'])
    def test_missing_database(self):
        p=self.db.with_name('missing.sqlite3'); v=handle('query-product-keywords',{'searchTerm':'apple'},p,TODAY)
        self.assertFalse(v['catalogueOk']); self.assertFalse(p.exists()); self.assertFalse(handle('retrieve-product-details',v,p,TODAY)['catalogueOk'])
    def test_sql_literal(self):
        self.assertFalse(self.run_search("' OR 1=1 --")['resultsFound'])
    def test_price_unchanged(self):
        p=self.run_search('apple')['results'][0]; self.assertEqual(p['salesPrice'],p['price'])
