from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from recreation import snapshot


class RecreationTests(unittest.TestCase):
    def test_duplicate_polygons_count_one_site_and_conflicts_fail(self):
        p = {'FOREST_FILE_ID':'REC0123','PROJECT_NAME':'A Creek','GEOGRAPHIC_DISTRICT_NAME':'Nadina','DEFINED_CAMPSITES':3}
        data = {'features':[{'properties':p},{'properties':dict(p)}],'numberMatched':2,'numberReturned':2}
        self.assertEqual(snapshot(data,'2026-11-30')['sites'],[['REC0123','A Creek','Nadina',3]])
        data['features'][1]['properties']['DEFINED_CAMPSITES'] = 6
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            snapshot(data,'2026-11-30')

    def test_server_truncation_fails(self):
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            snapshot({'features':[],'numberMatched':1200,'numberReturned':0},'2026-11-30')
