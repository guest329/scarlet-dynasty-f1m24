"""
apply_scarlet_dynasty.py — the one-command Scarlet Dynasty installer.

Takes any F1 Manager 2024 pre-race-1 career save and produces a modded
.sav file with the full Scarlet Dynasty applied. Wraps the three internal
scripts (savefile_codec.py + scarlet_dynasty.py) so end-users don't need
to know the pipeline.

USAGE
-----
    python apply_scarlet_dynasty.py <input.sav>
        → writes <input>.scarlet.sav next to it.

    python apply_scarlet_dynasty.py <input.sav> <output.sav>
        → writes the result to the given path.

EXAMPLES
--------
    python apply_scarlet_dynasty.py autosave.sav
    python apply_scarlet_dynasty.py my_career.sav modded.sav

SAFETY
------
* Operates on a temporary copy of your save. Original is never modified.
* Verifies the round-trip before claiming success.
* If anything goes wrong, the temp files are cleaned up and the error
  message tells you what went wrong.

Part of the Scarlet Dynasty mod (GPL-3.0). See README.md.
"""

from __future__ import annotations
import pathlib
import shutil
import sys
import tempfile

# Bring in our internal scripts as modules
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:
    import savefile_codec
    import scarlet_dynasty
except ImportError as e:
    sys.stderr.write(
        "ERROR: couldn't find savefile_codec.py or scarlet_dynasty.py in "
        f"the same folder as this script ({HERE}).\n"
        f"Original error: {e}\n"
    )
    raise SystemExit(2)


def _default_output_path(input_path: pathlib.Path) -> pathlib.Path:
    """Build a sensible output filename next to the input."""
    stem = input_path.stem  # filename without .sav
    return input_path.with_name(f"{stem}.scarlet.sav")


def apply(input_sav: pathlib.Path, output_sav: pathlib.Path) -> None:
    if not input_sav.is_file():
        raise SystemExit(f"Input save file does not exist: {input_sav}")
    if input_sav.suffix.lower() != ".sav":
        raise SystemExit(f"Expected a .sav file, got: {input_sav.name}")

    print(f"input  : {input_sav}")
    print(f"output : {output_sav}")
    print()

    with tempfile.TemporaryDirectory(prefix="scarlet_") as td:
        td_path = pathlib.Path(td)

        # Step 1: unpack the save.
        print("[1/3] unpacking save...")
        unpacked = savefile_codec.unpack_file(input_sav, td_path)
        print(f"      main DB: {unpacked.s1:,} bytes  "
              f"backups: {unpacked.s2:,}/{unpacked.s3:,}  "
              f"compressed: {unpacked.total_size:,}")

        # Step 2: apply the mod to the unpacked SQLite DB.
        print()
        print("[2/3] applying Scarlet Dynasty mod (single transaction)...")
        scarlet_dynasty.apply(td_path / "main.db")

        # Step 3: repack.
        print()
        print("[3/3] repacking save (verifying round-trip)...")
        savefile_codec.repack_file(td_path, output_sav, verify=True)

    print()
    print(f"DONE → {output_sav}")
    print()
    print("Next steps:")
    print("  1. Copy the file into your F1M24 save folder:")
    print("     %LOCALAPPDATA%\\F1Manager24\\Saved\\SaveGames\\")
    print("  2. Rename it to a slot F1M24 recognizes (autosave.sav,")
    print("     save01.sav, save02.sav, or save03.sav).")
    print("  3. Back up your existing file in that slot first if you")
    print("     care about it. The mod doesn't touch your existing saves.")
    print("  4. Launch F1M24 and load the slot.")


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.stderr.write(__doc__)
        return 0 if (len(argv) >= 2 and argv[1] in ("-h", "--help")) else 2
    input_sav = pathlib.Path(argv[1])
    if len(argv) >= 3:
        output_sav = pathlib.Path(argv[2])
    else:
        output_sav = _default_output_path(input_sav)
    try:
        apply(input_sav, output_sav)
    except SystemExit:
        raise
    except Exception as e:
        sys.stderr.write(f"\nERROR: {type(e).__name__}: {e}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
