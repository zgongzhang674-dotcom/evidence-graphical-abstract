# Source-preserving data updates

Use `update_chart.py` when an existing SVG has vertical rectangular bars or circle
points on a **linear, unchanged** y axis. It updates actual original objects using
old/new table versions; `edit_svg.py` verifies all untouched subtrees and exports
real before/after previews. It does not replace the whole diagram with a new chart.

Read the original SVG, tables and update request. Establish a local SVG coordinate
calibration from the actual axes, ticks and original values. Two domain values
correspond to two `coordinates` in the mark's coordinate system. For example,
domain `[0,1]` and coordinates `[80,30]` maps value 0 to y=80 and value 1 to y=30.
This is not a pixel-based estimate: the original source geometry must agree with
the old table. Mark-level transforms are unsupported; ancestor transforms are
retained because calibration uses local coordinates.

```json
{
  "case_id": "actual-case-id",
  "expected_sha256": "hash-of-inspected-original-svg",
  "sources": [
    {"id":"old","path":"old.csv","sha256":"actual-hash"},
    {"id":"new","path":"new.csv","sha256":"actual-hash"},
    {"id":"request","path":"task.md","sha256":"actual-hash"}
  ],
  "evidence": [
    {"id":"update","source":"request","locator":{"kind":"lines","start":1},"excerpt":"actual requested update"},
    {"id":"value","source":"new","locator":{"kind":"table","row":1,"column":"mean"},"excerpt":"actual cell"}
  ],
  "update_evidence":["update","value"],
  "y_axis":{"domain":[0,1],"coordinates":[80,30],"unit":"mg/L","evidence":["update"]},
  "original_data":{"source":"old","key_column":"id","value_column":"mean","unit_column":"unit","error_column":"sd"},
  "data":{"source":"new","key_column":"id","value_column":"mean","unit_column":"unit","error_column":"sd"},
  "error_definition":"Reported mean and SD; retain the original definition and sample count",
  "items":[{"key":"sample-a","mark":"bar-a","error":"error-a","expected_error_path":"exact original d attribute","cap_width":2.2,"value_label":"value-a"}],
  "additional_operations":[]
}
```

The example is an interface sketch: use actual evidence, source values and IDs.
Every source row needs an item or an explicit `data.exclude` reason. Summary bars
include zero. New values/error bounds outside the original domain fail: explicitly
revise all affected axes/ticks through a native patch or another faithful route.
Units must agree. No normalization, statistics or uncertainty is invented.

Error paths currently accept the original helper's `M x,lo V hi M left,lo h cap
M left,hi h cap` form. Their old geometry must match the old error values; arbitrary
paths/line segments use explicit native patches. An exact leaf value label updates
with the mark; rounded or spanned labels require `additional_operations`. Optional
`label_offset` moves a label only when it shares the mark's parent coordinate system.
`additional_operations` uses the regular editing interface for legends, condition
labels, conclusions or requested annotations. Do not leave them inconsistent.

```bash
python -B scripts/update_chart.py --source original.svg --spec update.json --out output
```

Keep `original.svg`, the actual new SVG, patch, `data-update.json`, table versions,
changes and previews. Open both exports, inspect affected numerical geometry and
the rest of the page, and verify the actual source row-to-object map. These checks
do not establish that a changed conclusion is scientifically justified.
