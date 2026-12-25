"""Export the Dash app's charts for use in a static portfolio preview."""

from pathlib import Path

import plotly.io as pio

from bar_plot_clubs import create_plot_club_increasing_value
from plot_number_of_players_per_position import number_of_players_per_position_plot
from plot_leagues import plot_leagues
from plot_managers import plot_best_managers
from plot_value_diff_by_position import create_plot_value_per_position


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "static" / "charts" / "football"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    charts = {
        "average_market_value.html": create_plot_value_per_position(),
        "plot_value_difference_in_positions.html": number_of_players_per_position_plot(),
        "league.html": plot_leagues(),
        "manager.html": plot_best_managers(),
        "clubs-defenders.html": create_plot_club_increasing_value("Defenders"),
        "clubs-midfielders.html": create_plot_club_increasing_value("Midfielders"),
        "clubs-attackers.html": create_plot_club_increasing_value("Attackers"),
    }

    for filename, figure in charts.items():
        figure.update_layout(width=None, height=600, autosize=True)
        pio.write_html(
            figure,
            file=OUTPUT_DIR / filename,
            include_plotlyjs="directory",
            full_html=True,
            config={"responsive": True},
        )


if __name__ == "__main__":
    main()
