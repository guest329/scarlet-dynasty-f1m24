# The Scarlet Dynasty
### An alt-history mod for F1 Manager 2024

---

> **Singapore, September 2019.** Rain. Hamilton in silver, on pole, on track for his sixth title. He gets one lap to feel safe.
>
> Then Vettel goes around the outside of him at Turn 1.
>
> He shouldn't be there. The car is a year out of date, he's 32, and everybody, including him, has been writing his obituary since Hockenheim. But in this rain, in this race, in this one weekend that nobody saw coming — he holds Hamilton off for sixty-one laps and crosses the line first.
>
> Three races later he wins the championship. Then he walks away.
>
> Charles Leclerc inherits the car.
>
> **He doesn't lose another championship for four years.**
>
> Then in 2021, Lewis Hamilton — the seven-time, the inevitable, the one who was supposed to win 2019 and 2020 and the rest of them — quietly puts on a red shirt. He spends three seasons chasing a championship that goes to the guy in the other Ferrari.
>
> It's 2024. The dynasty is five years old. Hamilton's retiring at the end of it — but not before one last fight. Sainz, ten years deep at McLaren and just fired, is sitting in a Williams that hasn't won a race in years but is starting to look strange in the corners — strange like *fast*. Verstappen drives like a man with a knife in his teeth, because his car is mid-pack and his championships are someone else's.
>
> Welcome to **The Scarlet Dynasty.**

---

## What this is

A save-game database edit for **F1 Manager 2024** (Frontier Developments, Steam app 2591280). Not a `.pak` mod — no textures, no liveries-as-art, no race calendar changes. Everything is done by surgically rewriting the SQLite database inside the `.sav` file.

```
unpack .sav  →  edit main.db  →  repack .sav  →  load in F1M24
```

Three Python scripts do the work; the codec is a pure-stdlib derivative of the IUrreta DatabaseEditor's `.sav` codec (GPL-3.0, attribution preserved). No game files are touched — the mod operates *only* on save files you've created.

## The alt-timeline canon

- **2019–2023 dynasty.** Ferrari win the Constructors' Championship every year. Vettel wins his fifth (and final) WDC in 2019; Leclerc wins the next four.
- **Hamilton has been at Ferrari since 2021,** replacing Vettel. Spends three years finishing second to Leclerc. In 2024 — his last season — he finds one last fire. Then he retires.
- **2025: Hamilton returns to Ferrari as Team Principal.** (Contract slot reserved; you may need to confirm his role in-game when he retires.)
- **Sainz never joins Ferrari.** Stayed at McLaren past 2020, eventually fired, lands at Williams 2024 — where the cornering car is suddenly faster than anyone realised.
- **Antonelli ("Kimi") is a Ferrari affiliate** in this universe, not Mercedes. Takes the Ferrari race seat from 2025 — Hamilton's direct successor.
- **Bearman is a Mercedes affiliate**, not Ferrari. Future Mercedes main from 2027.
- **Vettel never really left** — he's back at Ferrari as a Race Engineer.
- **Verstappen never wins a championship.** Red Bull is mid-pack in this universe; he carries them on his back. Aggression maxed (90), contract ends 2024, free agent — and *furious*.
- **Williams rebrand to Royal Purple `#6A0DAD`** — fitting for a team rediscovering its identity.

## The scripted championship arc (if the player doesn't intervene)

These are the conditions the mod sets up — not absolute scripts (the simulation still owns the result), but the math is tilted to favour:

- **2024 — Hamilton.** His farewell fire (+3 stats, 92.6 avg) closes the gap to Leclerc (93.9 avg) to within striking distance. Hamilton snatches the title at the last second. Leclerc, four-time defending champion, takes the loss gracefully and welcomes his teammate's retirement send-off. Kimi inherits the seat for 2025.
- **2025 — Leclerc sweeps.** With Hamilton gone and Kimi still finding his feet, Leclerc has his easiest year of the dynasty. Kimi grabs occasional podiums; Williams shows clear improvement (their cornering breakthrough kicks in via `NextSeasonExpertise` 950 on PartStats 7/8/9).
- **2026 — Leclerc, narrowly.** Kimi becomes a regular race-winner; Williams nearly steal the title from Leclerc in a season-long, late-braking, tyre-strategy slugfest.
- **2027 — Kimi's year.** Williams have a relatively quieter year. Kimi takes the championship in an epic Monza finale — the first Italian to win a Ferrari drivers' title since **Alberto Ascari (1953)**. Seventy-four years of waiting.
- **2028 and beyond — open fight.** Three-way: Kimi at peak Ferrari, Williams still strong, Mercedes and Haas now into contention (their slow-rise expertise has compounded), and the player's team if they've developed. The dynasty has handed the torch.

The mod doesn't lock these outcomes. If the player wins WDC/WCC themselves, the script bends. That's the point.

## What changes on grid (the mechanical version)

**Team performance tilt (Parts_TeamExpertise, scale 0–1000):**

| Team | Tilt | Effect |
|---|---|---|
| Ferrari | floor 850, **PartStat 10 (power) = 920** | Best engine on the grid; not maxed |
| Williams | floor 800, cornering trio (PartStats 7/8/9) = 850 | Clear 2nd; the secret sauce is cornering |
| Mercedes | cap 800, NextSeason floor **780** | Capped now, slow-rise toward contention |
| McLaren | cap 650 | Proper midfield (not top-midfield) |
| Red Bull | cap 500 | Mid-pack. Verstappen is dragging this car |
| Haas | NextSeason floor **650** | Quiet riser; threat by 2027 |

Williams' `NextSeasonExpertise` for cornering jumps to **950** in 2025 — the breakthrough year. Mercedes and Haas have **slower** rises (780 and 650 respectively) that compound across seasons — by 2027 they're realistic championship contenders.

**Driver moves (Staff_Contracts):**
- Sainz: Ferrari pos=2 → Williams pos=2 (alongside Albon)
- Hamilton: Mercedes pos=2 → Ferrari pos=2, contract ends 2024 (retires)
- Sargeant: Williams pos=2 → Mercedes pos=2 (taking Hamilton's old seat)
- Antonelli (Mercedes affiliate) → Ferrari affiliate; future Ferrari main contract 2025–2027
- Bearman (Ferrari affiliate) → Mercedes affiliate; future Mercedes main contract 2027–2029
- Hamilton: future Ferrari pos=1 staff contract 2025–2030 (Team Principal slot)

**Driver stat shifts (Staff_performanceStats, 0–100):**
- Leclerc +6 across the board (4× champion confidence)
- **Hamilton +3 — farewell fire** (kept out of dynasty-aftermath penalties so he can fight 2024)
- Verstappen pace + qualifying +2 (peak speed, no titles to validate it)
- Pérez −3, Bottas −3, Russell −1 (their teams capped during their primes)
- Albon +5, Sainz +3 (the Williams resurgence)
- Antonelli, Bearman +10 (groomed) with max Improvability
- Piastri Improvability → 100, TargetMarketability → 100 (rising-Aussie arc)

**Wildcards (one-year contracts + high break clauses):**
- Verstappen: contract end 2024, BreakoutClause 0.95
- Russell: contract end 2024, BreakoutClause 0.85
- Norris: contract end 2025, TargetMarketability 95

**Money (Finance_TeamBalance/Budget):**
- Ferrari +$30M (champion splash cash)
- Mercedes +$20M (panic budget — mid-season poaching war chest)
- Williams +$10M (believer money)
- Red Bull −10% (sponsor flight)

**Board season objectives:**
- Ferrari: WCC (1st) — expected to repeat
- Mercedes: WCC (1st) — *impossible* with their cap. Pressure cooker.
- Williams: 4th — believer bet

**Driver mentalities (Staff_State):**
- Hamilton: 85/Positive — happy farewell tour
- Verstappen: 25/Negative — frustrated lion
- Pérez: 42/Neutral — defensive crumble
- Antonelli: 89/Positive — eager rookie (unchanged)
- Hamilton + Antonelli share full Positive opinions across categories (mentor link)

**Per-race history (Races_Results + Races_DriverStandings + Races_TeamStandings):**
- 2019-2023 race winners rewritten across all ~104 races (Vettel 10 wins in 2019; Leclerc 9/11/12/14 in 2020-23; Hamilton 5/4/7/6/5; Verstappen 2/2/4/4/3).
- Per-season WDC standings rewritten: Leclerc P1 every year 2020-23, Vettel P1 2019, Hamilton P2 throughout, Verstappen P3.
- Ferrari WCC P1 every dynasty year. Mercedes P2, Red Bull P3.

**Historical record:**
- Ferrari +5 WCC (now 21), LastWin 2023
- Red Bull −2 WCC, Mercedes −3 WCC
- Leclerc +4 WDC, BestChampionPlace 1
- Vettel +1 WDC (the 2019 swan-song)
- Hamilton net 0 WDC change (loses 2019/2020 to Vettel/Leclerc; gains 2009 no-Brawn-alt + 2016 beat-Rosberg-alt). He enters 2024 as a 7× champion (Schumacher's mark + zero), and 2024 = his 8th.
- Verstappen −3 WDC (lost 2021/22/23)

**Liveries:**
- Williams: **Royal Purple `#6A0DAD`** — the rebrand
- Ferrari: classic red `#E8002D` (stays the same — Ferrari red is sacred). See easter egg below.

**Other:**
- Vettel switched to Race Engineer (StaffType 0 → 2). He's a free-agent engineer; sign him at Ferrari in-game.
- Global teammate-rivalry multiplier cranked (×2.5) — Pérez × Verstappen at Red Bull is the obvious crystallization. Leclerc × Hamilton at Ferrari and Albon × Sainz at Williams also flare.

## Easter egg: 2029 — Ferrari's 100th Anniversary

Ferrari was founded in 1929. In 2029 — Ferrari's centenary — they unveil a one-year-only commemorative livery: a lighter, golden-tinged red.

Because `Teams_Colours` has no SeasonID column, this can't be auto-timed. Run [`anniversary_2029.py`](anniversary_2029.py) against an end-of-2028 save to flip Ferrari's brand colour to the centenary `#E94560`. Then run it again with `--restore` after the 2029 season to return to the classic red.

```bash
python savefile_codec.py unpack save.sav unpacked/
python anniversary_2029.py unpacked/main.db          # apply centenary
# or:
python anniversary_2029.py unpacked/main.db --restore # return to classic
python savefile_codec.py repack unpacked/ save_out.sav
```

## Installation / usage

You'll need **Python 3.10+** and an F1 Manager 2024 career save started **before the first race of the 2024 season**.

### The one-command path (recommended)

```bash
python apply_scarlet_dynasty.py path\to\your_save.sav
```

That's it. The wrapper unpacks the save, applies all the mod steps in a single SQLite transaction, repacks the file, and writes the result next to your input as `<name>.scarlet.sav`. Then drop it into your F1M24 save folder.

#### Step-by-step in plain English

1. **Download this repo.** Click the green Code button on GitHub → Download ZIP, then unzip it anywhere you want (e.g. `Documents\Scarlet Dynasty\`).
2. **Make a fresh career save in F1M24.** Start a new career, pick any team, sit at the main menu (do NOT start the first race weekend yet), save manually. Your save is created here:
   ```
   %LOCALAPPDATA%\F1Manager24\Saved\SaveGames\
   ```
   That's a Windows shortcut — paste it into File Explorer's address bar.
3. **Copy the .sav into the mod folder.** Drag your save file (e.g. `autosave.sav`) into the same folder you unzipped above. **Always work on a copy — never the original.**
4. **Open a terminal in that folder.** Hold Shift, right-click in the empty space of the folder in File Explorer, then "Open in Terminal" (or "Open PowerShell window here" on older Windows).
5. **Run the wrapper:**
   ```bash
   python apply_scarlet_dynasty.py autosave.sav
   ```
   It'll print progress for 32 steps and finish in a few seconds.
6. **Find the result.** A new file appears next to your input, named `autosave.scarlet.sav`.
7. **Copy it back to F1M24 saves.** Open `%LOCALAPPDATA%\F1Manager24\Saved\SaveGames\` and paste `autosave.scarlet.sav` in. **Rename it** to one of the slot names F1M24 recognizes: `autosave.sav`, `save01.sav`, `save02.sav`, or `save03.sav`. **Back up whatever was in that slot first** if you care about it.
8. **Launch F1M24.** Load the slot. Welcome to the dynasty.

#### Custom output path

```bash
python apply_scarlet_dynasty.py my_career.sav save02.sav
```

#### The advanced (3-step) path

If you want to inspect or modify between steps, the wrapper just calls these three scripts in order. You can run them individually:

```bash
python savefile_codec.py unpack my_career.sav unpacked/
python scarlet_dynasty.py unpacked/main.db
python savefile_codec.py repack unpacked/ scarlet_dynasty.sav
```

This is useful if you want to run `python inspect_db.py unpacked/main.db schema_dump.txt` between steps, or hand-edit the DB with `sqlite3`.

### Mid-career patches

- After Hamilton's retirement at end of 2024, run `python post_2024_patch.py unpacked/main.db` (between unpack and repack) to flip his `StaffType` to Team Principal.
- At end of 2028 (Ferrari's centenary year approaching), run `python anniversary_2029.py unpacked/main.db` for the 2029 gold-and-rose livery. Run with `--restore` after 2029 to return to classic red.

### Safety

- The wrapper makes a temp copy of your save before doing anything — your input file is never modified.
- The scenario engine runs in a single SQLite transaction with `journal_mode=MEMORY`. If any step fails, the DB rolls back unchanged.
- The codec self-verifies by re-unpacking the output and comparing chunks byte-for-byte. If repack-verify fails, the wrapper exits with an error and the output is NOT considered valid.

## Files

| File | Purpose |
|---|---|
| `savefile_codec.py` | Pure-Python `.sav` unpack/repack. Self-verifies on repack. Stdlib only. |
| `scarlet_dynasty.py` | The scenario engine. 25 steps applied in a single transaction. |
| `inspect_db.py` | Read-only schema dumper. Useful for verification or extending the mod. |
| `anniversary_2029.py` | Easter-egg one-shot script for Ferrari's 100th in 2029. |
| `schema_dump.txt` | Human-readable schema reference (316 tables, sample rows). |
| `DatabaseEditor-3.5.13/` | Upstream IUrreta source — the codec's reference implementation. |
| `COWORK_HANDOFF.md` | Project memory for AI sessions. |

## What this mod *can't* do

These changes live in the game's static `.pak` data, not the save DB — outside our scope:

- **Race calendar order / weather.** Can't move Monza to the finale or make Imola rain.
- **Engine supplier hierarchy.** Can't programmatically declare "Ferrari supplies Haas." The closest we get is Ferrari's power expertise at 920.
- **Hall of Fame events.** No HoF table in the save DB.
- **FP1 / practice-session driver assignments.** Not in the save DB.
- **Per-year scheduling.** Things like "Ferrari rebrand from 2029" can't be auto-timed via the main mod. The `anniversary_2029.py` script is the workaround.

## Caveats

- **Hamilton's Team Principal arc** needs human help. We reserve his future Ferrari pos=1 contract from 2025, but `Staff_Contracts` doesn't carry a `StaffType` field. When he retires end of 2024 he'll be a free-agent driver-type with a TP contract waiting. Either the game auto-resolves it or you'll need to flip `Staff_GameData.StaffType` from 0 → 4 manually (in-game or via a small post-2024 patch script).
- **Vettel as Race Engineer** is similar — his `StaffType` is set to 2, but he has no active employer. Hire him at Ferrari in-game once the mod is loaded.
- **The Williams livery** applies from save start, not from the moment Sainz arrives. Treat it as the rebrand having already shipped at season launch.
- **The scripted championship arc isn't deterministic.** The numbers are tuned to favour the narrative outcomes — but the simulation gets the final say. If you want a different ending, play for it.

## Safety

- **Always work on a COPY of a save.** Never the original. Never the only copy.
- **Round-trip the codec first.** Unpack → repack with no edits → load the result in-game. If the unedited round-trip loads, the codec is trusted.
- **F1M24 saves live in `%LOCALAPPDATA%\F1Manager24\Saved\SaveGames\`** — NOT the Steam install folder.
- `scarlet_dynasty.py` makes an auto-backup of `main.db` before doing anything and runs in a single all-or-nothing transaction.

## License & attribution

- The `.sav` codec is derived from **IUrreta/DatabaseEditor** (GPL-3.0). The underlying repacker authorship for the file layout is credited to **xAranaktu**. Attribution is preserved in `savefile_codec.py`'s header.
- This mod (`savefile_codec.py`, `scarlet_dynasty.py`, `inspect_db.py`, `anniversary_2029.py`) is distributed under GPL-3.0, matching the upstream codec's license.
- This is a single-player save edit for personal use — legitimate modding.

---

*Now go put a red car in front of the field where it belongs.*
