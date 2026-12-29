"""Clubs associated with the fastest value growth among young players."""

import pandas as pd
import plotly.graph_objects as go


COLORS = {
    "Defenders": "#A9D78E",
    "Midfielders": "#9DC3C2",
    "Attackers": "#6B97C3",
}


def create_plot_club_increasing_value(position: str) -> go.Figure:
    df = pd.read_csv("data/club_value_increase.csv")
    df = df[df["position"] == position[:-1]].sort_values("value_increase")

    fig = go.Figure(
        go.Bar(
            x=df["value_increase"],
            y=df["club_name"],
            orientation="h",
            marker_color=COLORS[position],
            text=[
                f"×{value:.2f} ({players} players)"
                for value, players in zip(df["value_increase"], df["players"])
            ],
            textposition="outside",
            textfont=dict(family="Arial", size=12, color="black"),
            cliponaxis=False,
            hoverinfo="skip",
        )
    )
    fig.update_layout(
        title=dict(
            text="If you have a chance, pick one of these clubs<br>"
            f"<sup>Median yearly value multiplier for young {position.lower()}</sup>",
            font_size=26,
            font_family="Arial",
            x=0.05,
        ),
        yaxis=dict(showgrid=False, automargin=True, ticksuffix=" "),
        xaxis=dict(
            visible=False, range=[0, df["value_increase"].max() * 1.4], fixedrange=True
        ),
        margin=dict(l=150, r=30, t=90, b=30),
        showlegend=False,
        plot_bgcolor="white",
    )
    return fig


if __name__ == "__main__":
    create_plot_club_increasing_value("Attackers").show()
