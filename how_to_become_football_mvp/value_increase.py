"""Calculate how quickly young players' market value grows by club, league and manager.

For each group, take players first valued there before age 21, keep their valuations
up to age 24, and require more than one year between the first and last valuation.
Each player's growth is annualised: (last value / first value) ** (1 / years).
The result is the group median, so 1.5 means a typical value multiplied by 1.5 a year.

This describes an association. It does not show that a club or manager caused the growth.
"""

from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data"
MAX_START_AGE = 21
MAX_AGE = 24
MIN_YEARS = 1
CLUBS_PER_POSITION = 10

# Smallest number of players a group needs before it is ranked.
MIN_PLAYERS = 10
MIN_PLAYERS_MANAGER = 8
MIN_PLAYERS_POSITION = 6

POSITIONS = {"Defender": "Defender", "Midfield": "Midfielder", "Attack": "Attacker"}

# The Scottish league is left out: the map has one shape for the whole UK,
# and it shows the English league.
LEAGUE_COUNTRIES = {
    "BE1": "BEL", "DK1": "DNK", "ES1": "ESP", "FR1": "FRA", "GB1": "GBR", "GR1": "GRC",
    "IT1": "ITA", "L1": "DEU", "NL1": "NLD", "PO1": "PRT", "RU1": "RUS", "TR1": "TUR",
    "UKR1": "UKR",
}


def load_valuations() -> pd.DataFrame:
    """Load player valuations with the club, league and manager at the time."""
    df = pd.read_csv(DATA_DIR / "player_valuations_with_age_and_club.csv")
    clubs = pd.read_csv(
        DATA_DIR / "clubs.csv", usecols=["club_id", "domestic_competition_id", "name"]
    ).rename(columns={"club_id": "player_club_id", "name": "club_name"})
    managers = pd.read_csv(DATA_DIR / "manager_data.csv")

    df["manager"] = None
    club_rows = df.groupby("player_club_id").groups
    for spell in managers.itertuples():
        rows = club_rows.get(spell.club_id)
        if rows is None:
            continue
        in_spell = df.loc[rows, "date"].between(spell.first_game, spell.last_game)
        df.loc[rows[in_spell], "manager"] = spell.manager

    return df.merge(clubs, on="player_club_id", how="left")


def value_increase(valuations: pd.DataFrame, group: str, min_players: int) -> pd.DataFrame:
    """Return the median yearly value multiplier and player count for each group."""
    young = valuations[valuations["age_at_valuation"] < MAX_AGE].sort_values("date")
    players = (
        young.groupby([group, "player_id"])
        .agg(
            first_value=("market_value_in_eur", "first"),
            last_value=("market_value_in_eur", "last"),
            first_age=("age_at_valuation", "first"),
            last_age=("age_at_valuation", "last"),
        )
        .reset_index()
    )
    players["years"] = players["last_age"] - players["first_age"]
    players = players[(players["years"] > MIN_YEARS) & (players["first_age"] < MAX_START_AGE)]
    growth = (players["last_value"] / players["first_value"]) ** (1 / players["years"])

    result = growth.groupby(players[group]).agg(value_increase="median", players="size")
    result = result[result["players"] >= min_players]
    return result.sort_values("value_increase", ascending=False).reset_index()


def main() -> None:
    valuations = load_valuations()

    leagues = value_increase(valuations, "domestic_competition_id", MIN_PLAYERS)
    leagues["country"] = leagues["domestic_competition_id"].map(LEAGUE_COUNTRIES)
    leagues.dropna(subset="country").to_csv(
        DATA_DIR / "league_value_increase_all.csv", index=False
    )

    value_increase(valuations, "manager", MIN_PLAYERS_MANAGER).to_csv(
        DATA_DIR / "manager_value_increase_all.csv", index=False
    )

    club_names = valuations.drop_duplicates("player_club_id").set_index("player_club_id")[
        "club_name"
    ]
    best_clubs = []
    for position, label in POSITIONS.items():
        clubs = value_increase(
            valuations[valuations["position"] == position], "player_club_id", MIN_PLAYERS_POSITION
        ).head(CLUBS_PER_POSITION)
        clubs.insert(0, "position", label)
        clubs.insert(2, "club_name", clubs["player_club_id"].map(club_names))
        best_clubs.append(clubs)
    pd.concat(best_clubs).to_csv(DATA_DIR / "club_value_increase.csv", index=False)


if __name__ == "__main__":
    main()
