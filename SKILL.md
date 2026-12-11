---
name: evidence-graphical-abstract
description: Create or source-preservingly edit single-page scientific graphical abstracts from actual papers, figures and data, with editable SVG objects, source-linked claims and data marks, and inspected PNG/PDF exports. Use for research-question, method, core-result and conclusion graphics, including chart updates.
---

# Evidence Graphical Abstract

Deliver the requested scientific graphic, not a prose plan. Preserve editable
objects and a checkable chain from **source -> claim/data -> object -> export**.
The tools verify bookkeeping and geometry; you remain responsible for scientific
interpretation and the actual rendered appearance.

## Start from the actual case

1. Read `/input/case.json`, the actual `task.md`, and all referenced materials.
   Inspect `environment/resources.yaml` if present. Do not infer the paper's
   content from its filename, case label or a domain label. Follow the case's
   requested artifact names, formats and output_contract, including every field,
   nested field, type and original `case_id`. The example is synthetic, never a
   formal answer. Skill root is `/skills/weekly-skill`; use `/app/work` for work
   and `/app/output` for actual final artifacts.
2. Probe available tools and inventory input files:

```bash
S=/skills/weekly-skill
python -B "$S/scripts/inspect_source.py" --probe
python -B "$S/scripts/inspect_source.py" /input --out /app/work/inventory
```

3. Open source texts/tables and render the **relevant actual PDF pages or original
   diagram**. `inspect_source.py FILE --out DIR --pages 2,4` extracts and renders
   selected PDF pages; `--ocr` supports available Tesseract for raster input.
   The inventory alone is not source reading. Check figure captions and experimental
   conditions, subscripts, minus signs, units, legend and arrow ends. For spreadsheet
   or Office input, use the available native parser/renderer, retain the original,
   and record worksheet/cell or slide/shape locations. OCR is provisional evidence.
4. Extract a short `source-facts.json`: entities and containment; directed typed
   relations; actual numeric results and uncertainty definitions; four narrative
   roles (question, method, result, conclusion); evidence file, SHA-256, location
   and brief source excerpt for each. Preserve scope, conditions, negation and
   uncertainty. Check this ledger against the source before designing the page.

Save an honest partial `result.json` early using the **actual output contract**.
Never fill absent results with plausible numbers or claim human approval that did
not happen. Distinguish missing material, unresolved meaning and execution failure.

## Choose the shortest faithful drawing route

**New abstract:** choose one main finding and arrange a reading order connecting
the question, method, core result and appropriately bounded conclusion. Prefer
one visually coherent page, not a collage of all paper figures. The roles need
not be four separate boxes. Keep necessary units, comparison conditions, legends
and genuine scale bars. Do not invent a scale for a schematic; label “not to scale”
when relevant. Do not turn association into activation, sequence into causation,
or an experimental readout into a proposed molecular mechanism.

**Scientific scenes are the main route when objects, compartments or conditions
carry the finding.** Read [scene design and binding](references/scene-design.md).
Author a content-specific SVG with named layers, stable IDs, `data-evidence` on
scientific groups/objects and `data-role` on the four narrative roles. Use short
labels and consistent condition colors/shapes; depict the changed object rather
than relegating the comparison to prose. Preserve uncertainty and do not invent
scientific structure for visual richness. Bind and export the actual master:

```bash
python -B "$S/scripts/bind_scene.py" --svg /app/work/scene.svg --spec /app/work/source-facts.json --out /app/output --formats pdf,png
```

For a genuinely abstract workflow, or an intermediate draft whose layout fits,
read [the composition interface](references/abstract-spec.md) and use the deterministic composer:

```bash
python -B "$S/scripts/abstract.py" --spec /app/work/abstract.json --out /app/output --formats pdf,png
```

- Mechanism/workflow panels use [diagram specs](references/diagram-spec.md).
  `figure.py` derives endpoints and arrow types from source claims and checks
  containment, overlap, labels and routes. See [scientific review](references/scientific-review.md)
  for biological semantics. State the distinction between a hypothesized and an
  observed mechanism on the graphic, not only in the log.
- Quantitative panels use [chart specs](references/chart-spec.md). `chart.py`
  binds CSV/TSV rows to editable bars/points/lines and error bars. It records the
  source cells, units, data-to-coordinate mapping, series symbols and exclusions.
  Use reported results; do not calculate new statistics or invent replicates,
  significance stars, confidence bounds or error definitions.
- When a source table is in PDF/image/Excel rather than CSV, make a small faithful
  CSV extract with cell-to-original-location mapping; verify every plotted value
  and record both hashes. Keep that extraction as a runtime artifact. The helper's
  CSV check cannot validate the extraction itself.
- The composer is a fallback layout, not a scientific restriction. For organelles,
  spatial architecture, nonlinear mechanisms or a requested layout it cannot
  express, author a named-layer SVG directly using the case's geometry and source
  ledger. Include editable text, entity/edge IDs and element-source mappings.
  Export with `export_figure.py`; do not downgrade the task to rectangles or a PNG.

**Edit an existing figure:** first read [source-preserving editing](references/editing.md).
Work from actual source objects, retain an exact original and its hash, and patch
only the requested objects. Do not reconstruct the whole page when asked for a
local edit. Recheck dependent legends, labels, scales and data after any update.

```bash
python -B "$S/scripts/edit_svg.py" --source /input/original.svg --patch /app/work/patch.json --out /app/output
```

For unsupported Office/draw.io sources, edit natively if an available tool supports
them and render real previews; preserve the native editable file. A raster-only
input remains an immutable base layer unless reconstruction is requested. New
annotations can be editable, but report that the underlying pixels are not.

## Inspect and repair, then deliver

Use the case's dimensions, resolution, fonts and color space. Defaults are for a
draft and are not journal compliance. The MCP reference's no-data preference is
not this challenge's rule: include an actual chart when the task calls for one.
No external model API, credential or network service is required by this Skill.
Installed rendering backends take priority; alternatives are in [runtime](references/runtime.md).

1. Run the helper and read its errors, warnings and partial status. Fix the actual
   issue instead of dropping checks or altering source claims to fit the drawing.
   Deliver a useful partial figure when a panel cannot be completed.
2. Open the actual PNG and a PDF-rendered preview. Inspect at final size and zoomed
   in: scientific endpoints, compartments and spatial relationships; numeric
   heights/positions and uncertainty; legend agreement; missing glyphs; overlap,
   clipping, font substitution and excessive shrinking. Check source facts first,
   then typography/layout. Compare against a relevant actual figure/page in the
   supplied material when available; record concrete visual gaps and repair them.
   Also check a small display size: key objects, conditions and values should
   remain identifiable. This comparison is qualitative, not an invented score.
   For edits compare before/after and the unchanged areas.
3. The final SVG is the editable master, with named layers, stable IDs and real
   text. PNG/PDF must be exported from that same final version. Keep the actual
   builder spec, table extracts, source map, version hashes, changes and export
   check files. The built SVG is self-contained; a rebuild also needs recorded
   input sources/spec paths. Copy permitted source extracts when portability is
   required, never imply an absolute input path is a portable package.
4. Write `review.json`: `reviewer_type` (`agent` or actual `human`),
   `source_relationship_review` and `rendered_preview_review` (passed/partial/failed/unavailable),
   actual `preview_files`, and concise observed `findings`. Record conclusions
   and limitations, not private reasoning. An unperformed visual review is unavailable.
5. Finalize `/app/output/result.json` with the case's **original contract**, artifact
   paths, honest status, source locations, uncertainty and change records. Do not
   add unrequested fields to a strict schema; place extra checks in sidecars.

```bash
python -B "$S/scripts/audit.py" --case /input/case.json --result /app/output/result.json --out /app/output/delivery-audit.json
```

Audit success is not a scientific score. Missing software, illegible sources,
unsupported format/profile, unverified font rendering or missing core evidence
must remain explicit limitations. Do not report completion just because files exist.

## Budget and first use

The official limit is 64 model requests / 900 seconds. Aim to save the first actual
SVG and partial result by the middle of the run, and reserve the last two minutes
for exports and result auditing. Use up to two focused repair rounds; stop once
the required checks pass. Avoid installing heavy models or repeatedly restyling.

Run [the synthetic end-to-end example](examples/README.md) for the interface, never
as the case answer. [Method and prior-art notes](references/prior-art.md) explain
the adapted methods, code attribution and limits of the local evidence.
