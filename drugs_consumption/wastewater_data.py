"""Load the 2022 wastewater data used by both charts."""

from pathlib import Path

import pandas as pd


DATA_FILE = Path(__file__).resolve().parent / "data" / "ww-data-long-2023-05-02.csv"
YEAR = 2022
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
SOURCE_ANNOTATION = dict(
    xref="paper", yref="paper", x=0.5, y=-0.1, xanchor="center", yanchor="top",
    text='Source: <a href="https://www.emcdda.europa.eu/publications/html/'
         'pods/waste-water-analysis_en#wastewaterData">EMCDDA</a>',
    font=dict(family="Arial", size=12, color="rgb(150,150,150)"),
    showarrow=False,
)


def load_normalized_data() -> pd.DataFrame:
    """Return complete rows with each day as a share of that city's daily mean.

    A value of 1 (shown as 100%) is an average day for that city and drug, so
    cities of different sizes can be compared directly.
    """
    df = pd.read_csv(DATA_FILE).dropna()
    df = df[(df["Year"] == YEAR) & (df["Daily mean"] != 0)].copy()
    df[DAYS] = df[DAYS].div(df["Daily mean"], axis=0)
    return df


def title_annotation(title: str, subtitle: str) -> dict:
    return dict(
        xref="paper", yref="paper", x=0.0, y=1.05, xanchor="left", yanchor="bottom",
        align="left", text=f"{title}<br><sup>{subtitle}</sup>",
        font=dict(family="Arial", size=20, color="rgb(37,37,37)"), showarrow=False,
    )


def base_layout(left: int, right: int) -> dict:
    return dict(
        xaxis=dict(
            showline=True, showgrid=False, linecolor="rgb(204, 204, 204)", linewidth=2,
            # Fixed range: labels beside the lines would otherwise shrink the plot.
            range=[-0.2, 6.2], tickangle=0, ticks="outside", tickfont=dict(family="Arial", size=11, color="rgb(82, 82, 82)"),
        ),
        yaxis=dict(showgrid=False, zeroline=False, showline=False, showticklabels=False),
        height=600,
        autosize=True,
        margin=dict(autoexpand=False, l=left, r=right, t=110),
        showlegend=False,
        plot_bgcolor="white",
    )
