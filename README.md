# csv-to-json-cli

Converts a CSV file with a header row into a JSON array. Values remain strings, blank cells become empty strings, and duplicate or empty headers are rejected.

```bash
python -m src.csv2json rows.csv --out rows.json
```

Output is UTF-8 JSON; missing parent directories are created for `--out`.

Use `--indent 0` for compact output or omit `--out` to print to stdout. Run tests with `python -m unittest discover -s tests`.
