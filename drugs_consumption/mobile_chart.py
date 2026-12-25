"""Responsive Plotly settings shared by the wastewater chart exporters."""


MOBILE_LAYOUT_SCRIPT = r"""
const graph = document.getElementById("{plot_id}");
const original = {
  height: graph.layout.height,
  margin: { ...graph.layout.margin },
  fontSize: graph.layout.font?.size || 12,
  showLegend: graph.layout.showlegend ?? false,
  xTickAngle: graph.layout.xaxis?.tickangle ?? "auto",
  xTickSize: graph.layout.xaxis?.tickfont?.size || 12,
  yTickSize: graph.layout.yaxis?.tickfont?.size || 12,
  annotations: (graph.layout.annotations || []).map((item) => ({
    size: item.font?.size || 12,
    text: item.text,
    y: item.y,
  })),
};
const mobileTitle = __MOBILE_TITLE__;
const weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
let compact = null;

function fitChartToScreen() {
  const isCompact = window.matchMedia("(max-width: 560px)").matches;
  if (isCompact === compact) return;
  compact = isCompact;

  const changes = {
    height: isCompact ? 500 : original.height,
    "margin.l": isCompact ? 36 : original.margin.l,
    "margin.r": isCompact ? 36 : original.margin.r,
    "margin.t": isCompact ? 88 : original.margin.t,
    "margin.b": isCompact ? 112 : original.margin.b,
    showlegend: isCompact ? true : original.showLegend,
    "legend.orientation": isCompact ? "h" : "v",
    "legend.x": 0,
    "legend.y": isCompact ? -0.25 : 1,
    "legend.font.size": isCompact ? 9 : 12,
    "xaxis.tickangle": isCompact ? 0 : original.xTickAngle,
    "xaxis.tickmode": isCompact ? "array" : "auto",
    "xaxis.tickvals": isCompact ? weekdays : null,
    "xaxis.ticktext": isCompact ? ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] : null,
    "xaxis.tickfont.size": isCompact ? 10 : original.xTickSize,
    "yaxis.tickfont.size": isCompact ? 10 : original.yTickSize,
  };
  (graph.layout.annotations || []).forEach((item, index) => {
    const isTitle = item.yref === "paper" && item.y > 1;
    const isSource = typeof original.annotations[index].text === "string"
      && original.annotations[index].text.startsWith("Source:");
    changes[`annotations[${index}].font.size`] = isCompact
      ? (isTitle ? 18 : Math.min(original.annotations[index].size, 10))
      : original.annotations[index].size;
    changes[`annotations[${index}].visible`] = isCompact
      ? (isTitle || isSource || item.showarrow === true)
      : true;
    if (isTitle) changes[`annotations[${index}].text`] = isCompact
      ? mobileTitle
      : original.annotations[index].text;
    if (isSource) changes[`annotations[${index}].y`] = isCompact ? -0.4 : original.annotations[index].y;
  });
  Plotly.relayout(graph, changes);
}

window.addEventListener("resize", fitChartToScreen);
fitChartToScreen();
"""


def mobile_layout_script(title: str) -> str:
    """Return the mobile-aware script with a short title for narrow charts."""
    import json

    return MOBILE_LAYOUT_SCRIPT.replace("__MOBILE_TITLE__", json.dumps(title))
