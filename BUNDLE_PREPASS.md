# Bundle pre-pass

A group of sibling leaves that each carry exactly one edge to the same box is collapsed into
one block before the ranks are assigned, and expanded again after routing. It exists because
a fan-out of N leaves takes N slots of a single rank, which is how a five-node figure reached
1695 pt wide at 6.25:1.

Modelled on `ola-coding/ortho` 0.4.0, which does the same thing to the graph before handing
it to ELK, with one port per collapsed line; the assessment is in the `diagramboxes-development`
skill at `references/ortho-layout-assessment.md`.

## Measured on the SysML v2 Annex A vehicle model

22 rendered figures, driven through `~/proj/tikz-sysml/tools/build_corpus.py`:

| | routing clean | readable |
|---|---|---|
| `bundle=False` (pre-pass off) | 21/22 | 21/22 |
| `bundle=True` (this branch)  | 20/22 | 22/22 |

- **`ActionTree`** — the case the pre-pass was written for: `1695x271` (6.25:1, unreadable)
  becomes `985x512` (1.9:1). Four siblings feeding one box become a 2x2 block.
- **`PartsTree`** (VehicleConfiguration_a) — the cost: `2317x592` becomes `2316x741`, and one
  composition edge now crosses `vehicle_a_dryMass`. A block is taller than the rank it
  replaces, so an already-tall figure gains height and an edge loses its clean corridor. A
  control run with the pre-pass inert restores 21 clean / 21 readable, which is how the two
  effects were separated.

So this branch is not a free win: it buys readability with vertical space and, on this
corpus, one routing-clean flag. It is here to be compared, not to be merged as-is.

## Comparing the two

The switch is `Diagram.layout(..., bundle=True|False)`; `BUNDLE_MIN_MEMBERS` (default 4) is
the group size where a block starts.

    # pre-pass off
    cd ~/proj/tikz-sysml
    .venv/bin/python tools/build_corpus.py \
      "~/proj/third_party/SysML-v2-Release/sysml/src/examples/Vehicle Example/SysML v2 Spec Annex A SimpleVehicleModel.sysml" \
      --label bundles-off

    # pre-pass on
    git -C ~/proj/diagramboxes checkout bundle-pre-pass
    .venv/bin/python tools/build_corpus.py <same model> --label bundles-on

    # the referee: per-figure counts, widths, verdicts
    diff <(sed -n '1,12p' corpus/bundles-off/report.md) \
         <(sed -n '1,12p' corpus/bundles-on/report.md)

Renders land in `private/corpus/<label>/` (gitignored: the model is EPL-2.0 and the figures
are not redistributable); the manifests and reports under `corpus/<label>/` are the artifacts
worth comparing.

## What would make it unconditional

1. **Cap the block's growth properly** — a grid of at most two rows is already in; the
   remaining cost is that a block still occupies a full rank slot of extra height.
2. **Fix `PartsTree`'s crossing at the source** — the adapter (`sysml2tikz`) recomputes every
   non-port route with its own `route_between` after layout, so a router-side pre-pass never
   reaches a TikZ figure's geometry; the crossing is that router's candidate choice.
3. **Teach the checker and the router the same grazing predicate** before retuning either:
   three attempts at an endpoint-inset rule in `route_between` each moved a different figure
   into the unclean list (measured, and recorded in the skill reference).
