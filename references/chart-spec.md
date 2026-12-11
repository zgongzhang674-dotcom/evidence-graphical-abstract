# Editable, source-bound charts

`chart.py` draws individual SVG bars, points, lines, errors, axes, legends and
text. No bitmap subplot is embedded. It is a display renderer, not a statistics
package. Read the actual table before choosing the plot.

Required fields: `case_id`, `sources`, `evidence`, `data`, `x`, `y`. The same
source/evidence structure as `diagram-spec.md` applies. Example shape:

```json
{
  "case_id": "actual-input-id",
  "kind": "bar",
  "data": {"source": "table-id", "key_column": "sample_id"},
  "x": {"column": "condition", "label": "Condition", "unit": ""},
  "y": {"column": "concentration", "label": "Concentration", "unit": "mg/L", "unit_column": "unit"},
  "error": {"minus_column": "sd", "label": "Reported mean and SD", "evidence": ["error-definition"]},
  "canvas": {"width_mm": 112, "height_mm": 72, "font_pt": 9, "dpi": 300}
}
```

Add real `sources` and `evidence`; the sketch is not standalone. Empty units are
appropriate for categorical/dimensionless axes only, not a way to conceal an
unknown physical unit. `unit_column` checks that all plotted rows agree with the
declared unit. CSV/TSV need unique headers, complete rows, a unique nonempty key
per row and finite numeric cells. Missing values are not converted to zero.

- `kind`: bar (categorical x), line or scatter (numeric x). Bars include zero;
  line/scatter support `scale: "linear"` or `"log10"` per axis. Nonpositive log
  observations/error bounds fail. Line points sort by x within each series;
  duplicate x must be resolved without silent aggregation. Use scatter for replicates.
- `domain: [min,max]` on an axis is optional. A specified domain cannot silently
  clip an observation/error bar. All numeric mappings are saved; linear bars use
  value-proportional length, not area, and preserve signed values around zero.
- `series_column`: optional column name. `styles`: optional object keyed by
  **exactly** the visible series names, each `{color: "#0072B2", marker: "circle"}`.
  Markers are circle/square/triangle/diamond. Text/category labels and marker
  shapes supplement color. Avoid hue-only distinctions; inspect grayscale.
- `error`: needs a source-linked, unambiguous `label` (SD/SEM/CI level/range, as
  actually reported). Supply either `minus_column` with optional `plus_column`,
  or `lower_column` and `upper_column` for actual interval bounds. No new
  uncertainty is calculated. All intervals must contain the observation.
- `value_labels`: optional boolean (default true for bars). Retains exact source
  strings. Too many/long labels require layout adjustment and actual inspection.
- `data.keys`: optional selection of actual row keys. Every omitted row must be
  listed in `data.exclude: {key: "scientific/task reason"}`. Without `keys`, all
  rows except explicitly documented exclusions are used. Filtering is not an
  excuse to cherry-pick; follow the requested comparison and record it.

```bash
python -B scripts/chart.py --spec chart.json --out /app/output/chart --formats pdf,png
```

Outputs include `chart.svg`, `chart.source.json`, `chart-provenance.json`,
real exports and export checks. Provenance contains each row's original cells,
raw x/y strings, plotted numeric values, error bounds, SVG IDs, x/y coordinates,
source hashes, axis domains, legend styles and exclusions. Source matching checks
the given excerpts, not the meaning of a column or an extracted table.

Unsupported plots (heatmaps, calibrated spatial images, stacked distributions,
specialized log/error semantics) can use native SVG or Matplotlib with
`svg.fonttype='none'`, saved code and raw data, then the same export/review flow.
Keep editable vector marks and text; verify any colorbar's limits, direction,
units, missing-data encoding and mapping. Do not invent a legend or reverse a
colormap relative to the data. Actual requested dimensions override defaults.
