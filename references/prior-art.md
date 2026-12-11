# Research and adaptation record

Reviewed for this challenge on 2026-12-11. This builds on local scientific-diagram
preparation but is a separate package. The upstream comparison is qualitative:
those complete systems were not run under a matched model budget. No published
score is represented as a score for this Skill.

| Source actually reviewed | Useful idea and limitation | Adaptation and verification |
|---|---|---|
| [Rougier et al., Ten Simple Rules for Better Figures](https://doi.org/10.1371/journal.pcbi.1003833), audience/message and figure construction | Establish the intended message before choosing visual encoding. Clear design alone does not validate facts. | Source-bound question, method, result and bounded conclusion; inspect actual final-size output. Separate reported findings from inferred explanations. |
| [MCP graphical-abstract guidance and examples](https://legacyfileshare.elsevier.com/promis_misc/MCP-GA-Guidelines-Examples.pdf), requirements, guidance and example captions | One main process and simple labels aid reading. Its square format and preference against data items are journal-specific. | Borrow narrative clarity, not fixed dimensions or its no-data rule. This challenge needs data encoding, so include an actual editable chart when requested. |
| [PaperVizAgent](https://github.com/google-research/papervizagent/tree/e088a8fff74cc363b6897c0843631fff76484908), README, planner and critic source | Plan from scientific content and use critique/repair. Image generation alone does not guarantee editable objects or exact data mappings. | Separate source/relationship review from visual review; evidence ledger and bounded repairs. No copied agent implementation or model API dependency. |
| [AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate/tree/af1c9a43b8cbcf430089882b8f2b0f05ba25b217), README, docs/pipeline.md, panel_geometry.py | Deterministic geometry and editable masters, separate from enhancement. Documented Matplotlib subplots are raster-embedded; enhancement is not an exact-pixel guarantee. | Direct reuse of unmodified geometry library with explicit mm thresholds and license. New charts retain vector marks/text; final PNG comes from the same master SVG. Verify repeat hashes and data-to-geometry mappings. |
| [AutoFigure-Edit](https://github.com/ResearAI/AutoFigure-Edit/tree/9382aad466eb367aea6dc1c7108ece8c1920cf53), full pipeline in README | Separates layout/text from graphic assets. Raster drafts and cropped icons have a different editability boundary from native vectors. | Existing SVG uses source-object patches and original bytes; new simple diagrams are native vectors. Retained raster assets must be disclosed. No copied code/model weights. |
| [SBGN specifications](https://sbgn.github.io/specifications), AF 1.3 and its [published specification](https://doi.org/10.1515/jib-2025-0082) | Positive, negative, unknown and necessary influences differ. Activity flow differs from detailed biochemical state transitions. | Typed edge endpoints bound to source claims. Direction and containment checks. Limited notation adaptation, not complete SBGN or SBGN-ML compliance. |

The source-review, edit and export helpers originated in the participant's local
Source Diagram preparation. They preserve nested text spans, comments, untouched
subtrees, hashes, locators, real backend checks and partial status. Code attribution
is in NOTICE.md; the upstream geometry file SHA256 was verified unchanged.

The contribution is a compact combination of four-role narrative, source-cell-to-
vector chart mapping, source-preserving edits and inspected exports within the
platform budget. It does not claim invention of provenance, vector editing,
scientific notation or graphical abstracts.

Synthetic invocations verify interface, repeatability, exact bindings, error
handling, edit preservation and actual exports. They cannot establish scientific
performance on unseen papers, comparative Agent gain or official scores. Those
require the platform's fixed cases and repeated native traces.

Complex spatial illustration needs Agent-authored native SVG or available
specialist tools. Statistical inference is outside this renderer. CMYK/ICC,
unusual Office source formats and raster reconstruction need separate checks.

## 1.1 actual-artifact comparison

Compared actual graphical abstracts for Nava-Ocampo et al. (Desalination 2020,
[DOI](https://doi.org/10.1016/j.desal.2020.114650)), Hannigan et al. (MCP 2020,
[DOI](https://doi.org/10.1074/mcp.RA120.002228)) and Hock et al. (MCP 2020,
[DOI](https://doi.org/10.1074/mcp.RA120.002076)). Used real PDF pages and equal-width
renders, not method descriptions alone. The synthetic 1.0 example was too dependent
on generic cards and prose; object/condition expression needed improvement.

Read Hock et al.'s full paper, graphical abstract and Figures 6/7 for an independent
same-source redrawing study. The original uses membrane context, module hierarchy
and a focal assembly-factor annotation; those principles informed the scene route.
The study's simplified editable glyphs preserve less molecular detail than the
original structural rendering. Source-specific scientific details are not defaults
for other papers. No reference PDF or prebuilt paper answer is shipped in this Skill.

The native scene example, source coverage checks and required visual review make
these choices reusable, while scientific interpretation remains the Agent's task.
No matched reader study or formal quality-gain claim is made.

## 1.2 comparison and repair

Revisited Hock et al.'s actual graphical abstract (repository PDF page 2) and
Figures 3/6/7, including the body text on early biogenesis versus subsequent chase
turnover. A same-paper redraw made the selected intermediate explicit and enlarged
the discriminating experimental qualifier. Actual PDF/color/grayscale reviews also
caught label occlusion that text extraction did not detect; foreground label order
was corrected. This remains a symbolic, selective representation.

Read [Weissgerber et al., Beyond Bar and Line Graphs](https://doi.org/10.1371/journal.pbio.1002128),
including actual Figures 1–3 and captions (accessible print PDF pages 2–3). Borrowed
the distinction between supplied summaries and raw observations, and the use of
source-defined pairing. New dot plots retain each observation; they do not invent
replicates or compute new statistical conclusions. A synthetic paired example was
qualitatively compared with the published plot type, then given an explicit pair
count/line definition. Its numbers are not the paper's measurements.

Version 1.2 also checks existing chart calibration against old/new tables and
tests unchanged regions in actual exports. These local product checks complement
source/geometry tests; official performance and Agent gain remain platform-measured.
