# Single-page composition interface (version 1.0.0)

Use `examples/run_example.py` to generate a complete **synthetic** specification.
All dimensions below are mm; text sizes are pt. Source paths resolve relative to
the specification. The same source/evidence format as `diagram-spec.md` applies.

```
case_id: original case identifier
sources: [{id, path, version, sha256}]
evidence: [{id, source, locator, excerpt}] (visual evidence uses observation)
title: {text, evidence: [evidence IDs]}
canvas: {width_mm: 260, height_mm: 170, font_pt: 9.5,
         font_family: "DejaVu Sans", dpi: 300}
story:
  question: {text, evidence: [...]}
  method: {text, evidence: [...], visual: {kind: "diagram", path: "method.json"}}
  result: {text, evidence: [...], visual: {kind: "chart", path: "result.json"}}
  conclusion: {text, evidence: [...]}
```

This is an interface sketch, not valid JSON to submit unchanged. `story` has all
four roles, with meaningful source-based text. Optional per-role fields:

- `heading`: a concise display heading, including another language if requested.
- `box_mm`: `[x,y,w,h]`, for customized non-overlapping regions within the canvas.
- `status`: `supported` (default), `uncertain` or `missing`. The latter two need a
  concrete `limitation`, visibly shown. Missing information must never be replaced
  with an invented number. The output remains partial when uncertainty affects a role.
- `visual`: `kind` is `diagram`, `chart` or `svg`. An imported SVG needs its actual
  `sha256`. Every imported SVG is retained unchanged under `parts/`; its object
  IDs/references are prefixed inside the master to avoid collisions. A `chart`
  or `diagram` JSON has the same original `case_id`, its own actual sources and
  evidence, and documented relationships or data bindings.

The layout's numbered headings describe reading order, not scientific causation.
Only evidence-bound scientific edges should imply transport/activation/inhibition.
Role text should be short, usually one sentence. The title must not make a broader
claim than the experiment supports. If a missing role is not required by the actual
edit workorder, follow that workorder rather than forcing a new four-box layout.

```bash
python -B scripts/abstract.py --spec abstract.json --out /app/output --formats pdf,png
```

Outputs: `graphical-abstract.svg`, real PDF/PNG and PDF-rendered preview;
`graphical-abstract.source.json`; `provenance.json` with element evidence, child
panel mappings and ID remapping; `changes.json`; `export-checks.json`; `parts/`
with editable panel SVGs and their data/claim records. `--formats ''` is useful
for fast intermediate source checks, but **does not fulfill final preview/export
requirements**. Supported export names are pdf,png,tiff,eps.

Exit 0 means built, awaiting actual scientific/visual review; 3 means a partial
panel or export; 2 means invalid input or execution failure. The tool does not
invent `result.json`, completion status or a review. Use the original contract.
It preserves successful parts if another panel fails; read the failure sidecar.

For a custom native SVG, keep the same evidence and change records and use
`export_figure.py`. Do not force a spatial biological mechanism into a generic
flowchart or distort a chart to fit this default layout. When scaling embedded
parts, inspect the final font size and retain a readable figure at its actual
target dimensions. Four connected roles are the scientific narrative, not an
obligation to reproduce the example's typography or geometry.
