"""Three cities whose weekly MDMA pattern differs from the European average."""

import plotly.graph_objects as go

from wastewater_data import (
    DAYS, SOURCE_ANNOTATION, YEAR, base_layout, load_normalized_data, title_annotation,
)


# Chosen from the cities whose week correlates least with the average pattern.
# "Prague (2)" is the name of the sampling site in the dataset.
CITIES = {
    "Prague (2)": ("Prague", "rgb(153, 204, 255)"),
    "Zagreb": ("Zagreb", "rgb(255, 153, 255)"),
    "Tampere": ("Tampere", "rgb(255, 204, 153)"),
}


def create_mdma_outliers_plot() -> tuple[go.Figure, str]:
    """Return the figure and its short title for narrow screens."""
    df = load_normalized_data()
    mdma = df[df["Metabolite"] == "MDMA"].set_index("City")[DAYS]
    series = [
        (label, mdma.loc[city], color, "solid") for city, (label, color) in CITIES.items()
    ]
    series.append(("Average trend", mdma.mean(), "rgb(30, 30, 30)", "dot"))

    fig = go.Figure()
    title = "Three cities that peak before the weekend"
    annotations = [
        title_annotation(
            title, f"MDMA in wastewater, {YEAR}. 100% = a city's daily average.",
        ),
        SOURCE_ANNOTATION,
    ]
    label_style = dict(showarrow=False, yanchor="middle", font=dict(family="Arial", size=16))

    for label, values, color, dash in series:
        fig.add_trace(go.Scatter(
            x=DAYS, y=values, mode="lines", name=label,
            line=dict(color=color, width=3, dash=dash), hovertemplate="%{x}: %{y:.0%}",
        ))
        fig.add_trace(go.Scatter(
            x=[DAYS[0], DAYS[-1]], y=[values.iloc[0], values.iloc[-1]], mode="markers",
            marker=dict(color=color, size=6), showlegend=False, hoverinfo="skip",
        ))
        annotations.append(dict(
            x=DAYS[0], y=values.iloc[0], xanchor="right", xshift=-7,
            text=f"{label} {values.iloc[0]:.0%}", **label_style,
        ))
        annotations.append(dict(
            x=DAYS[-1], y=values.iloc[-1], xanchor="left", xshift=7,
            text=f"{values.iloc[-1]:.0%}", **label_style,
        ))
        if dash == "solid":
            annotations.append(dict(
                x=values.idxmax(), y=values.max(), xshift=10, yshift=10,
                text=f"{values.max():.0%}", showarrow=False, font=dict(family="Arial", size=14),
            ))

    fig.update_layout(annotations=annotations, **base_layout(left=140, right=60))
    mobile_title = f"Three cities that peak<br>before the weekend<br><sup>MDMA, {YEAR}. 100% = a city's daily average</sup>"
    return fig, mobile_title


if __name__ == "__main__":
    create_mdma_outliers_plot()[0].show()
