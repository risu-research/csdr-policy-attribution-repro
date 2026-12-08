import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('visibility_replay', ROOT / 'visibility/replay.py')
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


class VisibilityTests(unittest.TestCase):
    def test_reference(self):
        replay.verify(ROOT / 'visibility/observations.csv')

    def test_invalid_observations(self):
        mutations = [
            ('missing', lambda r: r.pop()),
            ('duplicate', lambda r: r.__setitem__(0, r[1].copy())),
            ('hash', lambda r: r[0].__setitem__('source_sha256', '0' * 64)),
            ('coverage', lambda r: r[0].__setitem__('policy_paragraphs_covered', '0')),
            ('rectangle', lambda r: r[0].__setitem__('rect_count', '1')),
            ('area', lambda r: r[0].__setitem__('positive_area', 'True')),
            ('ancestor', lambda r: r[22].__setitem__('display_none_ancestor', 'False')),
            ('script', lambda r: r[1].__setitem__('script_errors', '0')),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as d:
                rows = replay.read_rows(ROOT / 'visibility/observations.csv')
                mutate(rows)
                path = Path(d) / 'observations.csv'
                with path.open('w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=replay.FIELDS)
                    writer.writeheader()
                    writer.writerows(rows)
                with self.assertRaises(ValueError):
                    replay.verify(path)
