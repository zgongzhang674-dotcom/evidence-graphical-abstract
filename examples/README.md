# Synthetic minimal invocation

The two input files here are **authored synthetic data**, not a real study,
official case, expected hidden answer or evidence of measured Skill gain.

From any directory, with Python 3.10+ and a working SVG/PDF renderer:

```bash
python -B /skills/weekly-skill/examples/run_scene_example.py --out /app/work/scene-example
python -B /skills/weekly-skill/examples/run_example.py --out /app/work/example
python -B /skills/weekly-skill/examples/run_data_example.py --out /app/work/data-example
```

The first command draws matched membrane conditions as native SVG objects and
binds every visible scientific object to source evidence with `bind_scene.py`.
`scene-example/artifacts/` contains the actual editable SVG, PDF/PNG previews,
provenance and export records; `table-mappings.json` retains exact supplied cells.
The two conditions and data remain unchanged from the second example; appearance
is a design demonstration, not a measured Agent quality gain.

The script creates actual source-bound specs and runs the composer. Expected
**example output structure**, not pre-rendered answers:

```
example/specs/abstract.json, diagram.json, chart.json
example/artifacts/graphical-abstract.svg
example/artifacts/graphical-abstract.pdf
example/artifacts/graphical-abstract.png
example/artifacts/graphical-abstract-pdf-preview-1.png
example/artifacts/graphical-abstract.source.json
example/artifacts/provenance.json, changes.json, export-checks.json
example/artifacts/parts/method/diagram.svg, validation.json
example/artifacts/parts/result/chart.svg, chart-provenance.json
```

Inspect the previews yourself. A successful build reports `built_pending_review`,
not scientific completion. The chart must show exactly 0.80 and 0.35 mg/L with
supplied SD extents 0.06 and 0.04; the source strings remain in the mapping. The
three method entities and the four narrative roles remain separately editable.

For a real case use **its original output_contract**. Only if it has none, a
reasonable result object is:

```json
{"case_id":"actual-input-id","status":"partial","artifacts":[],"sources":[],"uncertainty":["review pending"],"changes":[],"checks":{}}
```

Populate it with actual paths/status after the real task; this illustration is
not a valid completed case. Add `review.json` as described in SKILL.md and run the
delivery audit. The input files are under the package's MIT license.

`run_data_example.py` makes a separate synthetic update to the scene's two bars,
SDs and numeric labels (0.60/0.20 mg/L; SD 0.08/0.03). It preserves the exact input
SVG and unrequested scene objects, with `after/data-update.json` and the generated
patch. `before/` and `after/` contain actual export previews. It also creates eight
synthetic raw observations from four paired IDs in `paired/chart.svg`, with the
matching PDF/PNG and source table. The line definition and pair count are printed
on the chart. These values are interface demonstrations only.
