"""
scarlet_dynasty.py — the scenario engine.

Applies "The Scarlet Dynasty" mod to an unpacked F1 Manager 2024 main.db.
See README.md for full alt-timeline lore.
"""

from __future__ import annotations
import datetime as dt
import pathlib
import shutil
import sqlite3
import sys


DESIGN = {
    # Team car expertise (0–1000)
    "ferrari_expertise_floor":      850,
    "williams_expertise_floor":     800,
    "mercedes_expertise_cap":       800,
    "mclaren_expertise_cap":        650,
    "redbull_expertise_cap":        350,    # was 500 — car nerfed harder
    "williams_cornering_value":     850,
    "williams_cornering_stats":     (7, 8, 9),
    "ferrari_power_value":          920,
    "ferrari_power_stat":           10,

    # Slow-rise wildcards
    "mercedes_next_season_floor":   780,
    "haas_next_season_floor":       650,

    # Williams design rollout — they roll out more upgrades than rivals
    # so their high expertise actually shows up on the car early-season.
    "williams_designs_per_part":    3,

    # Red Bull stripped of new designs — sponsor flight + capped budget
    "redbull_designs_per_part":     0,

    # Red Bull pit crew nerf (modest) — Races_PitCrewStandings
    "redbull_pitcrew_position":     6,
    "redbull_pitcrew_points":       2,

    # Driver stats
    "albon_stat_boost":             5,
    "sainz_stat_boost":             3,
    "affiliate_stat_boost":         10,
    "affiliate_improvability":      100,

    # Hamilton
    "hamilton_retirement_age":      39,
    "hamilton_ferrari_end_season":  2024,
    "hamilton_marketability":       100,
    "hamilton_target_marketability": 100,
    "hamilton_mentality":           85,
    "hamilton_mentality_opinion":    1,
    "hamilton_tp_start_day":        45658,
    "hamilton_tp_end_season":       2030,
    "hamilton_tp_salary":           5_000_000,
    "hamilton_farewell_stat_boost": 5,
    "hamilton_farewell_aggression": 75,

    # Verstappen
    "verstappen_aggression":        90,
    "verstappen_pace_boost":        2,
    "verstappen_contract_end":      2024,
    "verstappen_breakout_clause":   0.95,
    "verstappen_mentality":         25,
    "verstappen_mentality_opinion":  3,

    # Russell + Norris + Pérez
    "russell_contract_end":         2024,
    "russell_breakout_clause":      0.85,
    "norris_contract_end":          2025,
    "norris_target_marketability":  95,
    "perez_mentality":              42,
    "perez_mentality_opinion":       2,

    # Antonelli
    "antonelli_main_start_day":     45658,
    "antonelli_main_end_season":    2027,
    "antonelli_main_salary":        8_000_000,
    "antonelli_main_starting_bonus": 800_000,
    "antonelli_main_race_bonus":    100_000,
    "antonelli_main_race_bonus_target_pos": 5,
    "antonelli_main_breakout_clause": 0.5,
    "antonelli_marketability":      75,
    "antonelli_target_marketability": 100,

    # Bearman 2027 Mercedes
    "bearman_main_start_day":       46388,
    "bearman_main_end_season":      2029,
    "bearman_main_salary":          7_500_000,
    "bearman_main_starting_bonus":  750_000,
    "bearman_main_race_bonus":      80_000,
    "bearman_main_race_bonus_target_pos": 5,
    "bearman_main_breakout_clause": 0.5,

    "sainz_marketability":          90,
    "sainz_target_marketability":   100,

    # Cash
    "ferrari_cash_bonus":           30_000_000,
    "mercedes_cash_bonus":          20_000_000,
    "williams_cash_bonus":          10_000_000,
    "redbull_cash_penalty_pct":     10,

    # Board objectives
    "ferrari_target_pos":           1,
    "mercedes_target_pos":          1,
    "williams_target_pos":          4,

    # Vettel
    "vettel_new_staff_type":        2,

    # Ferrari TP handover
    "ioverno_id":                   392,
    "ioverno_new_end_season":       2024,

    # Williams livery
    "williams_livery_colour":       0xFF6A0DAD,

    # Piastri
    "piastri_improvability":        100,
    "piastri_target_marketability": 100,

    # Williams 2025
    "williams_2025_cornering":      950,
    "williams_2025_general_floor":  830,

    # Rivalry multipliers
    "teammate_rivalry_multiplier":  2.5,
    "preexisting_rivalry_multiplier": 2.0,
}

DYNASTY_AFTERMATH = {
    "Leclerc":     +6,
    "Perez":       -3,
    "Bottas":      -3,
    "Russell":     -1,
}

DRIVERS = {
    "Hamilton":   1,  "Leclerc":  2,  "Albon":   3,  "Bottas":   8,
    "Vettel":     9,  "Verstappen": 10, "Sainz": 11, "Norris": 12,
    "Perez":     17,  "Russell": 23, "Piastri": 102, "Sargeant": 116,
    "Bearman":  142,  "Antonelli": 376,
}

TEAMS = {
    "Ferrari": 1, "McLaren": 2, "RedBull": 3, "Mercedes": 4,
    "Williams": 6, "Haas": 7,
}


# ----------------------------------------------------------------------
# Alt-history per-season race records.
# Columns: (StaffID, SeasonID, TeamID, BestChampionPlace, TotalWins,
#           TotalPodiums, TotalPoles, TotalStarts, TotalFinishes,
#           TotalPointsScored, TotalChampionshipWins)
# These fill Staff_Driver_RaceRecordPerSeason — the table the per-season
# UI pages read from. We DELETE existing rows for affected (driver, season)
# pairs first so Hamilton's real-life Mercedes rows for 2021-23 don't
# linger alongside the alt-history Ferrari rows.
# ----------------------------------------------------------------------
ALT_HISTORY = [
    # 2009: Hamilton wins WDC at McLaren (no-Brawn universe; Honda's
    # planned 2009 team never spins off, McLaren-Mercedes dominates).
    ("Hamilton",   2009, "McLaren",  1, 11, 14,  7, 17, 16, 380, 1),

    # 2016: Hamilton beats Rosberg (real life: Rosberg won then retired).
    # In alt: Rosberg still retires — burnt out from being second.
    ("Hamilton",   2016, "Mercedes", 1, 12, 17,  8, 21, 20, 410, 1),

    # 2019: Vettel WDC, Leclerc 3rd, Hamilton 2nd, Verstappen 4th
    ("Vettel",     2019, "Ferrari",  1, 10, 16,  8, 21, 20, 420, 1),
    ("Leclerc",    2019, "Ferrari",  3,  4, 12,  5, 21, 19, 280, 0),
    ("Hamilton",   2019, "Mercedes", 2,  5, 14,  6, 21, 20, 340, 0),
    ("Verstappen", 2019, "RedBull",  4,  3, 10,  2, 21, 18, 250, 0),

    # 2020: Leclerc WDC, Vettel last Ferrari year, Hamilton 2nd
    ("Leclerc",    2020, "Ferrari",  1,  9, 14,  6, 17, 16, 350, 1),
    ("Vettel",     2020, "Ferrari",  4,  2,  8,  1, 17, 15, 180, 0),
    ("Hamilton",   2020, "Mercedes", 2,  4, 11,  3, 16, 15, 230, 0),
    ("Verstappen", 2020, "RedBull",  3,  2, 11,  1, 17, 15, 214, 0),

    # 2021: Leclerc WDC, Hamilton joins Ferrari (replaces Vettel)
    ("Leclerc",    2021, "Ferrari",  1, 11, 17,  7, 22, 21, 410, 1),
    ("Hamilton",   2021, "Ferrari",  2,  7, 15,  5, 22, 21, 320, 0),
    ("Verstappen", 2021, "RedBull",  3,  5, 13,  4, 22, 20, 280, 0),

    # 2022: Leclerc WDC again
    ("Leclerc",    2022, "Ferrari",  1, 12, 18,  9, 22, 21, 430, 1),
    ("Hamilton",   2022, "Ferrari",  2,  6, 14,  5, 22, 21, 310, 0),
    ("Verstappen", 2022, "RedBull",  3,  7, 14,  4, 22, 20, 320, 0),

    # 2023: dynasty peak — Leclerc WDC, Hamilton 2nd, Verstappen 3rd
    ("Leclerc",    2023, "Ferrari",  1, 14, 19, 11, 22, 21, 480, 1),
    ("Hamilton",   2023, "Ferrari",  2,  5, 13,  4, 22, 21, 280, 0),
    ("Verstappen", 2023, "RedBull",  3,  7, 14,  5, 22, 20, 330, 0),
]


def _ts(): return dt.datetime.now().strftime("%Y%m%d-%H%M%S")
def _backup(p):
    bak = p.with_suffix(p.suffix + f".bak-{_ts()}")
    shutil.copy2(p, bak); return bak
def _current_day(cur): return cur.execute("SELECT Day FROM Player_State;").fetchone()[0]
def _current_season(cur): return cur.execute("SELECT CurrentSeason FROM Player_State;").fetchone()[0]


def _apply_stat_delta(cur, sid, delta, stat_ids=range(2, 11)):
    stat_ids = tuple(stat_ids)
    ph = ",".join(["?"] * len(stat_ids))
    cur.execute(
        f"UPDATE Staff_performanceStats SET Val = MAX(0, MIN(100, Val + ?)) "
        f"WHERE StaffID = ? AND StatID IN ({ph});",
        (delta, sid, *stat_ids),
    )


def step_driver_moves(cur):
    today = _current_day(cur)
    cur.execute("DELETE FROM Staff_Contracts WHERE StaffID=? AND TeamID=? AND ContractType=0;",
                (DRIVERS["Hamilton"], TEAMS["Mercedes"]))
    cur.execute("UPDATE Staff_Contracts SET ContractType=0, StartDay=?, EndSeason=? "
                "WHERE StaffID=? AND TeamID=? AND ContractType=3;",
                (today, DESIGN["hamilton_ferrari_end_season"], DRIVERS["Hamilton"], TEAMS["Ferrari"]))
    cur.execute("UPDATE Staff_GameData SET RetirementAge=? WHERE StaffID=?;",
                (DESIGN["hamilton_retirement_age"], DRIVERS["Hamilton"]))
    cur.execute("UPDATE Staff_Contracts SET TeamID=? WHERE StaffID=? AND TeamID=? AND ContractType=0;",
                (TEAMS["Williams"], DRIVERS["Sainz"], TEAMS["Ferrari"]))
    cur.execute("UPDATE Staff_Contracts SET TeamID=? WHERE StaffID=? AND TeamID=? AND ContractType=0;",
                (TEAMS["Mercedes"], DRIVERS["Sargeant"], TEAMS["Williams"]))


def step_affiliate_swap(cur):
    cur.execute("UPDATE Staff_Contracts SET TeamID=? WHERE StaffID=? AND TeamID=? AND ContractType=0;",
                (TEAMS["Ferrari"], DRIVERS["Antonelli"], TEAMS["Mercedes"]))
    cur.execute("UPDATE Staff_Contracts SET TeamID=? WHERE StaffID=? AND TeamID=? AND ContractType=0 AND PosInTeam>=3;",
                (TEAMS["Mercedes"], DRIVERS["Bearman"], TEAMS["Ferrari"]))
    for sid in (DRIVERS["Antonelli"], DRIVERS["Bearman"]):
        _apply_stat_delta(cur, sid, DESIGN["affiliate_stat_boost"])
        cur.execute("UPDATE Staff_DriverData SET Improvability=? WHERE StaffID=?;",
                    (DESIGN["affiliate_improvability"], sid))
    cur.execute("DELETE FROM Staff_Contracts WHERE StaffID=? AND ContractType=3;", (DRIVERS["Antonelli"],))
    cur.execute(
        "INSERT INTO Staff_Contracts (StaffID, ContractType, TeamID, PosInTeam, "
        "StartDay, EndSeason, Salary, StartingBonus, RaceBonus, "
        "RaceBonusTargetPos, BreakoutClause, AffiliateDualRoleClause) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?);",
        (DRIVERS["Antonelli"], 3, TEAMS["Ferrari"], 2,
         DESIGN["antonelli_main_start_day"], DESIGN["antonelli_main_end_season"],
         DESIGN["antonelli_main_salary"], DESIGN["antonelli_main_starting_bonus"],
         DESIGN["antonelli_main_race_bonus"], DESIGN["antonelli_main_race_bonus_target_pos"],
         DESIGN["antonelli_main_breakout_clause"], 0),
    )


def step_williams_drivers(cur):
    _apply_stat_delta(cur, DRIVERS["Albon"], DESIGN["albon_stat_boost"])
    _apply_stat_delta(cur, DRIVERS["Sainz"], DESIGN["sainz_stat_boost"])


def step_verstappen(cur):
    cur.execute("UPDATE Staff_DriverData SET Aggression=? WHERE StaffID=?;",
                (DESIGN["verstappen_aggression"], DRIVERS["Verstappen"]))
    _apply_stat_delta(cur, DRIVERS["Verstappen"], DESIGN["verstappen_pace_boost"], stat_ids=range(2, 4))


def step_wildcards(cur):
    cur.execute("UPDATE Staff_Contracts SET EndSeason=?, BreakoutClause=? "
                "WHERE StaffID=? AND TeamID=? AND ContractType=0;",
                (DESIGN["verstappen_contract_end"], DESIGN["verstappen_breakout_clause"],
                 DRIVERS["Verstappen"], TEAMS["RedBull"]))
    cur.execute("UPDATE Staff_Contracts SET EndSeason=?, BreakoutClause=? "
                "WHERE StaffID=? AND TeamID=? AND ContractType=0;",
                (DESIGN["russell_contract_end"], DESIGN["russell_breakout_clause"],
                 DRIVERS["Russell"], TEAMS["Mercedes"]))


def step_team_balance(cur):
    cur.execute("UPDATE Parts_TeamExpertise SET Expertise = MAX(Expertise, ?), "
                "SeasonStartExpertise = MAX(SeasonStartExpertise, ?) WHERE TeamID=?;",
                (DESIGN["ferrari_expertise_floor"], DESIGN["ferrari_expertise_floor"], TEAMS["Ferrari"]))
    cur.execute("UPDATE Parts_TeamExpertise SET Expertise = MAX(Expertise, ?), "
                "SeasonStartExpertise = MAX(SeasonStartExpertise, ?) WHERE TeamID=?;",
                (DESIGN["williams_expertise_floor"], DESIGN["williams_expertise_floor"], TEAMS["Williams"]))
    for tid, cap in ((TEAMS["Mercedes"], DESIGN["mercedes_expertise_cap"]),
                     (TEAMS["McLaren"],  DESIGN["mclaren_expertise_cap"]),
                     (TEAMS["RedBull"],  DESIGN["redbull_expertise_cap"])):
        cur.execute("UPDATE Parts_TeamExpertise SET Expertise = MIN(Expertise, ?), "
                    "SeasonStartExpertise = MIN(SeasonStartExpertise, ?) WHERE TeamID=?;",
                    (cap, cap, tid))


def step_williams_cornering(cur):
    stats = DESIGN["williams_cornering_stats"]
    ph = ",".join(["?"] * len(stats))
    cur.execute(
        f"UPDATE Parts_TeamExpertise SET Expertise = MAX(Expertise, ?), "
        f"SeasonStartExpertise = MAX(SeasonStartExpertise, ?) "
        f"WHERE TeamID=? AND PartStat IN ({ph});",
        (DESIGN["williams_cornering_value"], DESIGN["williams_cornering_value"],
         TEAMS["Williams"], *stats),
    )


def step_ferrari_engine_boost(cur):
    cur.execute("UPDATE Parts_TeamExpertise SET Expertise = MAX(Expertise, ?), "
                "SeasonStartExpertise = MAX(SeasonStartExpertise, ?), "
                "NextSeasonExpertise = MAX(NextSeasonExpertise, ?) "
                "WHERE TeamID=? AND PartStat=?;",
                (DESIGN["ferrari_power_value"], DESIGN["ferrari_power_value"],
                 DESIGN["ferrari_power_value"], TEAMS["Ferrari"], DESIGN["ferrari_power_stat"]))


def step_slowrise_wildcards(cur):
    cur.execute("UPDATE Parts_TeamExpertise SET "
                "NextSeasonExpertise = MAX(NextSeasonExpertise, ?) WHERE TeamID=?;",
                (DESIGN["mercedes_next_season_floor"], TEAMS["Mercedes"]))
    cur.execute("UPDATE Parts_TeamExpertise SET "
                "NextSeasonExpertise = MAX(NextSeasonExpertise, ?) WHERE TeamID=?;",
                (DESIGN["haas_next_season_floor"], TEAMS["Haas"]))


def step_williams_design_rollout(cur):
    """Williams rolls out MORE upgrades than rivals across the 2024 season.
    Their high Expertise + max design count = car catches up by mid-season."""
    cur.execute(
        "UPDATE Parts_Designs_TeamData SET NewDesignsThisSeason = ? "
        "WHERE TeamID = ?;",
        (DESIGN["williams_designs_per_part"], TEAMS["Williams"]),
    )


def step_redbull_car_strip(cur):
    """Red Bull has no new designs coming — sponsor flight + cap means
    they're stuck with the starting car all year. Pairs with the deeper
    expertise cap (350) to genuinely keep them mid-pack."""
    cur.execute(
        "UPDATE Parts_Designs_TeamData SET NewDesignsThisSeason = ? "
        "WHERE TeamID = ?;",
        (DESIGN["redbull_designs_per_part"], TEAMS["RedBull"]),
    )


def step_redbull_pitcrew_nerf(cur):
    """Modest pit crew nerf — Red Bull drops to ~6th in pit crew standings.
    Slower stops, occasional mistakes, but not catastrophic."""
    cur.execute(
        "UPDATE Races_PitCrewStandings SET Points = ?, Position = ? "
        "WHERE TeamID = ? AND RaceFormula = 1;",
        (DESIGN["redbull_pitcrew_points"], DESIGN["redbull_pitcrew_position"],
         TEAMS["RedBull"]),
    )


def step_marketability(cur):
    for sid, mk, tmk in [
        (DRIVERS["Hamilton"],  DESIGN["hamilton_marketability"],  DESIGN["hamilton_target_marketability"]),
        (DRIVERS["Antonelli"], DESIGN["antonelli_marketability"], DESIGN["antonelli_target_marketability"]),
        (DRIVERS["Sainz"],     DESIGN["sainz_marketability"],     DESIGN["sainz_target_marketability"]),
    ]:
        cur.execute("UPDATE Staff_DriverData SET Marketability=?, TargetMarketability=? WHERE StaffID=?;",
                    (mk, tmk, sid))


def step_team_finances(cur):
    season = _current_season(cur)
    def _add(tid, amt):
        cur.execute("UPDATE Finance_TeamBalance SET Balance = Balance + ? WHERE TeamID=?;", (amt, tid))
        cur.execute("UPDATE Finance_TeamBudget SET InitialBalance = InitialBalance + ?, "
                    "FinalBalance = FinalBalance + ?, ProjectedIncome = ProjectedIncome + ? "
                    "WHERE TeamID=? AND SeasonID=?;", (amt, amt, amt, tid, season))
    _add(TEAMS["Ferrari"],  DESIGN["ferrari_cash_bonus"])
    _add(TEAMS["Mercedes"], DESIGN["mercedes_cash_bonus"])
    _add(TEAMS["Williams"], DESIGN["williams_cash_bonus"])
    cur.execute("UPDATE Finance_TeamBalance SET Balance = CAST(Balance * (100 - ?) / 100 AS INTEGER) "
                "WHERE TeamID=?;", (DESIGN["redbull_cash_penalty_pct"], TEAMS["RedBull"]))


def step_board_objectives(cur):
    season = _current_season(cur)
    for tid, key in ((TEAMS["Ferrari"], "ferrari_target_pos"),
                     (TEAMS["Mercedes"], "mercedes_target_pos"),
                     (TEAMS["Williams"], "williams_target_pos")):
        cur.execute("UPDATE Board_SeasonObjectives SET TargetPos=? WHERE TeamID=? AND SeasonID=?;",
                    (DESIGN[key], tid, season))


def step_vettel_strategist(cur):
    cur.execute("UPDATE Staff_GameData SET StaffType=? WHERE StaffID=?;",
                (DESIGN["vettel_new_staff_type"], DRIVERS["Vettel"]))
    cur.execute("UPDATE Staff_GameData SET Retired=0 WHERE StaffID=?;", (DRIVERS["Vettel"],))


def step_bearman_future_main(cur):
    cur.execute("DELETE FROM Staff_Contracts WHERE StaffID=? AND ContractType=3;", (DRIVERS["Bearman"],))
    cur.execute(
        "INSERT INTO Staff_Contracts (StaffID, ContractType, TeamID, PosInTeam, "
        "StartDay, EndSeason, Salary, StartingBonus, RaceBonus, "
        "RaceBonusTargetPos, BreakoutClause, AffiliateDualRoleClause) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?);",
        (DRIVERS["Bearman"], 3, TEAMS["Mercedes"], 2,
         DESIGN["bearman_main_start_day"], DESIGN["bearman_main_end_season"],
         DESIGN["bearman_main_salary"], DESIGN["bearman_main_starting_bonus"],
         DESIGN["bearman_main_race_bonus"], DESIGN["bearman_main_race_bonus_target_pos"],
         DESIGN["bearman_main_breakout_clause"], 0),
    )


def step_mentalities(cur):
    for k, mk, ok in [("Hamilton","hamilton_mentality","hamilton_mentality_opinion"),
                      ("Verstappen","verstappen_mentality","verstappen_mentality_opinion"),
                      ("Perez","perez_mentality","perez_mentality_opinion")]:
        cur.execute("UPDATE Staff_State SET Mentality=?, MentalityOpinion=? WHERE StaffID=?;",
                    (DESIGN[mk], DESIGN[ok], DRIVERS[k]))


def step_mentor_link(cur):
    for sid in (DRIVERS["Hamilton"], DRIVERS["Antonelli"]):
        cur.execute("UPDATE Staff_Mentality_AreaOpinions SET Opinion=1 WHERE StaffID=?;", (sid,))


def step_williams_livery(cur):
    cur.execute("UPDATE Teams_Colours SET Colour=? WHERE TeamID=?;",
                (DESIGN["williams_livery_colour"], TEAMS["Williams"]))


def step_hamilton_principal(cur):
    cur.execute("DELETE FROM Staff_Contracts WHERE StaffID=? AND ContractType=3;", (DRIVERS["Hamilton"],))
    cur.execute(
        "INSERT INTO Staff_Contracts (StaffID, ContractType, TeamID, PosInTeam, "
        "StartDay, EndSeason, Salary, StartingBonus, RaceBonus, "
        "RaceBonusTargetPos, BreakoutClause, AffiliateDualRoleClause) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?);",
        (DRIVERS["Hamilton"], 3, TEAMS["Ferrari"], 1,
         DESIGN["hamilton_tp_start_day"], DESIGN["hamilton_tp_end_season"],
         DESIGN["hamilton_tp_salary"], 0, 0, 0, 0.0, 0),
    )


def step_ferrari_tp_handover(cur):
    cur.execute("UPDATE Staff_Contracts SET EndSeason=? WHERE StaffID=? AND ContractType=0;",
                (DESIGN["ioverno_new_end_season"], DESIGN["ioverno_id"]))


def step_piastri_rising(cur):
    cur.execute("UPDATE Staff_DriverData SET Improvability=?, TargetMarketability=? WHERE StaffID=?;",
                (DESIGN["piastri_improvability"], DESIGN["piastri_target_marketability"],
                 DRIVERS["Piastri"]))


def step_williams_2025_breakthrough(cur):
    stats = DESIGN["williams_cornering_stats"]
    ph = ",".join(["?"] * len(stats))
    cur.execute(
        f"UPDATE Parts_TeamExpertise SET NextSeasonExpertise = MAX(NextSeasonExpertise, ?) "
        f"WHERE TeamID=? AND PartStat IN ({ph});",
        (DESIGN["williams_2025_cornering"], TEAMS["Williams"], *stats),
    )
    cur.execute("UPDATE Parts_TeamExpertise SET NextSeasonExpertise = MAX(NextSeasonExpertise, ?) "
                "WHERE TeamID=?;",
                (DESIGN["williams_2025_general_floor"], TEAMS["Williams"]))


def step_teammate_rivalries(cur):
    cur.execute(
        "UPDATE Staff_DriverRivalries_Constants SET "
        "PtsMultiplier_Teammates = ?, PtsMultiplier_PreExistingRivalry = ?;",
        (DESIGN["teammate_rivalry_multiplier"], DESIGN["preexisting_rivalry_multiplier"]),
    )


def step_norris_tempted(cur):
    cur.execute("UPDATE Staff_Contracts SET EndSeason=? WHERE StaffID=? AND TeamID=? AND ContractType=0;",
                (DESIGN["norris_contract_end"], DRIVERS["Norris"], TEAMS["McLaren"]))
    cur.execute("UPDATE Staff_DriverData SET TargetMarketability=? WHERE StaffID=?;",
                (DESIGN["norris_target_marketability"], DRIVERS["Norris"]))


def step_dynasty_history(cur):
    cur.execute("UPDATE Teams_RaceRecordBeforeGameStart SET "
                "TotalConstructorChampionshipWins = TotalConstructorChampionshipWins + 5, "
                "TotalDriverChampionshipWins = TotalDriverChampionshipWins + 5, "
                "LastWin=2023 WHERE TeamID=?;", (TEAMS["Ferrari"],))
    cur.execute("UPDATE Teams_RaceRecordBeforeGameStart SET "
                "TotalConstructorChampionshipWins = MAX(0, TotalConstructorChampionshipWins - 2), "
                "TotalDriverChampionshipWins = MAX(0, TotalDriverChampionshipWins - 3) "
                "WHERE TeamID=?;", (TEAMS["RedBull"],))
    cur.execute("UPDATE Teams_RaceRecordBeforeGameStart SET "
                "TotalConstructorChampionshipWins = MAX(0, TotalConstructorChampionshipWins - 3), "
                "TotalDriverChampionshipWins = MAX(0, TotalDriverChampionshipWins - 2) "
                "WHERE TeamID=?;", (TEAMS["Mercedes"],))
    cur.execute("UPDATE Staff_Driver_RaceRecordBeforeGameStart SET "
                "TotalChampionshipWins = TotalChampionshipWins + 4, "
                "BestChampionPlace=1, BestChampionshipYear=2023 "
                "WHERE StaffID=? AND Formula=1;", (DRIVERS["Leclerc"],))
    cur.execute("UPDATE Staff_Driver_RaceRecordBeforeGameStart SET "
                "TotalChampionshipWins = TotalChampionshipWins + 1, "
                "BestChampionshipYear = 2019 "
                "WHERE StaffID=? AND Formula=1;", (DRIVERS["Vettel"],))
    # Hamilton: -2 (lost 2019 & 2020 to Vettel/Leclerc) + 2 (alt-wins
    # 2009 no-Brawn, 2016 beats-Rosberg) = NET 0. He stays at his
    # real-life 7 WDCs going into 2024. 2024 farewell = his 8th. See LORE.md.
    cur.execute("UPDATE Staff_Driver_RaceRecordBeforeGameStart SET "
                "TotalChampionshipWins=0, BestChampionPlace=2 "
                "WHERE StaffID=? AND Formula=1;", (DRIVERS["Verstappen"],))


def step_per_season_history(cur):
    """Write 2019-2023 alt-history into Staff_Driver_RaceRecordPerSeason.
    Each (StaffID, SeasonID) pair gets its current rows wiped (across any
    team) and replaced with the alt-history row(s) below."""
    # First wipe existing rows for the (driver, season) pairs we're replacing
    affected = {(DRIVERS[name], year) for (name, year, *_rest) in ALT_HISTORY}
    for sid, season in affected:
        cur.execute(
            "DELETE FROM Staff_Driver_RaceRecordPerSeason "
            "WHERE StaffID = ? AND SeasonID = ?;",
            (sid, season),
        )
    # Now insert
    for (name, season, team, place, wins, podiums, poles,
         starts, finishes, points, champ_wins) in ALT_HISTORY:
        cur.execute(
            "INSERT INTO Staff_Driver_RaceRecordPerSeason "
            "(StaffID, SeasonID, TeamID, BestChampionPlace, "
            " BestChampionshipYear, TotalChampionshipWins, "
            " TotalWins, TotalPodiums, TotalPoles, TotalStarts, "
            " TotalFinishes, TotalPointsScored, TotalPointsScoringFinishes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);",
            (DRIVERS[name], season, TEAMS[team], place,
             season if champ_wins else None, champ_wins,
             wins, podiums, poles, starts, finishes, points,
             # PointsScoringFinishes ≈ podiums + a few extra
             max(podiums, starts - finishes if (starts - finishes) > 0 else podiums + 2)),
        )


def step_dynasty_aftermath(cur):
    for name, delta in DYNASTY_AFTERMATH.items():
        _apply_stat_delta(cur, DRIVERS[name], delta)


def step_hamilton_farewell_fire(cur):
    _apply_stat_delta(cur, DRIVERS["Hamilton"], DESIGN["hamilton_farewell_stat_boost"])
    cur.execute("UPDATE Staff_DriverData SET Aggression=? WHERE StaffID=?;",
                (DESIGN["hamilton_farewell_aggression"], DRIVERS["Hamilton"]))



# Race-results helper: distribute season wins across races round-robin.
def _distribute_wins(season_wins_by_driver: dict, n_races: int) -> list:
    counts = {d: 0 for d in season_wins_by_driver}
    targets = season_wins_by_driver
    result = []
    for _ in range(n_races):
        # Always pick the eligible driver with the smallest used/target ratio
        eligible = [d for d in counts if counts[d] < targets[d]]
        eligible.sort(key=lambda d: (counts[d] / max(1, targets[d]), d))
        winner = eligible[0]
        counts[winner] += 1
        result.append(winner)
    return result


# Wins distribution per dynasty season — totals must match races per year.
WINS_PER_SEASON = {
    # year: ({driver_name: wins}, n_races)
    2019: ({"Vettel": 10, "Leclerc": 4, "Hamilton": 5, "Verstappen": 2}, 21),
    2020: ({"Leclerc": 9, "Hamilton": 4, "Vettel": 2, "Verstappen": 2}, 17),
    2021: ({"Leclerc": 11, "Hamilton": 7, "Verstappen": 4}, 22),
    2022: ({"Leclerc": 12, "Hamilton": 6, "Verstappen": 4}, 22),
    2023: ({"Leclerc": 14, "Hamilton": 5, "Verstappen": 3}, 22),
}

# Team each driver raced for in each dynasty year.
DYNASTY_TEAM_OF = {
    ("Vettel", 2019):     TEAMS["Ferrari"],
    ("Vettel", 2020):     TEAMS["Ferrari"],
    ("Leclerc", 2019):    TEAMS["Ferrari"],
    ("Leclerc", 2020):    TEAMS["Ferrari"],
    ("Leclerc", 2021):    TEAMS["Ferrari"],
    ("Leclerc", 2022):    TEAMS["Ferrari"],
    ("Leclerc", 2023):    TEAMS["Ferrari"],
    ("Hamilton", 2019):   TEAMS["Mercedes"],
    ("Hamilton", 2020):   TEAMS["Mercedes"],
    ("Hamilton", 2021):   TEAMS["Ferrari"],
    ("Hamilton", 2022):   TEAMS["Ferrari"],
    ("Hamilton", 2023):   TEAMS["Ferrari"],
    ("Verstappen", 2019): TEAMS["RedBull"],
    ("Verstappen", 2020): TEAMS["RedBull"],
    ("Verstappen", 2021): TEAMS["RedBull"],
    ("Verstappen", 2022): TEAMS["RedBull"],
    ("Verstappen", 2023): TEAMS["RedBull"],
}


def step_per_season_standings(cur):
    """Rewrite Races_DriverStandings + Races_TeamStandings so the per-season
    UI shows Leclerc as 4× champion, Vettel as 2019 champion, Ferrari WCC
    every year 2019-2023. Hamilton 2nd every dynasty year."""
    # Driver standings — top 3 protagonists per dynasty year.
    standings = {
        2019: [("Vettel", 1, 420), ("Hamilton", 2, 340), ("Leclerc", 3, 280), ("Verstappen", 4, 250)],
        2020: [("Leclerc", 1, 350), ("Hamilton", 2, 230), ("Verstappen", 3, 214), ("Vettel", 4, 180)],
        2021: [("Leclerc", 1, 410), ("Hamilton", 2, 320), ("Verstappen", 3, 280)],
        2022: [("Leclerc", 1, 430), ("Hamilton", 2, 310), ("Verstappen", 3, 320)],
        2023: [("Leclerc", 1, 480), ("Hamilton", 2, 280), ("Verstappen", 3, 330)],
    }
    for season, rows in standings.items():
        for name, pos, pts in rows:
            cur.execute(
                "UPDATE Races_DriverStandings SET Position=?, Points=? "
                "WHERE SeasonID=? AND DriverID=? AND RaceFormula=1;",
                (pos, pts, season, DRIVERS[name]),
            )
    # Team standings — Ferrari 1st every dynasty year.
    for season in range(2019, 2024):
        cur.execute(
            "UPDATE Races_TeamStandings SET Position=1, "
            "Points = MAX(Points, 600) "
            "WHERE SeasonID=? AND TeamID=? AND RaceFormula=1;",
            (season, TEAMS["Ferrari"]),
        )
        # Mercedes/Red Bull demoted in the dynasty years they used to win
        for tid, new_pos in ((TEAMS["Mercedes"], 2), (TEAMS["RedBull"], 3)):
            cur.execute(
                "UPDATE Races_TeamStandings SET Position=? "
                "WHERE SeasonID=? AND TeamID=? AND RaceFormula=1;",
                (new_pos, season, tid),
            )


def step_per_race_history(cur):
    """Write race-by-race winners for every race in 2019-2023 into
    Races_Results. Drives the 'past winners at this track' UI for those
    seasons. Distributes each driver's season wins evenly across races."""
    # First wipe FinishingPos=1 (winner) rows in 2019-2023 so we can replace
    cur.execute(
        "DELETE FROM Races_Results "
        "WHERE Season BETWEEN 2019 AND 2023 AND FinishingPos = 1;"
    )
    for season, (wins, n_races) in WINS_PER_SEASON.items():
        winners = _distribute_wins(wins, n_races)
        for race_idx, winner in enumerate(winners, start=1):
            team_id = DYNASTY_TEAM_OF[(winner, season)]
            cur.execute(
                "INSERT INTO Races_Results "
                "  (Season, RaceID, FinishingPos, DriverID, TeamID, "
                "   Laps, Time, FastestLap, Points, DNF, "
                "   SuccessfulOvertakes, FailedOvertakes, "
                "   SuccessfulDefends, FailedDefends, "
                "   SafetyCarDeployments, VirtualSafetyCarDeployments, "
                "   StartingPos, FuelUsed, Performance) "
                "VALUES (?,?,1,?,?, 55, 5500.0, 90.5, 25, 0, "
                "        0, 0, 0, 0, 0, 0, 1, 110, 2);",
                (season, race_idx, DRIVERS[winner], team_id),
            )

STEPS = [
    ("driver moves",            step_driver_moves),
    ("affiliate swap",          step_affiliate_swap),
    ("Williams drivers",        step_williams_drivers),
    ("Verstappen tweaks",       step_verstappen),
    ("wildcards",               step_wildcards),
    ("team balance",            step_team_balance),
    ("Williams cornering",      step_williams_cornering),
    ("Ferrari engine boost",    step_ferrari_engine_boost),
    ("slow-rise wildcards",     step_slowrise_wildcards),
    ("Williams design rollout", step_williams_design_rollout),
    ("Red Bull car strip",      step_redbull_car_strip),
    ("Red Bull pit crew nerf",  step_redbull_pitcrew_nerf),
    ("marketability",           step_marketability),
    ("team finances",           step_team_finances),
    ("board objectives",        step_board_objectives),
    ("Vettel race engineer",    step_vettel_strategist),
    ("Bearman 2027 Mercedes",   step_bearman_future_main),
    ("mentalities",             step_mentalities),
    ("mentor link",             step_mentor_link),
    ("Williams livery",         step_williams_livery),
    ("Hamilton TP 2025",        step_hamilton_principal),
    ("Ferrari TP handover",     step_ferrari_tp_handover),
    ("Piastri rising",          step_piastri_rising),
    ("Williams 2025 breakout",  step_williams_2025_breakthrough),
    ("teammate rivalries",      step_teammate_rivalries),
    ("Norris tempted",          step_norris_tempted),
    ("dynasty history",         step_dynasty_history),
    ("per-season history",      step_per_season_history),
    ("per-season standings",    step_per_season_standings),
    ("per-race history",        step_per_race_history),
    ("dynasty aftermath",       step_dynasty_aftermath),
    ("Hamilton farewell fire",  step_hamilton_farewell_fire),
]


def apply(db_path):
    bak = _backup(db_path)
    print(f"backup: {bak}")
    con = sqlite3.connect(db_path, isolation_level=None)
    try:
        con.execute("PRAGMA journal_mode = MEMORY;")
        con.execute("PRAGMA synchronous = OFF;")
        con.execute("PRAGMA temp_store = MEMORY;")
        con.execute("BEGIN;")
        cur = con.cursor()
        try:
            for name, fn in STEPS:
                print(f"  running: {name}")
                fn(cur)
            con.execute("COMMIT;")
            print("committed.")
        except Exception:
            con.execute("ROLLBACK;")
            print("ERROR: rolled back, DB unchanged.")
            raise
    finally:
        con.close()


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("Usage: python scarlet_dynasty.py <main.db>\n")
        return 2
    apply(pathlib.Path(argv[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
