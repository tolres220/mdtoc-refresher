import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from src.mdtoc import main


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.path = Path(self.temp_dir.name) / 'README.md'

    def write_doc(self, text):
        self.path.write_text(text, encoding='utf-8')

    def test_check_stale_returns_one(self):
        self.write_doc('# Demo\n\n<!-- toc -->\n<!-- tocstop -->\n\n## Use\n')
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([str(self.path), '--check'])
        self.assertEqual(code, 1)
        self.assertIn('stale', output.getvalue())

    def test_check_current_returns_zero(self):
        self.write_doc(
            '# Demo\n\n<!-- toc -->\n- [Demo](#demo)\n  - [Use](#use)\n'
            '<!-- tocstop -->\n\n## Use\n'
        )
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([str(self.path), '--check'])
        self.assertEqual(code, 0)
        self.assertIn('current', output.getvalue())

    def test_update_writes_block(self):
        self.write_doc('# Demo\n\n<!-- toc -->\n<!-- tocstop -->\n\n## Use\n')
        with redirect_stdout(io.StringIO()):
            code = main([str(self.path)])
        self.assertEqual(code, 0)
        updated = self.path.read_text(encoding='utf-8')
        self.assertIn('  - [Use](#use)', updated)

    def test_missing_marker_returns_two(self):
        self.write_doc('# Demo\n')
        error = io.StringIO()
        with redirect_stderr(error):
            code = main([str(self.path)])
        self.assertEqual(code, 2)
        self.assertIn('missing marker', error.getvalue())
