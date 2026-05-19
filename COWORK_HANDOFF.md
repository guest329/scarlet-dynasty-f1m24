# Scarlet Dynasty — Cowork Handoff (v2)
> Drop this file in the `Scarlet Dynasty` folder. It is a complete, standalone brief so a fresh Cowork session has full context without the original chat. Read top to bottom before doing anything.

This supersedes the original handoff. Key facts that changed from v1:

1. **Williams is the dark horse, not Haas.** Albon stays; partner is still TBD (Sainz is the narratively-obvious option but not yet confirmed). Williams is Mercedes-powered, so the "Ferrari customer wins with Ferrari engine" framing is dropped — the irony is now "fallen 9-time champion claws back."
2. **Rival cap shrinks to Red Bull + Mercedes.** McLaren is no longer in the cap list — they're normal midfield.
3. **The 2024 codec is JavaScript, not Python.** The IUrreta DatabaseEditor source (`DatabaseEditor-3.5.13/`) is a Node/webpack web app. The previous handoff's plan of "extract a Python codec module" was based on the older xAranaktu Python tooling and doesn't apply. Solution adopted: clean-room port to Python (`savefile_codec.py`), not extraction.
4. **Upstream license is GPL-3.0**, not MIT. Our port is therefore also GPL-3.0; attribution preserved in the codec header.

---

## 1. Project intent

An alt-history mod for **F1 Manager 2024** (Frontier Developments, Steam app id 2591280). It's a save-game database edit, not a `.pak` / texture mod.

**Narrative:**
- Ferrari won both titles (WDC + WCC) every year 2019–2023 — five straight doubles, written into the historical record.
- Ferrari starts 2024 with the best car and an elite driver pairing.
- Williams is the dark horse: F1's most decorated fallen champion, starts clearly second, develops aggressively, becomes a genuine title threat by season's end. Albon stays. Partner TBD.
- Red Bull and Mercedes are deliberately capped so the title fight is specifically Ferrari vs. Williams.
- McLaren is left alone (midfield).

Do not change any of the above without the user's say-so.

---

## 2. Technical reality

F1M24 saves are: GVAS UE5 metadata header + `[5 × int32 sizes]` + zlib-compressed `[main_db ‖ backup_1 ‖ backup_2]`. Backup chunks may be zero-length on fresh careers (the verified test save had `size_3 = 0`).

The only working 2024 unpack/repack codec in the public ecosystem lives inside `IUrreta/DatabaseEditor` (JavaScript, GPL-3.0). The xAranaktu standalone Python repacker is 2022-only and not applicable.

**Codec strategy used in `savefile_codec.py`:** Treat the GVAS section as opaque bytes (preserve on the way in, copy through on the way out) and find where it ends by brute-force scan for the post-GVAS anchor pattern. Three independent constraints — `unk_zero == 0`, file-size math closes, and `0x78` zlib magic — make false-positive probability negligible. Validated against a real save: exactly one anchor, no ambiguity.

This avoids porting ~370 lines of polymorphic UE property/array/struct serializers. The trade-off: this codec cannot edit GVAS metadata fields like player name or save-list display name. The Scarlet Dynasty scenario doesn't need to.

---

## 3. Files in this folder

| File                            | Purpose                                                                                | State                                                                  |
| ------------------------------- | -------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `savefile_codec.py`             | Pure-Python `.sav` unpack/repack. CLI: `unpack` / `repack` / `roundtrip`. Self-verifies on repack. Stdlib only. | **Done. Round-trip tested against `autosave.sav` — content-identical.** |
| `inspect_db.py`                 | Read-only SQLite schema dumper. Immutable mode. Writes `schema_dump.txt`.              | Done.                                                                  |
| `scarlet_dynasty.py`            | Scenario engine. Auto-backup, single transaction, refuses to run with empty SCHEMA. Step functions are placeholder bodies that `raise NotImplementedError` — they MUST be written against the real schema. | Skeleton done. SCHEMA blank by design. STEPS not yet implemented.       |
| `README.md`                     | Project overview + workflow + safety rules.                                            | Done.                                                                  |
| `COWORK_HANDOFF.md`             | This file.                                                                             | —                                                                      |
| `autosave.sav`                  | User-supplied test save. Original — do not edit.                                       | Round-trip verified.                                                   |
| `autosave_codec_roundtrip.sav`  | The codec's output from unpacking + repacking `autosave.sav` with no edits. **Needs to be loaded in F1M24 to confirm the game accepts it.** | **PENDING USER ACTION.**                                               |
| `DatabaseEditor-3.5.13/`        | Upstream IUrreta source. Reference only.                                               | Read-only.                                                             |

---

## 4. DESIGN dials (in `scarlet_dynasty.py`)

Placeholder values until we see the game's real stat scale. Calibrate after running `inspect_db.py`.

```
Ferrari:    car=95   facilities=95   driver_a=93   driver_b=91
Williams:   car=88   dev_aggr=95   facilities=86   driver_a=88 (Albon)   driver_b=86 (TBD)
Capped:     Red Bull, Mercedes  →  car cap 84, facilities cap 85
Dynasty:    Ferrari, years 2019..2023, WDC + WCC every year
```

---

## 5. Exact next actions (in order)

1. **User loads `autosave_codec_roundtrip.sav` in F1M24** to confirm the codec produces a game-loadable file. If it loads cleanly, the codec is trusted. If not, debug before any edit work.
2. **Run `inspect_db.py` against the unpacked main.db** to produce `schema_dump.txt`. The 317-table schema is rich; relevant tables to expect:
   - `Teams`, `Teams_RaceRecordBeforeGameStart`, `Teams_RaceRecordPerSeason` (the dynasty backstory)
   - `Staff_DriverData`, `Staff_Driver_RaceRecordBeforeGameStart`, `Staff_DriverPerformanceEvaluations`, `Staff_DriverPerformanceEvaluations_Stats` (driver ratings)
   - `Parts_CarLoadout`, `Parts_Designs_TeamData`, `Parts_TeamExpertise`, `Parts_Enum_CarStats` (car ratings, expertise)
   - `Buildings`, `Building_Furbishment` (facilities)
3. **Fill `SCHEMA` dict in `scarlet_dynasty.py`** with real table/column names. Cross-check with sample rows in the dump.
4. **Calibrate `DESIGN` numbers** to the real stat scale (the game may use 0–100, 1–20, or something else — find out from sample rows).
5. **Implement the four STEP functions** in `scarlet_dynasty.py`. Each one is parameterized SQL using `SCHEMA` + `DESIGN`.
6. **Confirm the Williams partner choice** with the user before running step_setup_williams.
7. **User creates a fresh 2024 career save dated BEFORE the first race of the 2024 season** (the calendar-edit + backstory rules need pre-season state). Copy that save and operate on the copy, never the original.
8. **Unpack → apply → repack → drop in `%LOCALAPPDATA%\F1Manager24\Saved\SaveGames\` → load in-game.**
9. **In-game verification:** Ferrari dominant, Williams a close rising 2nd, 2019–2023 history shows Ferrari champions, Red Bull/Mercedes capped, Albon + partner in the right ratings.

---

## 6. Hard safety rules

- **Always work on a COPY of the save.** Never the original. Never the only copy.
- **Unedited round-trip must pass in-game** before any edit is trusted. (`autosave_codec_roundtrip.sav` is sitting in this folder waiting for that test.)
- The save lives in **AppData**, not the Steam install. Don't edit the Steam-folder DB.
- `scarlet_dynasty.py` refuses to run while `SCHEMA` has any `None` — do NOT "helpfully" fill that in with guesses.
- Single-player save edit for personal use — legitimate modding. Don't redistribute the codec in a way the upstream GPL-3.0 license forbids.

---

## 7. Open questions to confirm with user

- Williams partner for Albon — Sainz is the narratively-loaded pick; user has not confirmed. Other plausible options: Bottas, Hülkenberg.
- Has the codec round-trip test been run in-game yet?
- Is there a specific career start (player team) the user wants, or is the mod intended to be team-agnostic (applies the same regardless of which team the player picks)?

---

*End of handoff. The immediate user-side blocker is loading `autosave_codec_roundtrip.sav` in F1M24 to confirm the codec is trusted. Everything past that is unblocked.*
