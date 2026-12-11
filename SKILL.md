---
name: evidence-graphical-abstract
description: Create or locally edit scientific graphical abstracts from actual papers, figures and data. Deliver editable SVG/native sources, source-correct relationships and data marks, real PNG/PDF exports, and a checkable change record. Use for mechanisms, workflows, charts and source-preserving figure edits.
---

# Evidence Graphical Abstract

Produce the requested scientific figure and its editable source. Read the actual
materials, choose the smallest suitable drawing route, inspect the rendered
result, and deliver the original case contract. Helpers check files, geometry and
source locations; the Agent checks scientific meaning and visual quality.

## 1. Read the case and preserve the source

Read `/input/case.json`, the actual `task.md`, and referenced materials. If present,
read `environment/resources.yaml`. Skill root: `/skills/weekly-skill`; work:
`/app/work`; final artifacts: `/app/output`. Preserve **every original
output_contract field and case_id**, including nested fields/types. Save an honest
partial result early; update it after the actual artifacts exist.

```bash
S=/skills/weekly-skill
python -B "$S/scripts/inspect_source.py" --probe
python -B "$S/scripts/inspect_source.py" /input --out /app/work/inventory
# For an actual PDF, choose relevant pages after reading the extracted text:
python -B "$S/scripts/inspect_source.py" /input/actual-paper.pdf --out /app/work/paper --pages 2,5
```

Inventory is not source reading. Read the supplied paper/notes, figure captions,
actual table values and requested edits. Open relevant PDF pages/original figure.
Check experimental condition, organism/cell type, compartments, arrow direction,
units, normalization, sample size and SD/SEM/CI meaning. OCR and copied table
extracts must be checked against the original. For Office inputs, use available
native parsers and renderers and retain the original native source.

Write a compact source ledger for **key claims**, using actual file hashes and
page/line/table/element locations. Preserve negation, uncertainty and conditions.
Use the interface in the selected route below; read only relevant references.
Evidence may be attached to a meaningful group and inherited by its objects.
Do not spend the drawing budget repeating one citation for every decorative line.

## 2. Choose the route from the requested work

### Existing source: edit its actual objects

Read [editing](references/editing.md). Keep a byte-exact original; inspect stable
IDs or unique selectors and patch only requested targets. Respect the requested
scope: a local correction need not redesign the page or add four narrative boxes.

```bash
python -B "$S/scripts/edit_svg.py" --source /input/original.svg --patch /app/work/patch.json --out /app/output
```

For a data update, update marks, errors, numeric labels and affected conclusions
together. Keep the calibrated original axes unless the request requires changing
them. [Chart updates](references/chart-update.md) provides a versioned-table route
for existing vertical bars/circle points on linear axes:

```bash
python -B "$S/scripts/update_chart.py" --source /input/original.svg --spec /app/work/update.json --out /app/output
```

Other shapes/scales can use explicit native patches. Compare actual before/after
previews and unchanged regions; subtree hashes alone do not detect inherited CSS
or transform effects. For raster-only input, retain an immutable base and disclose
which new annotations are editable. Reconstruct pixels only when requested.

### New figure: express the actual science

Select one main finding. Connect question, method, core result and a bounded
conclusion in a readable single page; these roles need not be separate boxes.
Use meaningful objects, compartments and matched conditions when they carry the
finding. Keep direction, containment, assembly and measurement distinct.

- **Spatial/mechanism scene:** use a content-specific SVG with named layers,
  stable IDs and editable text. [Scene design](references/scene-design.md) shows
  how to attach source evidence at group/object level, bind the authored master
  and export it. Do not invent molecular topology or precise scale from a cartoon.
- **Workflow/typed diagram:** [diagram specs](references/diagram-spec.md) and
  `figure.py` render source-linked entities/relations with geometry checks.
- **Quantitative chart:** [chart specs](references/chart-spec.md) and `chart.py`
  map actual CSV/TSV values to editable bars, points, lines and error bars. Raw
  repeated observations can use `kind: dot`; connect paired observations only
  using actual source pair IDs. Preserve the requested statistical presentation;
  never invent replicates, new statistics, error definitions or significance.
- **Simple page composition:** [composition](references/abstract-spec.md) and
  `abstract.py` combine source-bound diagram/chart panels when that layout fits.
  Native SVG is available for content the composer cannot express.

```bash
python -B "$S/scripts/bind_scene.py" --svg /app/work/scene.svg --spec /app/work/source-facts.json --out /app/output --formats pdf,png
# Or render a data panel using the chart interface:
python -B "$S/scripts/chart.py" --spec /app/work/chart.json --out /app/output/chart --formats pdf,png
```

For new scenes, source-facts.json contains `case_id`, `sources`, `evidence`, and
optional `dpi`. Each source has id/path/hash; each evidence item has id/source/
locator/excerpt. Put `data-evidence="fact-id"` and `data-role="question|method|result|conclusion"`
on the relevant SVG groups. Only real non-scientific decoration uses
`data-presentation="true" data-purpose="..."`. See the reference for a complete
minimal schema. All four roles are required by default; a narrower workorder can
specify its actual `required_roles`.

Scientific review: distinguish abundance, synthesis, maturation, turnover and
activity. Association is not activation; assembly order is not proof of direct
binding. Show necessary qualifiers on the figure. A source extract or schematic
shape is not evidence for additional mechanistic detail.

## 3. Review the actual product and finalize

Use requested size, resolution, fonts and color requirements. [Runtime notes](references/runtime.md)
list installed-backend options. No external model API or drawing service is
required. Missing capabilities yield an honest partial delivery with usable
editable content; avoid heavy installation/retry loops.

1. Open the actual PNG **and a rendered PDF preview**. Check scientific endpoints,
   compartments, condition labels, source values/errors, legends and units, then
   readability, glyphs, clipping and overlaps. Compare with a relevant actual
   source figure/page when available; record concrete differences and repair them.
   Check intended physical size and a small display (for example 500 px wide).
   Enlarge or simplify critical labels; retain necessary scientific qualifiers.
2. Re-export the final master. Each export check pins that SVG revision and its
   output hashes. Failed retries move older generated exports to `_superseded/`;
   only the current verified exports belong in the declared deliverables. Keep
   source maps, builder spec/patch, table extracts and change records. Absolute
   source paths are not a portable rebuild package; include permitted extracts
   when portability is required.
3. Write `review.json` with `reviewer_type` (`agent` or actual `human`),
   `source_relationship_review` and `rendered_preview_review`
   (`passed|partial|failed|unavailable`), actual `preview_files`, and concise
   observed `findings`. Human approval may only be recorded if obtained.
4. Finalize `/app/output/result.json` using the original contract: artifacts,
   evidence, versions, status and uncertainty as required. Additional metadata
   can remain in sidecars when the schema forbids extra fields.

```bash
python -B "$S/scripts/audit.py" --case /input/case.json --result /app/output/result.json --out /app/output/delivery-audit.json
```

A passing helper is not scientific/visual acceptance. If source meaning, glyphs,
critical data, editable content or requested exports remain unresolved, state
that limitation and retain partial artifacts. Never infer paper content from a
filename, case label or example.

## Runtime budget

The official run allows 64 model requests / 900 seconds. Save the first actual
figure by roughly the middle of the run; reserve the final two minutes for
export, inspection and contract delivery. Use focused repairs rather than repeated
restyling. Examples are interface demonstrations, never formal case answers.
See [examples](examples/README.md), [prior art](references/prior-art.md) and
[scientific review](references/scientific-review.md) for optional detail.
