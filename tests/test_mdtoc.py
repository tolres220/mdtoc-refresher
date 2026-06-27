import unittest

from src.mdtoc import Heading, TocError, build_toc_body, parse_headings, refresh_toc, slugify


class SlugifyTests(unittest.TestCase):
    def test_basic_slug(self):
        self.assertEqual(slugify('Quick Start!'), 'quick-start')

    def test_empty_slug_falls_back(self):
        self.assertEqual(slugify('***'), 'section')


class HeadingTests(unittest.TestCase):
    def test_code_fences_are_ignored(self):
        text = '# Title\n\n```python\n## Not a heading\n```\n\n## Quick Start\n'
        headings = parse_headings(text)
        self.assertEqual([h.text for h in headings], ['Title', 'Quick Start'])

    def test_duplicate_slugs_get_numbers(self):
        text = '# Title\n\n## Notes\n## Notes\n'
        headings = parse_headings(text)
        self.assertEqual([h.slug for h in headings], ['title', 'notes', 'notes-1'])

    def test_max_level_filters_deep_headings(self):
        headings = parse_headings('# Top\n## Mid\n### Deep\n', max_level=2)
        self.assertEqual([h.text for h in headings], ['Top', 'Mid'])


class RenderTests(unittest.TestCase):
    def test_body_indents_by_level(self):
        headings = [
            Heading(1, 'Title', 'title', 1),
            Heading(2, 'Quick Start', 'quick-start', 3),
        ]
        self.assertEqual(
            build_toc_body(headings),
            ['- [Title](#title)', '  - [Quick Start](#quick-start)'],
        )


class RefreshTests(unittest.TestCase):
    def test_refresh_replaces_old_block(self):
        text = '# Demo\n\n<!-- toc -->\nold text\n<!-- tocstop -->\n\n## Use\n'
        result = refresh_toc(text)
        self.assertTrue(result.changed)
        self.assertIn('  - [Use](#use)', result.updated)
        self.assertNotIn('old text', result.updated)
        self.assertFalse(refresh_toc(result.updated).changed)

    def test_missing_marker_raises(self):
        with self.assertRaises(TocError):
            refresh_toc('# Demo\n')
