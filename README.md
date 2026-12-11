# Evidence Graphical Abstract 1.2.0

A source-bound scientific graphical-abstract Skill for an Agent. It produces and
edits SVG objects, exports actual PDF/PNG previews, and records scientific claims,
source locations, data mappings, versions and limitations. The Agent reads actual
inputs and reviews scientific meaning; Python helpers perform deterministic
drawing, edit-preservation and mechanical checks.

Start with [SKILL.md](SKILL.md). Install the folder as a Skill, or point an Agent at
that file. Playground mounts it at `/skills/weekly-skill`; cases are read from
`/input`, work goes under `/app/work`, and actual final artifacts go to `/app/output`
under the original case output contract.

## Quick demonstration

Python 3.10+ is required. SVG construction/edit checks use the standard library;
PDF/PNG export needs CairoSVG with Cairo, Inkscape or librsvg. Inspect installed
capabilities and follow [runtime notes](references/runtime.md). requirements.txt
records locally tested direct Python dependencies. Optional Poppler/fontconfig
tools verify actual PDF dimensions, font embedding and glyphs.

```bash
python -B scripts/inspect_source.py --probe
python -B examples/run_scene_example.py --out /tmp/graphical-abstract-scene
python -B examples/run_data_example.py --out /tmp/graphical-abstract-data
```

This is a **synthetic interface example**, not official test output. Open the real
PNG/PDF previews and verify their source mappings. See [example details](examples/README.md).

The optional `examples/run_example.py` demonstrates the fixed composer. The scene
example demonstrates matched conditions, meaningful color reuse, short labels,
exact data marks and bounded conclusions without four large cards.

- [Draw an evidence-bound scientific scene](references/scene-design.md) around the actual objects, compartments and conditions; `bind_scene.py` preserves and checks the authored SVG.
- [Compose a simple workflow abstract](references/abstract-spec.md) from four narrative roles when a fixed layout fits the content.
- [Build mechanism/workflow panels](references/diagram-spec.md) from source-bound claims.
- [Build editable charts](references/chart-spec.md) from CSV/TSV observations.
- [Edit an existing SVG](references/editing.md) while preserving originals and untouched objects.
- [Update original chart objects](references/chart-update.md) from old/new source tables, keeping the calibrated axes and surrounding figure.
- Inspect actual exports; retain honest source, uncertainty and review records.

The default layout is a convenience, not a substitute for scientific judgment.
Complex spatial mechanisms may need direct SVG authoring. This package does not
perform statistical inference, claim complete SBGN compliance, certify CMYK/ICC
automatically, or pretend raster pixels are editable vectors. It needs no external
model API, user credential or remote drawing service.

Research is recorded in [prior art](references/prior-art.md). New code, instructions
and synthetic examples use MIT; the unmodified AutoIllustrate geometry dependency
uses Apache-2.0. See [NOTICE](NOTICE.md). Versioned changes should preserve documented
interfaces and rerun representative builds and edit/export checks before release.

Version 1.2 adds source-preserving chart updates, categorical raw/paired observation
plots, grouped summary bars and optional grayscale hatching. It fixes zero-only
bar domains, rejects hidden narrative placeholders, and pins exports to the exact
master revision so failed retries cannot leave older images labeled as current.
These are locally verified capabilities; they are not claims about official
hidden-case scores or measured model gains.
