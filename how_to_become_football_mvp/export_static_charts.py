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
        if filename == "average_market_value.html":
            figure.update_layout(height=700)
            figure.update_yaxes(scaleanchor="x", scaleratio=1)
        mobile_height = 540 if filename == "average_market_value.html" else 500
        mobile_layout_script = f"""
const graph = document.getElementById("{{plot_id}}");
const original = {{
  height: graph.layout.height,
  margin: {{ ...graph.layout.margin }},
  fontSize: graph.layout.font?.size || 12,
  xTickSize: graph.layout.xaxis?.tickfont?.size || 12,
  yTickSize: graph.layout.yaxis?.tickfont?.size || 12,
  titleSize: graph.layout.title?.font?.size || 24,
  annotationSizes: (graph.layout.annotations || []).map((item) => item.font?.size || 12),
}};
let compact = null;

function fitChartToScreen() {{
  const isCompact = window.matchMedia("(max-width: 560px)").matches;
  if (isCompact === compact) return;
  compact = isCompact;

  const changes = {{
    height: isCompact ? {mobile_height} : original.height,
    "title.font.size": isCompact ? 18 : original.titleSize,
    "font.size": isCompact ? 10 : original.fontSize,
    "xaxis.tickfont.size": isCompact ? 10 : original.xTickSize,
    "yaxis.tickfont.size": isCompact ? 10 : original.yTickSize,
    "margin.l": isCompact ? 36 : original.margin.l,
    "margin.r": isCompact ? 28 : original.margin.r,
    "margin.t": isCompact ? 66 : original.margin.t,
    "margin.b": isCompact ? 54 : original.margin.b,
  }};
  (graph.layout.annotations || []).forEach((item, index) => {{
    changes[`annotations[${{index}}].font.size`] = isCompact
      ? Math.min(original.annotationSizes[index], 10)
      : original.annotationSizes[index];
  }});
  Plotly.relayout(graph, changes);
}}

window.addEventListener("resize", fitChartToScreen);
fitChartToScreen();
"""
        pio.write_html(
            figure,
            file=OUTPUT_DIR / filename,
            include_plotlyjs="directory",
            full_html=True,
            config={"responsive": True},
            post_script=mobile_layout_script,
        )


if __name__ == "__main__":
    main()
