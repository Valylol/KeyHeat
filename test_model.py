import unittest
from model import Counts, NAMES, ROWS


class KeyTests(unittest.TestCase):
    def setUp(self):
        self.keys = Counts()

    def tap(self, code):
        self.keys.update(code, True)
        self.keys.update(code, False)

    def test_empty(self):
        self.assertEqual(self.keys.stats(), (0, None, None))

    def test_layout(self):
        self.assertEqual(len(NAMES), 87)
        self.assertEqual(sum(bool(k) for row in ROWS for k, _, _ in row), 87)

    def test_repeat_and_chord(self):
        for code in (65, 65, 66, 65):
            self.keys.update(code, True)
        self.keys.update(65, False)
        self.tap(65)
        self.assertEqual(self.keys.stats(), (3, 65, 66))

    def test_ties_use_layout_order(self):
        self.tap(68)
        self.tap(65)
        self.assertEqual(self.keys.stats(), (2, 65, 65))

    def test_unsupported(self):
        self.tap(255)
        self.assertEqual(self.keys.stats()[0], 0)
