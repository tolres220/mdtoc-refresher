import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.mdtoc import main


class CustomMarkerTests(unittest.TestCase):
    def test_custom_markers_are_refreshed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.md'
            path.write_text(
                '# Notes\n\n<!-- begin toc -->\n<!-- end toc -->\n\n## Topic\n',
                encoding='utf-8',
            )
            output = io.StringIO()
            with redirect_stdout(output):
                code = main([
                    str(path),
                    '--start-marker',
                    '<!-- begin toc -->',
                    '--end-marker',
                    '<!-- end toc -->',
                ])
            self.assertEqual(code, 0)
            text = path.read_text(encoding='utf-8')
            self.assertIn('  - [Topic](#topic)', text)
