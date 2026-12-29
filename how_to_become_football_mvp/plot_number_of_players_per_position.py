"""How the positions of the 500 most valuable players changed over time."""

import pandas as pd
import plotly.graph_objects as go


TOP_PLAYERS = 500
HIGHLIGHTS = {
    "Left Winger": "#66B2FF",
    "Right Winger": "#0080FF",
    "Centre-Forward": "#FF6666",
}
CONTEXT_COLOR = "#D5D8D3"


def position_shares(valuations: pd.DataFrame, year: int) -> pd.Series:
    """Return each position's share of the most valuable players in a year."""
    df = valuations[valuations["year"] == year].drop_duplicates(subset="player_id")
    df = df.sort_values(by="market_value_in_eur", ascending=False).head(TOP_PLAYERS)
    return df.groupby("sub_position")["player_id"].count() / TOP_PLAYERS


def number_of_players_per_position_plot(year_from=2010, year_to=2023) -> go.Figure:
    valuations = pd.read_csv("data/player_valuations_with_age.csv")
    valuations["year"] = valuations["date"].str[:4].astype(int)
    years = list(range(year_from, year_to + 1))
    shares = pd.DataFrame({year: position_shares(valuations, year) for year in years})

    fig = go.Figure()
    annotations = []
    # Draw the context lines first so that the highlighted lines sit on top.
    context = [position for position in shares.index if position not in HIGHLIGHTS]
    for position in [*context, *HIGHLIGHTS]:
        highlighted = position in HIGHLIGHTS
        color = HIGHLIGHTS.get(position, CONTEXT_COLOR)
        fig.add_trace(
            go.Scatter(
                x=years,
                y=shares.loc[position],
                name=position,
                mode="lines+markers" if highlighted else "lines",
                marker=dict(color=color, size=10),
                line=dict(color=color, width=5 if highlighted else 2),
                connectgaps=True,
                hovertemplate="%{x}: %{y:.1%}",
            )
        )
        if highlighted:
            first, last = shares.loc[position, year_from], shares.loc[position, year_to]
            label = dict(
                showarrow=False, yanchor="middle", font=dict(family="Arial", size=16)
            )
            annotations += [
                dict(x=year_from, y=first, xanchor="right", xshift=-10,
                     text=f"{position} {first:.1%}", **label),
                dict(x=year_to, y=last, xanchor="left", xshift=10, text=f"{last:.1%}", **label),
            ]

    forwards = shares.loc["Centre-Forward"]
    fig.update_layout(
        width=900,
        height=600,
        title=dict(
            text="But maybe it's better to be a winger than a centre forward<br>"
            f"<sup>Centre-forwards fell from {forwards[year_from]:.0%} to {forwards[year_to]:.0%} "
            f"of the {TOP_PLAYERS} most valuable players. Other positions in grey.</sup>",
            font_size=26,
            font_family="Arial",
            x=0.05,
        ),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 0.22]),
        xaxis=dict(
            tickfont_size=16,
            showgrid=False,
            zeroline=False,
            range=[year_from - 0.3, year_to + 0.3],
            tickvals=[year_from, year_to],
        ),
        showlegend=False,
        plot_bgcolor="white",
        margin=dict(l=180, r=70, t=100, b=50),
        annotations=annotations,
    )
    return fig


if __name__ == "__main__":
    number_of_players_per_position_plot().show()
