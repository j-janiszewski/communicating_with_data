"""Responsive Plotly settings shared by the wastewater chart exporters."""


MOBILE_LAYOUT_SCRIPT = r"""
const graph = document.getElementById("{plot_id}");
const original = {
  height: graph.layout.height,
  margin: { ...graph.layout.margin },
  fontSize: graph.layout.font?.size || 12,
  xTickSize: graph.layout.xaxis?.tickfont?.size || 12,
  yTickSize: graph.layout.yaxis?.tickfont?.size || 12,
  annotationSizes: (graph.layout.annotations || []).map((item) => item.font?.size || 12),
};
let compact = null;

function fitChartToScreen() {
  const isCompact = window.matchMedia("(max-width: 560px)").matches;
  if (isCompact === compact) return;
  compact = isCompact;

  const changes = {
    height: isCompact ? 500 : original.height,
    "margin.l": isCompact ? 72 : original.margin.l,
    "margin.r": isCompact ? 82 : original.margin.r,
    "margin.t": isCompact ? 88 : original.margin.t,
    "margin.b": isCompact ? 58 : original.margin.b,
  };
  (graph.layout.annotations || []).forEach((item, index) => {
    const isTitle = item.yref === "paper" && item.y > 1;
    changes[`annotations[${index}].font.size`] = isCompact
      ? (isTitle ? 18 : Math.min(original.annotationSizes[index], 10))
      : original.annotationSizes[index];
  });
  Plotly.relayout(graph, changes);
}

window.addEventListener("resize", fitChartToScreen);
fitChartToScreen();
"""
