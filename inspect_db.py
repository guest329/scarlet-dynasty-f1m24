"""
inspect_db.py — read-only F1M24 save-DB schema dumper

Opens a SQLite database in immutable mode (no writes possible, not even
journal files) and writes a comprehensive schema + sample-row dump to
schema_dump.txt next to the input.

Usage:
    python inspect_db.py <path-to-main.db> [out_file]

Default out_file: schema_dump.txt in the current directory.

Designed for the Scarlet Dynasty workflow: after unpacking a .sav with
savefile_codec.py, run this against unpacked/main.db to find the real
table and column names needed to fill in scarlet_dynasty.py's SCHEMA dict.
"""

from __future__ import annotations

import pathlib
import sqlite3
import sys


SAMPLE_ROWS_PER_TABLE = 3
INTERESTING_KEYWORDS = (
    "team", "driver", "staff", "car", "part", "race",
    "result", "standing", "championship", "season", "record",
)


def _open_readonly(db_path: pathlib.Path) -> sqlite3.Connection:
    """Open SQLite in immutable mode so we cannot accidentally write."""
    uri = f"file:{db_path.as_posix()}?immutable=1"
    return sqlite3.connect(uri, uri=True)


def _all_tables(con: sqlite3.Connection) -> list[str]:
    return [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type='table' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name;"
    )]


def _table_info(con: sqlite3.Connection, table: str):
    # PRAGMA table_info: (cid, name, type, notnull, dflt_value, pk)
    return list(con.execute(f"PRAGMA table_info('{table}');"))


def _row_count(con: sqlite3.Connection, table: str) -> int:
    return con.execute(f"SELECT COUNT(*) FROM '{table}';").fetchone()[0]


def _sample_rows(con: sqlite3.Connection, table: str, n: int):
    return list(con.execute(f"SELECT * FROM '{table}' LIMIT {int(n)};"))


def _is_interesting(name: str) -> bool:
    low = name.lower()
    return any(k in low for k in INTERESTING_KEYWORDS)


def dump(db_path: pathlib.Path, out_path: pathlib.Path) -> None:
    con = _open_readonly(db_path)
    try:
        tables = _all_tables(con)
        with out_path.open("w", encoding="utf-8") as f:
            f.write(f"# Schema dump of {db_path}\n")
            f.write(f"# Tables: {len(tables)}\n\n")

            # Section 1: a flat index for quick searching.
            f.write("=" * 72 + "\n")
            f.write("INDEX (all tables, alphabetical)\n")
            f.write("=" * 72 + "\n")
            for t in tables:
                marker = " *" if _is_interesting(t) else "  "
                try:
                    rc = _row_count(con, t)
                except sqlite3.DatabaseError:
                    rc = -1
                f.write(f"{marker} {t}  ({rc} rows)\n")
            f.write("\n  * = name contains a Scarlet-Dynasty keyword "
                    f"({', '.join(INTERESTING_KEYWORDS)})\n\n")

            # Section 2: full per-table schema + samples.
            f.write("=" * 72 + "\n")
            f.write("PER-TABLE SCHEMA + SAMPLE ROWS\n")
            f.write("=" * 72 + "\n\n")
            for t in tables:
                f.write("-" * 72 + "\n")
                f.write(f"TABLE: {t}\n")
                try:
                    rc = _row_count(con, t)
                except sqlite3.DatabaseError as e:
                    f.write(f"  (row count failed: {e})\n\n")
                    continue
                f.write(f"  rows: {rc}\n")
                info = _table_info(con, t)
                f.write("  columns:\n")
                for (cid, name, typ, notnull, default, pk) in info:
                    flags = []
                    if pk:
                        flags.append(f"PK{pk}")
                    if notnull:
                        flags.append("NOT NULL")
                    if default is not None:
                        flags.append(f"DEFAULT {default!r}")
                    flag_str = f"  [{', '.join(flags)}]" if flags else ""
                    f.write(f"    {cid:>3}  {name!r:<40}  {typ}{flag_str}\n")
                if rc > 0:
                    f.write(f"  sample (up to {SAMPLE_ROWS_PER_TABLE}):\n")
                    try:
                        rows = _sample_rows(con, t, SAMPLE_ROWS_PER_TABLE)
                    except sqlite3.DatabaseError as e:
                        f.write(f"    (sample failed: {e})\n")
                        rows = []
                    col_names = [c[1] for c in info]
                    for row in rows:
                        for cn, val in zip(col_names, row):
                            preview = repr(val)
                            if len(preview) > 200:
                                preview = preview[:200] + "...<truncated>"
                            f.write(f"    {cn} = {preview}\n")
                        f.write("    ---\n")
                f.write("\n")

        print(f"wrote {out_path}  ({len(tables)} tables)")
    finally:
        con.close()


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        sys.stderr.write("Usage: python inspect_db.py <main.db> [out_file]\n")
        return 2
    db_path = pathlib.Path(argv[1])
    if not db_path.is_file():
        sys.stderr.write(f"not a file: {db_path}\n")
        return 1
    out_path = pathlib.Path(argv[2]) if len(argv) > 2 else pathlib.Path("schema_dump.txt")
    dump(db_path, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
