"""
CSV exports that are safe to open in a spreadsheet: a cell that starts with =, +, -, @, tab or carriage return is
prefixed with an apostrophe so Excel/LibreOffice show it as text instead of running it as a formula (CSV/formula
injection; collected post text is attacker-controlled).

    writer = safe_csv_writer(output)   # a csv.writer whose writerow() neutralises every cell
"""
import csv

_FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r")


def safe_cell(value):
    if isinstance(value, str) and value.startswith(_FORMULA_STARTS):
        return "'" + value
    return value


class _SafeWriter:
    def __init__(self, writer):
        self._writer = writer

    def writerow(self, row):
        return self._writer.writerow([safe_cell(v) for v in row])

    def writerows(self, rows):
        for row in rows:
            self.writerow(row)


def safe_csv_writer(output, **kwargs):
    return _SafeWriter(csv.writer(output, **kwargs))
