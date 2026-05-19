"""
post_2024_patch.py — run this on your end-of-2024 save to convert
Hamilton from a (retired) driver into a proper Ferrari Team Principal.

Why this script exists:
Staff_Contracts doesn't carry a StaffType column, so the main mod can
reserve Hamilton's future TP contract but can't flip his role. After
Hamilton retires end of 2024, his Staff_GameData.StaffType is still 0
(driver). This script flips it to 4 (Team Principal) and clears the
Retired flag so the game treats his Ferrari TP contract as active.

Usage:
    python savefile_codec.py unpack end_of_2024.sav unpacked/
    python post_2024_patch.py unpacked/main.db
    python savefile_codec.py repack unpacked/ promoted.sav

Part of the Scarlet Dynasty mod (GPL-3.0).
"""

from __future__ import annotations
import pathlib
import sqlite3
import sys

HAMILTON_ID = 1
NEW_STAFF_TYPE = 4   # Team Principal


def apply(db_path: pathlib.Path) -> None:
    con = sqlite3.connect(db_path, isolation_level=None)
    try:
        con.execute("PRAGMA journal_mode = MEMORY;")
        con.execute("BEGIN;")
        cur = con.cursor()
        cur.execute(
            "UPDATE Staff_GameData SET StaffType = ?, Retired = 0 WHERE StaffID = ?;",
            (NEW_STAFF_TYPE, HAMILTON_ID),
        )
        affected = cur.rowcount
        con.execute("COMMIT;")
        print(f"Hamilton (StaffID={HAMILTON_ID}) → StaffType={NEW_STAFF_TYPE} "
              f"(Team Principal), Retired=0. Rows updated: {affected}")
    finally:
        con.close()


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        sys.stderr.write("Usage: python post_2024_patch.py <main.db>\n")
        return 2
    apply(pathlib.Path(argv[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
