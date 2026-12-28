import unittest

from src.mdtoc import parse_headings


class MaxLevelTests(unittest.TestCase):
    def test_deep_headings_are_skipped(self):
        headings = parse_headings('# Top\n## Mid\n### Deep\n', max_level=2)
        self.assertEqual([h.text for h in headings], ['Top', 'Mid'])
