"""Export the wastewater charts for the static site."""

from pathlib import Path

from mdma_outliers_plot import create_mdma_outliers_plot
from mobile_chart import mobile_layout_script
from weekly_eu_trends_plot import create_weekly_patterns_plot


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "static" / "charts" / "drugs"
VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1" />'


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    charts = {
        "weekly-patterns.html": create_weekly_patterns_plot(),
        "mdma-weekend.html": create_mdma_outliers_plot(),
    }
    for filename, (figure, mobile_title) in charts.items():
        html = figure.to_html(
            # The football export writes this shared copy of Plotly.
            include_plotlyjs="../football/plotly.min.js",
            post_script=mobile_layout_script(mobile_title),
        )
        (OUTPUT_DIR / filename).write_text(
            html.replace("<head>", f"<head>{VIEWPORT}", 1), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
