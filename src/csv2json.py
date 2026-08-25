'''Convert CSV files with a header row into JSON arrays.'''

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Iterable, Sequence


class CsvToJsonError(Exception):
    '''Raised when the input CSV cannot be converted.'''


def read_rows(path: Path) -> list[dict[str, str]]:
    '''Read a CSV file and return a list of row mappings.'''
    try:
        handle = path.open('r', encoding='utf-8-sig', newline='')
    except FileNotFoundError as exc:
        raise CsvToJsonError(f'input file not found: {path}') from exc

    with handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames
        if not fieldnames:
            raise CsvToJsonError('CSV file must include a header row')
        if any(not name or not name.strip() for name in fieldnames):
            raise CsvToJsonError('CSV header contains an empty column name')
        normalized = [name.strip() for name in fieldnames]
        if len(set(normalized)) != len(normalized):
            raise CsvToJsonError('CSV header contains duplicate column names')
        reader.fieldnames = normalized

        rows: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise CsvToJsonError(
                    f'row {line_number} has more fields than the header'
                )
            rows.append({name: (row.get(name) or '') for name in normalized})
    return rows


def render_json(rows: Iterable[dict[str, str]], indent: int = 2) -> str:
    '''Serialize rows as a JSON array.'''
    return json.dumps(list(rows), indent=indent, ensure_ascii=False) + '\n'


def convert_file(
    input_path: Path,
    output_path: Path | None,
    indent: int = 2,
) -> str:
    '''Convert input_path and optionally write the JSON text to output_path.'''
    text = render_json(read_rows(input_path), indent=indent)
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(text, encoding='utf-8')
    return text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='csv2json',
        description='Convert a CSV file with a header row into a JSON array.',
    )
    parser.add_argument('input', type=Path, help='CSV file to read')
    parser.add_argument(
        '--out',
        type=Path,
        default=None,
        help='JSON file to write; prints to stdout when omitted',
    )
    parser.add_argument(
        '--indent',
        type=int,
        default=2,
        help='spaces used for JSON indentation (default: 2)',
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        text = convert_file(args.input, args.out, args.indent)
    except (CsvToJsonError, OSError) as exc:
        print(f'csv2json: {exc}', file=sys.stderr)
        return 2
    if args.out is None:
        sys.stdout.write(text)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
