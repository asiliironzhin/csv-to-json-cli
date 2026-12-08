import tempfile
import unittest
from pathlib import Path

from src.csv2json import CsvToJsonError, read_rows


class EdgeCasesTest(unittest.TestCase):
    def test_header_only_file_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('name,role\n', encoding='utf-8')
            self.assertEqual(read_rows(path), [])

    def test_empty_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('', encoding='utf-8')
            with self.assertRaisesRegex(CsvToJsonError, 'header row'):
                read_rows(path)

    def test_headers_are_trimmed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text(' name , role \nAda,engineer\n', encoding='utf-8')
            self.assertEqual(read_rows(path), [{'name': 'Ada', 'role': 'engineer'}])

    def test_empty_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('name,\nAda,engineer\n', encoding='utf-8')
            with self.assertRaisesRegex(CsvToJsonError, 'empty column'):
                read_rows(path)


if __name__ == '__main__':
    unittest.main()
