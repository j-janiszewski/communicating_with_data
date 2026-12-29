"""Average weekly pattern of each drug across European cities."""

import plotly.graph_objects as go

from wastewater_data import (
    DAYS, SOURCE_ANNOTATION, YEAR, base_layout, load_normalized_data, title_annotation,
)


# Highlighted drugs get a colour and a thicker line; the rest stay grey.
STYLES = {
    "MDMA": ("#42A5F5", 4),
    "amphetamine": ("#BDBDBD", 2),
    "cannabis": ("#66BB6A", 4),
    "cocaine": ("#FFD54F", 4),
    "ketamine": ("#757575", 2),
    "methamphetamine": ("#424242", 2),
}


def create_weekly_patterns_plot() -> tuple[go.Figure, str]:
    """Return the figure and its short title for narrow screens."""
    df = load_normalized_data()
    city_count = df["City"].nunique()
    patterns = df.groupby("Metabolite")[DAYS].mean()

    fig = go.Figure()
    annotations = [
        title_annotation(
            "When do Europeans do drugs?",
            f"Wastewater from {city_count} cities, {YEAR}. 100% = a city's daily average.",
        ),
        SOURCE_ANNOTATION,
    ]
    label = dict(showarrow=False, yanchor="middle", font=dict(family="Arial", size=16))

    for drug, (color, width) in STYLES.items():
        values = patterns.loc[drug]
        fig.add_trace(go.Scatter(
            x=DAYS, y=values, mode="lines", name=drug, line=dict(color=color, width=width),
            hovertemplate="%{x}: %{y:.0%}",
        ))
        fig.add_trace(go.Scatter(
            x=[DAYS[0], DAYS[-1]], y=[values.iloc[0], values.iloc[-1]], mode="markers",
            marker=dict(color=color, size=width * 2), showlegend=False, hoverinfo="skip",
        ))
        # Values that round to 99% would overlap the 100% label.
        if round(values.iloc[0] * 100) != 99:
            annotations.append(dict(
                x=DAYS[0], y=values.iloc[0], xanchor="right", xshift=-7,
                text=f"{values.iloc[0]:.0%}", **label,
            ))
        annotations.append(dict(
            x=DAYS[-1], y=values.iloc[-1], xanchor="left", xshift=7,
            text=f"{values.iloc[-1]:.0%} {drug}", **label,
        ))

    mdma = patterns.loc["MDMA"]
    annotations.append(dict(
        x=mdma.idxmin(), y=mdma.min(), xanchor="left", yanchor="bottom",
        text=f"{mdma.min():.0%}", font=dict(family="Arial", size=16),
        showarrow=True, arrowhead=2,
    ))
    fig.update_layout(annotations=annotations, **base_layout(left=50, right=195))
    mobile_title = (
        "When do Europeans do drugs?"
        f"<br><sup>{city_count} cities, {YEAR}. 100% = a city's daily average</sup>"
    )
    return fig, mobile_title


if __name__ == "__main__":
    create_weekly_patterns_plot()[0].show()
