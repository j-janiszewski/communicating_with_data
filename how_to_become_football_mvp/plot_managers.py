"""Managers with the fastest player value growth compared with three famous ones."""

import pandas as pd
import plotly.graph_objects as go
from PIL import Image


FAMOUS_MANAGERS = ["Pep Guardiola", "José Mourinho", "Carlo Ancelotti"]
PHOTO_WIDTH = 0.6


def load_photo(manager: str) -> Image.Image:
    """Load a cut-out photo without its empty border, so its height matches the value."""
    photo = Image.open(f"managers/{manager}.png").convert("RGBA")
    return photo.crop(photo.getchannel("A").getbbox())


def plot_best_managers() -> go.Figure:
    df = pd.read_csv("data/manager_value_increase_all.csv").sort_values(
        "value_increase", ascending=False
    )
    managers = pd.concat([df.head(3), df[df["manager"].isin(FAMOUS_MANAGERS)]])

    # Invisible bars position the labels; the photos are drawn in their place.
    fig = go.Figure(
        go.Bar(
            x=list(range(len(managers))),
            y=managers["value_increase"],
            marker=dict(color="rgba(0,0,0,0)", line_width=0),
            text=[
                f"×{value:.2f}<br>{players} players"
                for value, players in zip(managers["value_increase"], managers["players"])
            ],
            textposition="outside",
            textfont=dict(family="Arial", size=12, color="black"),
            cliponaxis=False,
            constraintext="none",
            hoverinfo="skip",
        )
    )
    for index, manager in enumerate(managers.itertuples()):
        fig.add_layout_image(
            source=load_photo(manager.manager),
            xref="x",
            yref="y",
            x=index,
            y=0,
            xanchor="center",
            yanchor="bottom",
            sizex=PHOTO_WIDTH,
            sizey=manager.value_increase,
            sizing="stretch",
        )

    group_label = dict(
        yref="paper", y=-0.14, yanchor="top", showarrow=False, font=dict(family="Arial", size=16)
    )
    fig.update_layout(
        title=dict(
            text="Wait for the right moment to join the superstar manager<br>"
            "<sup>Median yearly value multiplier for young players under each manager</sup>",
            font=dict(family="Arial", size=26),
            x=0.05,
        ),
        xaxis=dict(
            tickvals=list(range(len(managers))),
            ticktext=[name.replace(" ", "<br>", 1) for name in managers["manager"]],
            tickfont=dict(family="Arial", size=14),
            tickangle=0,
            range=[-0.5, len(managers) - 0.5],
            showgrid=False,
            zeroline=False,
        ),
        yaxis=dict(visible=False, range=[0, df["value_increase"].max() * 1.2]),
        annotations=[
            dict(x=1, text="<b>Highest value growth</b>", **group_label),
            dict(x=4, text="<b>Famous and successful</b>", **group_label),
        ],
        showlegend=False,
        margin=dict(l=30, r=30, t=100, b=110),
        plot_bgcolor="white",
    )
    return fig


if __name__ == "__main__":
    plot_best_managers().show()
