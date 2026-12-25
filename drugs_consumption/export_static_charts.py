"""Prepare portfolio copies of the drug charts with responsive plot areas."""

from pathlib import Path
import json
import re


ROOT = Path(__file__).resolve().parent.parent
CHART_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "static" / "charts" / "drugs"
TITLE_PATTERN = (
    r'\{"align":"left","font":\{"color":"rgb\(37,37,37\)","family":"Arial","size":30\},'
    r'"showarrow":false,"text":".*?","x":0\.0,"xanchor":"left","xref":"paper",'
    r'"y":1\.05,"yanchor":"bottom","yref":"paper"\}'
)


def prepare_chart(source_name: str, output_name: str, title: str) -> None:
    source = (CHART_DIR / source_name).read_text()
    source, library_count = re.subn(
        r'<script type="text/javascript">/\*\*\n\* plotly\.js.*?</script>',
        '<script charset="utf-8" src="../football/plotly.min.js"></script>',
        source,
        count=1,
        flags=re.DOTALL,
    )
    def compact_title(match: re.Match) -> str:
        annotation = match.group(0).replace('"size":30', '"size":20', 1)
        return re.sub(
            r'"text":".*?"',
            lambda _: '"text":' + json.dumps(title),
            annotation,
            count=1,
        )

    source, title_count = re.subn(TITLE_PATTERN, compact_title, source, count=1)
    source, dimension_count = re.subn(
        r'("width":\d+,)?"height":(\d+)(?:,"autosize":(?:true|false))?',
        r'"height":\2,"autosize":true',
        source,
        count=1,
    )
    if library_count != 1 or title_count != 1 or dimension_count != 1:
        raise RuntimeError(
            f"Could not prepare {source_name}: library={library_count}, "
            f"title={title_count}, dimensions={dimension_count}"
        )
    source = re.sub(
        r'(<div id="[^"]+" class="plotly-graph-div" style="height:\d+px; )width:\d+px;',
        r'\1width:100%;',
        source,
        count=1,
    )
    source = re.sub(
        r'("margin":\{"autoexpand":false,)"l":\d+,"r":\d+,"t":110',
        r'\1"l":130,"r":100,"t":110',
        source,
        count=1,
    )
    (OUTPUT_DIR / output_name).write_text(source)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    prepare_chart(
        "pplot_weekly_trends.html",
        "weekly-patterns.html",
        "When do Europeans do drugs? <br><sup>Wastewater data from 86 cities show weekly patterns.</sup>",
    )
    prepare_chart(
        "plot2.html",
        "mdma-weekend.html",
        "MDMA patterns across three cities<br><sup>Prague, Zagreb and Tampere across the week.</sup>",
    )


if __name__ == "__main__":
    main()
