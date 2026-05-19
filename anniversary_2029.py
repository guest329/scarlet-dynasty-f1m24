"""
anniversary_2029.py — Ferrari's 100th Anniversary livery easter egg.

Ferrari was founded in 1929. In 2029, they unveil a one-year-only
commemorative livery: a lighter, golden-tinged red (#E94560). This
script flips Ferrari's `Teams_Colours.Colour` to the centenary value,
or restores classic red with `--restore`.

Run against an end-of-2028 unpacked main.db. Repack with savefile_codec.py
afterward.

Usage:
    python anniversary_2029.py unpacked/main.db          # apply centenary
    python anniversary_2029.py unpacked/main.db --restore # back to classic

Part of the Scarlet Dynasty mod (GPL-3.0).
"""

from __future__ import annotations
import pathlib
import sqlite3
import sys

FERRARI_TEAM_ID = 1
CLASSIC_FERRARI_RED = 0xFFE8002D
CENTENARY_RED       = 0xFFE94560   # lighter red with rose-gold warmth


def apply(db_path: pathlib.Path, restore: bool = False) -> None:
    colour = CLASSIC_FERRARI_RED if restore else CENTENARY_RED
    label  = "classic red (restored)" if restore else "centenary #E94560"
    con = sqlite3.connect(db_path, isolation_level=None)
    try:
        con.execute("PRAGMA journal_mode = MEMORY;")
        con.execute("BEGIN;")
        cur = con.cursor()
        cur.execute("UPDATE Teams_Colours SET Colour = ? WHERE TeamID = ?;",
                    (colour, FERRARI_TEAM_ID))
        con.execute("COMMIT;")
        print(f"Ferrari livery set to {label}.")
    finally:
        con.close()


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        sys.stderr.write(
            "Usage: python anniversary_2029.py <main.db> [--restore]\n"
        )
        return 2
    restore = "--restore" in argv[2:]
    apply(pathlib.Path(argv[1]), restore=restore)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
