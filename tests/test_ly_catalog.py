import copy
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from ly_catalog import load_catalog, validate, render_catalog, FIELDS


class LyCatalogTest(unittest.TestCase):
    def test_audited_snapshot_metadata_only(self):
        data = load_catalog()
        self.assertEqual(len(data['items']), 308)
        self.assertEqual(len(data['sources']), 75)
        self.assertEqual(Counter(row['level'] for row in data['items']),
                         {'Hồ sơ chi tiết': 2, 'Nhiều dẫn nguồn': 149,
                          'Một dẫn nguồn': 75, 'Mã thư mục': 82})
        self.assertTrue(all(set(row) == FIELDS for row in data['items']))
        page = render_catalog(data)
        self.assertEqual(page.count('<tr id='), 308)
        self.assertNotIn('<audio', page)
        self.assertNotIn('<iframe', page)
        self.assertIn('Không khẳng định đủ 469', page)
        self.assertIn('01-ly-cay-bong/', page)
        self.assertIn('02-ly-con-sao-go-cong/', page)

    def test_reject_non_metadata_and_dangling_sources(self):
        for mutation in ('lyrics', 'bad_url', 'missing', 'duplicate'):
            data = copy.deepcopy(load_catalog())
            if mutation == 'lyrics':
                data['items'][0]['lyrics'] = 'placeholder'
            elif mutation == 'bad_url':
                data['sources'][next(iter(data['sources']))]['url'] = 'javascript:alert(1)'
            elif mutation == 'missing':
                data['items'][0]['src'] = ['S999']
            else:
                data['items'].append(data['items'][0])
            with self.assertRaises(ValueError):
                validate(data)
