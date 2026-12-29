"""Export the football charts for the static site."""

import json
from dataclasses import dataclass, field
from pathlib import Path

import plotly.graph_objects as go
from plotly.offline import get_plotlyjs

from bar_plot_clubs import create_plot_club_increasing_value
from plot_leagues import plot_leagues
from plot_managers import plot_best_managers
from plot_number_of_players_per_position import number_of_players_per_position_plot
from plot_value_diff_by_position import create_plot_value_per_position


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "static" / "charts" / "football"

VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1" />'

MOBILE_LAYOUT_SCRIPT = r"""
const graph = document.getElementById("{plot_id}");
const mobile = __MOBILE_SETTINGS__;
const layout = graph.layout;
const original = {
  "height": layout.height,
  "title.text": layout.title.text,
  "title.font.size": layout.title.font.size,
  "font.size": layout.font?.size || 12,
  "xaxis.tickfont.size": layout.xaxis?.tickfont?.size || 12,
  "yaxis.tickfont.size": layout.yaxis?.tickfont?.size || 12,
  "margin.l": layout.margin.l,
  "margin.r": layout.margin.r,
  "margin.t": layout.margin.t,
  ...mobile.desktopLayout,
};
const compactLayout = {
  "height": mobile.height,
  "title.text": mobile.title,
  "title.font.size": 16,
  "font.size": 10,
  "xaxis.tickfont.size": 10,
  "yaxis.tickfont.size": 10,
  "margin.l": mobile.left,
  "margin.r": mobile.right,
  "margin.t": 76,
  ...mobile.layout,
};
(layout.annotations || []).forEach((item, index) => {
  const size = `annotations[${index}].font.size`;
  original[size] = item.font?.size || 12;
  compactLayout[size] = Math.min(original[size], 10);
  if (item.yshift && mobile.markerScale) {
    const shift = `annotations[${index}].yshift`;
    original[shift] = item.yshift;
    compactLayout[shift] = item.yshift * mobile.markerScale;
  }
});

// Text and marker sizes belong to the traces, so they need a separate update.
const originalTrace = {};
const compactTrace = {};
if (graph.data[0].textfont?.size) {
  originalTrace["textfont.size"] = graph.data[0].textfont.size;
  compactTrace["textfont.size"] = mobile.textSize;
}
if (mobile.markerScale) {
  const sizes = Array.from(graph.data[0].marker.size);
  originalTrace["marker.size"] = [sizes];
  compactTrace["marker.size"] = [sizes.map((size) => size * mobile.markerScale)];
}
if (layout.coloraxis) {
  // A slim colour bar leaves more room for the map. The mobile title names the metric.
  Object.assign(original, {
    "coloraxis.colorbar.thickness": 30,
    "coloraxis.colorbar.title.text": layout.coloraxis.colorbar.title.text,
  });
  Object.assign(compactLayout, {
    "coloraxis.colorbar.thickness": 10,
    "coloraxis.colorbar.title.text": "",
  });
}
let compact = null;

function fitChartToScreen() {
  const isCompact = window.matchMedia("(max-width: 560px)").matches;
  const width = graph.offsetWidth;
  if (!width) return;
  if (isCompact === compact) {
    if (width !== graph.layout.width) Plotly.relayout(graph, { width });
    return;
  }
  compact = isCompact;
  graph.style.height = `${isCompact ? mobile.height : original.height}px`;
  Plotly.update(
    graph,
    { ...(isCompact ? compactTrace : originalTrace) },
    { ...(isCompact ? compactLayout : original), width },
  );
}

// Setting a height turns off Plotly's own resizing, so follow the container's width.
// This also covers charts that load in a hidden tab, before their frame has a width.
new ResizeObserver(fitChartToScreen).observe(graph);
"""


@dataclass
class Chart:
    figure: go.Figure
    mobile_title: str
    height: int = 600
    mobile_height: int = 480
    mobile_left: int = 20
    mobile_right: int = 20
    mobile_text_size: int = 10
    mobile_marker_scale: float | None = None
    mobile_layout: dict = field(default_factory=dict)


def club_chart(position: str) -> Chart:
    figure = create_plot_club_increasing_value(position)
    longest_bar = max(figure.data[0].x)
    return Chart(
        figure,
        "If you have a chance,<br>pick one of these clubs"
        f"<br><sup>Median yearly value multiplier, young {position.lower()}</sup>",
        # Shorter bars leave room for their labels.
        mobile_layout={"xaxis.range": [0, longest_bar * 1.9]},
    )


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    charts = {
        "average_market_value.html": Chart(
            create_plot_value_per_position(),
            "Left wingers have the<br>highest average value"
            "<br><sup>Mean value in euros. Grey: fewer than 5 players</sup>",
            height=740,
            mobile_height=620,
            mobile_left=5,
            mobile_right=5,
            mobile_marker_scale=0.8,
            # Let the pitch stretch to keep the circles apart.
            mobile_layout={
                "yaxis.scaleanchor": False,
                "yaxis.range": [-0.55, 5.25],
                "xaxis.range": [-1.35, 1.35],
            },
        ),
        "plot_value_difference_in_positions.html": Chart(
            number_of_players_per_position_plot(),
            "Better a winger than<br>a centre forward?"
            "<br><sup>Share of the 500 most valuable players</sup>",
            mobile_left=115,
            mobile_right=45,
        ),
        "league.html": Chart(
            plot_leagues(),
            "I know you like pasta, but<br>baguettes ain't bad either"
            "<br><sup>Median yearly value multiplier, young players</sup>",
            mobile_left=0,
            mobile_right=0,
        ),
        "manager.html": Chart(
            plot_best_managers(),
            "Wait for the right moment to<br>join the superstar manager"
            "<br><sup>Median yearly value multiplier, young players</sup>",
            mobile_text_size=9,
            mobile_left=5,
            mobile_right=5,
            mobile_layout={
                "xaxis.tickfont.size": 9,
                # Wider photos look less squashed on a narrow screen.
                **{f"images[{index}].sizex": 0.95 for index in range(6)},
            },
        ),
        "clubs-defenders.html": club_chart("Defenders"),
        "clubs-midfielders.html": club_chart("Midfielders"),
        "clubs-attackers.html": club_chart("Attackers"),
    }

    for filename, chart in charts.items():
        chart.figure.update_layout(width=None, height=chart.height, autosize=True)
        settings = dict(
            title=chart.mobile_title,
            height=chart.mobile_height,
            left=chart.mobile_left,
            right=chart.mobile_right,
            textSize=chart.mobile_text_size,
            markerScale=chart.mobile_marker_scale,
            layout=chart.mobile_layout,
            # The original values of those settings, used when the screen widens again.
            desktopLayout={key: chart.figure.layout[key] for key in chart.mobile_layout},
        )
        html = chart.figure.to_html(
            include_plotlyjs="directory",
            post_script=MOBILE_LAYOUT_SCRIPT.replace(
                "__MOBILE_SETTINGS__", json.dumps(settings)
            ),
        )
        (OUTPUT_DIR / filename).write_text(
            html.replace("<head>", f"<head>{VIEWPORT}", 1), encoding="utf-8"
        )
    # to_html only links to Plotly, so write the shared copy here.
    (OUTPUT_DIR / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")


if __name__ == "__main__":
    main()
