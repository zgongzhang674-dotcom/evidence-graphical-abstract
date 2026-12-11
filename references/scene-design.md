# Scientific scenes: objects, relationships and a readable main finding

Use actual scientific objects and spatial relationships when they carry the
finding. Four narrative roles are not four rectangles. The main route is a
content-specific, named-layer SVG; the fixed composer is for genuinely abstract
workflows or a quick draft. Never select the example's geometry before reading
the case.

## Choose a structure from the evidence

- **Matched conditions:** align comparable objects or states and give the changed
  component one consistent accent. Use the same scale/layout for both conditions.
  Repeat the color/shape convention in the result; label it so color is not the
  only cue. Do not fabricate a missing control or turn a schematic into a scale drawing.
- **Compartment mechanism:** draw the relevant membrane/interface or compartment
  as the organizing structure. Position entities on the correct side. Attach
  arrows to the actual target, not a nearby label. Give complexes and subunits
  different levels of visual grouping. Preserve names, states and conditions.
- **Assembly or time course:** distinguish starting entities, intermediates and
  supported final state. Step order and causal influence need different symbols.
  Label missing/blocked steps explicitly; no decorative arrow may imply an unproven reaction.
- **Measurement workflow:** show sample -> procedure -> readout -> bounded result.
  Procedures can use simple pictograms with short labels; scientific outcomes
  need their own source evidence. One arrow type does not fit every relation.
- **Local edit:** preserve the original structure and unchanged objects. An
  improvement request does not authorize redrawing unrelated scientific content.

Choose one dominant finding. Keep the question short, reserve the largest useful
area for the scientific scene/result, and place a bounded conclusion where the
reading path ends. Label important conditions close to their objects. Show
uncertainty on the figure, not only in a sidecar. "Not established by these data"
must not silently become "never tested".

## Bind the authored master without flattening it

Use the same `sources` and `evidence` objects as the diagram interface, plus
`case_id` and optional `required_roles` (default all four). Each source has its
actual hash; each fact has a page/line/table/visual locator. Use concise excerpts.

Mark SVG groups or individual objects with `data-evidence="e1 e2"`. A child
inherits its parent evidence until it overrides it. Use `data-role="question"`,
`method`, `result` or `conclusion` on the relevant groups; the groups need not be
rectangular or spatially separated. Give meaningful objects stable IDs.
Use `data-presentation="true" data-purpose="page background"` only for actual
non-scientific presentation elements. A scientific entity, scale, result label
or directional relationship cannot be exempted as decoration.

```bash
python -B scripts/bind_scene.py --svg /app/work/scene.svg \
  --spec /app/work/source-facts.json --out /app/output --formats pdf,png
```

This preserves the SVG bytes, validates evidence coverage, records every visible
object's source mapping, checks the four roles and exports real previews. It
does not infer whether a membrane is on the right side, a sentence is entailed,
or the final graphic is readable. Those are required actual source/preview reviews.
Use `required_roles` only to reflect a narrower original edit workorder; never
omit required roles to pass the check. Existing raster assets remain raster.

## Visual acceptance using a concrete reference

When supplied source papers contain a related graphic, open its actual page and
caption. Compare the rendered work with a suitable real figure at the intended
display size, then zoom to inspect scientific detail. Record the reference page,
what is comparable and concrete gaps: object recognition, spatial/condition
relationships, visual focus, labels, legend, units, arrow semantics and reading order.
Do not copy scientific details absent from the current input. If no comparable
source figure is available, say so; do not spend the runtime on broad web research.

Review both the full-size export and a small display (e.g. 500px wide where useful).
If key text becomes unreadable, shorten, enlarge or re-layout; don't reduce all
fonts to fit. Preserve necessary qualifiers and sample/error definitions. A neat
page with generic boxes does not pass when the scientific object or key contrast
is still missing. A successful script run is not a visual-quality score.

Keep core components, partner groups and the assembled object distinct; a label
for a module should not make a lone protein glyph look like the complete module.
State when partners are selectively omitted. Use line style to convey a defined
meaning: a dashed line must not casually make an established relationship look
hypothetical. A named process label often resolves an ambiguous arrow better than
another decorative connector.
