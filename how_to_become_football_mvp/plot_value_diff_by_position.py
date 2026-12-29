"""Mean value of the most valuable players in the top five leagues, by position."""

import pandas as pd
import plotly.graph_objects as go


YEAR = 2023
TOP_PLAYERS = 500
MIN_PLAYERS = 5
MAX_CIRCLE_SIZE = 56
FIELD_LINE = dict(color="#B9BFBA", width=2)

COLORS = {
    "Goalkeeper": "#CCE47E",
    "Defender": "#A9D78E",
    "Midfielder": "#9DC3C2",
    "Attacker": "#6B97C3",
}
SMALL_SAMPLE_COLOR = "#E3E5E1"

# Position: (x, y, group). The pitch runs from the bottom goal to the top goal.
POSITIONS = {
    "Goalkeeper": (0, 0, "Goalkeeper"),
    "Centre-Back": (0, 0.85, "Defender"),
    "Left-Back": (-0.85, 1, "Defender"),
    "Right-Back": (0.85, 1, "Defender"),
    "Defensive Midfield": (0, 1.65, "Midfielder"),
    "Central Midfield": (0, 2.4, "Midfielder"),
    "Left Midfield": (-0.85, 2.4, "Midfielder"),
    "Right Midfield": (0.85, 2.4, "Midfielder"),
    "Attacking Midfield": (0, 3.15, "Midfielder"),
    "Second Striker": (0, 3.9, "Attacker"),
    "Left Winger": (-0.85, 4.1, "Attacker"),
    "Right Winger": (0.85, 4.1, "Attacker"),
    "Centre-Forward": (0, 4.8, "Attacker"),
}


def filter_only_players_from_top5(df):
    df2 = pd.read_csv("data/player_valuations_with_age_and_club.csv")
    transfers = pd.read_csv("data/club_transfers.csv")
    transfers = transfers[transfers["league"] != "Arab"]
    clubs = pd.read_csv("data/clubs.csv")
    top5_league_club_ids = clubs[clubs["name"].isin(transfers["Club"].unique())][
        "club_id"
    ].unique()
    df = df.merge(
        df2[["player_id", "date", "player_club_id"]], on=["player_id", "date"]
    )
    return df[df["player_club_id"].isin(top5_league_club_ids)]


def values_per_position(df: pd.DataFrame) -> pd.DataFrame:
    """Return the mean value and player count for each position."""
    df = df[df["date"].str.startswith(str(YEAR))].drop_duplicates(subset="player_id")
    df = df.sort_values(by="market_value_in_eur", ascending=False).head(TOP_PLAYERS)
    return df.groupby("sub_position")["market_value_in_eur"].agg(["mean", "count"])


def add_field(fig: go.Figure) -> None:
    """Draw the pitch, halfway line, centre circle and penalty areas."""
    shapes = [
        ("rect", -1.3, -0.4, 1.3, 5.2),
        ("line", -1.3, 2.4, 1.3, 2.4),
        ("circle", -0.35, 1.91, 0.35, 2.89),
        ("rect", -0.77, -0.4, 0.77, 0.48),
        ("rect", -0.77, 4.32, 0.77, 5.2),
    ]
    for kind, x0, y0, x1, y1 in shapes:
        fig.add_shape(type=kind, x0=x0, y0=y0, x1=x1, y1=y1, line=FIELD_LINE, layer="below")


def create_plot_value_per_position() -> go.Figure:
    valuations = pd.read_csv("data/player_valuations_with_age.csv")
    stats = values_per_position(filter_only_players_from_top5(valuations)).loc[list(POSITIONS)]
    # Circle area, not diameter, is proportional to value.
    sizes = MAX_CIRCLE_SIZE * (stats["mean"] / stats["mean"].max()) ** 0.5
    enough_players = stats["count"] >= MIN_PLAYERS
    xs, ys, groups = zip(*POSITIONS.values())

    fig = go.Figure(
        go.Scatter(
            x=xs,
            y=ys,
            mode="markers+text",
            marker=dict(
                size=sizes,
                color=[
                    COLORS[group] if enough else SMALL_SAMPLE_COLOR
                    for group, enough in zip(groups, enough_players)
                ],
                opacity=1,
            ),
            text=[f"{value / 1_000_000:.1f}M" for value in stats["mean"]],
            textfont=dict(family="Arial", size=13, color="black"),
            customdata=list(zip(POSITIONS, stats["count"])),
            hovertemplate="%{customdata[0]}: €%{text}<br>%{customdata[1]} players<extra></extra>",
        )
    )
    add_field(fig)
    fig.update_layout(
        annotations=[
            dict(
                x=x, y=y, yshift=-(size / 2 + 8), text=position, showarrow=False,
                font=dict(family="Arial", size=12, color="#202B2A"),
            )
            for position, x, y, size in zip(POSITIONS, xs, ys, sizes)
        ],
        width=700,
        height=740,
        margin=dict(l=30, r=30, t=90, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        title=dict(
            text="Left wingers have the highest average value<br>"
            f"<sup>Mean value in euros, {TOP_PLAYERS} most valuable players in the top five leagues, "
            f"{YEAR}. Grey: fewer than {MIN_PLAYERS} players.</sup>",
            font_size=24,
            font_family="Arial",
            x=0.05,
        ),
        xaxis=dict(visible=False, range=[-1.35, 1.35]),
        # The ratio gives the pitch its real 68 x 105 m proportions.
        yaxis=dict(visible=False, range=[-0.45, 5.25], scaleanchor="x", scaleratio=0.717),
        showlegend=False,
    )
    return fig


if __name__ == "__main__":
    create_plot_value_per_position().show()
