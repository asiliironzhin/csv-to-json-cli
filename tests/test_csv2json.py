import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from src.csv2json import CsvToJsonError, convert_file, main, read_rows, render_json


class ReadRowsTest(unittest.TestCase):
    def test_reads_header_and_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('name,role\nAda,engineer\nGrace,admiral\n', encoding='utf-8')
            self.assertEqual(
                read_rows(path),
                [
                    {'name': 'Ada', 'role': 'engineer'},
                    {'name': 'Grace', 'role': 'admiral'},
                ],
            )

    def test_blank_cells_become_empty_strings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('name,role\nAda,\n', encoding='utf-8')
            self.assertEqual(read_rows(path), [{'name': 'Ada', 'role': ''}])

    def test_short_rows_are_padded(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('name,role\nAda\n', encoding='utf-8')
            self.assertEqual(read_rows(path), [{'name': 'Ada', 'role': ''}])

    def test_duplicate_headers_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('name,name\nAda,engineer\n', encoding='utf-8')
            with self.assertRaisesRegex(CsvToJsonError, 'duplicate'):
                read_rows(path)

    def test_extra_fields_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('name\nAda,engineer\n', encoding='utf-8')
            with self.assertRaisesRegex(CsvToJsonError, 'more fields'):
                read_rows(path)

    def test_utf8_bom_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_bytes(b'\xef\xbb\xbfname,role\nAda,engineer\n')
            self.assertEqual(read_rows(path), [{'name': 'Ada', 'role': 'engineer'}])


class RenderJsonTest(unittest.TestCase):
    def test_renders_array_with_newline(self):
        rows = [{'name': 'Ada', 'role': 'engineer'}]
        text = render_json(rows)
        self.assertTrue(text.endswith('\n'))
        self.assertEqual(json.loads(text), rows)


class ConvertFileTest(unittest.TestCase):
    def test_writes_output_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'rows.csv'
            target = Path(tmp) / 'nested' / 'rows.json'
            source.write_text('name\nAda\n', encoding='utf-8')
            convert_file(source, target, indent=2)
            self.assertEqual(
                json.loads(target.read_text(encoding='utf-8')),
                [{'name': 'Ada'}],
            )

    def test_returns_text_when_no_output_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'rows.csv'
            source.write_text('name\nAda\n', encoding='utf-8')
            text = convert_file(source, None, indent=0)
            self.assertEqual(json.loads(text), [{'name': 'Ada'}])


class MainTest(unittest.TestCase):
    def test_cli_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'rows.csv'
            target = Path(tmp) / 'rows.json'
            source.write_text('name,role\nAda,engineer\n', encoding='utf-8')
            self.assertEqual(main([str(source), '--out', str(target)]), 0)
            self.assertEqual(
                json.loads(target.read_text(encoding='utf-8')),
                [{'name': 'Ada', 'role': 'engineer'}],
            )

    def test_cli_prints_to_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'rows.csv'
            source.write_text('name\nAda\n', encoding='utf-8')
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([str(source)]), 0)
            self.assertEqual(json.loads(output.getvalue()), [{'name': 'Ada'}])

    def test_cli_reports_missing_file(self):
        error = StringIO()
        with redirect_stderr(error):
            self.assertEqual(main(['missing.csv']), 2)
        self.assertIn('not found', error.getvalue())


if __name__ == '__main__':
    unittest.main()
