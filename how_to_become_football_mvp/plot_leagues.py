"""Young players' value growth by the country of their league."""

import geopandas as gpd
import pandas as pd
import plotly.express as px


def plot_leagues():
    df = pd.read_csv("data/league_value_increase_all.csv")
    geojson = gpd.read_file("data/europe.geojson")

    fig = px.choropleth(
        df,
        geojson=geojson,
        locations="country",
        color="value_increase",
        locationmode="ISO-3",
        custom_data=["players"],
    )
    fig.update_traces(
        hovertemplate="%{location}: ×%{z:.2f} per year<br>%{customdata[0]} players<extra></extra>"
    )
    fig.update_layout(
        title=dict(
            text="I know you like pasta, but baguettes ain't bad either<br>"
            "<sup>Young players' value grows fastest in France, Denmark and England. "
            "Italy is lowest in the EU.</sup>",
            x=0.05,
            y=0.95,
            yanchor="top",
            font_size=26,
            font_family="Arial",
        ),
        geo=dict(
            bgcolor="#8ad6ff",
            lakecolor="#8ad6ff",
            projection_type="miller",
            scope="europe",
            lonaxis_range=[-15, 45],
            lataxis_range=[35, 62],
        ),
        margin=dict(l=0, r=0, t=100, b=0),
        width=900,
        height=600,
        coloraxis=dict(
            colorscale="viridis",
            cmin=df["value_increase"].min(),
            cmax=df["value_increase"].max(),
            colorbar=dict(
                title="Median yearly<br>value multiplier", tickprefix="×", tickformat=".2f"
            ),
        ),
    )
    return fig


if __name__ == "__main__":
    plot_leagues().show()
