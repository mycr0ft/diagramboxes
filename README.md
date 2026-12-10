# diagramboxes — UML/SysML block diagrams in your terminal (and SVG)

**diagramboxes** is a pure-Python library for rendering UML/SysML-like block diagrams
using Unicode braille characters (via [drawille](https://github.com/asciimoo/drawille))
or as SVG. It supports five routing engines, ports as small boundary boxes, node
attributes, multiple arrowhead styles, and label collision avoidance.

```
⡏⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⡇
⡇     «block»       ⡇
⡇       ECU         ⡇
⡇⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠄⡇
⡇+ voltage : float  ⡇
⡇                   ⡇
⡇  + temp : float   ⡇
⡇  # state : int    ⡇
⡇                   ⡇
⠧⠤⠤⠤⠤⡤⠤⠤⠤⠤⡤⠤⠤⠤⠤⡤⠤⠤⠤⠤⠇
    ⣼⣿⡄  ⣼⣿⡄  ⣼⣿⡄                      ⡰⠁⠑⠒⠒⠒⠒⠒⠒⢲
    ⠹⡿⠁  ⠹⡿⠁  ⠹⡿⠁                      ⢸                ⢸
     ⡇    ⡇    ⡇                              reads               ⢸
     ⡇    ⡇    ⡇                              ⢸                ⢸
     ⡇    ⡇    ⡇                              ⢸                ⢸
     ⣇⣀⣀⡀ ⣇⣀⣀⣀⣀⣇⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⡀
        ⡇                                        ⢸                                        ⡇
        ⡇                  commands               ⢸  updates                               ⡇
        ⡇                                        ⢸                                        ⡇
        ⡇                                        ⢸                                        ⡇
      ⠠⡀⡇⢀⠄                                     ⡄⢸ ⡄                                    ⢄ ⡇⢀⠄
       ⠣⣧⠊                                      ⠈⣾⡎                                     ⠈⢢⣧⠊
⡏⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⡏⠉⠉⠉⡇                ⡏⠉⠉⠉⡏⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⡇                    ⣀⣀⣀⣀⡏⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⠉⡇
⡇   «block»     ⡇→  ⡧out⠤⠤⠤⠤⠤⠤⠤⠤data⠤⡇→  ⡇    «block»     ⡇                 in ⡇→  ⡇  «block»    ⡇
⡇SensorCluster  ⡇   ⡇                ⡇   ⡇ActuatorDriver  ⡧⠤⠤⠤⡖⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⡇   ⡇DisplayUnit  ⡇
⡇⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠄⡏⠉⠉⠉⠁       data     ⠉⠉⠉⠉⡇⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠄⡇→  ⡇out  output     ⣇⣀⣀⣀⡇             ⡇
⡇- calibrate()  ⡇                        ⡇   + apply()    ⡇   ⡇                    ⠧⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⠇
⡇               ⡏⠉⠉⠉⡇                ⡏⠉⠉⠉⡇
⡇   + read()    ⡇→  ⡧cfg⠤⠤⠄ ⠤⠤⠄ ⠤cfg⠤⡇→  ⡇   - limit()    ⡇
⡇               ⡇   ⡇                ⡇   ⡇
⠓⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠋⠉⠉⠉⠁       config   ⠉⠉⠉⠉⠓⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠒⠃
```

> Terminal output of `demo.py` — a SysML block diagram with top-down composition
> edges and lateral port-to-port connections. Rendered with `routing='orthogonal'`.

## Try it in the browser

**[🧰 Live renderer — https://mycr0ft.github.io/diagramboxes/](https://mycr0ft.github.io/diagramboxes/)**

diagramboxes runs unchanged in the page: the browser builds a preset diagram, lays
it out and injects SVG — pure Python via
[PyScript](https://pyscript.net)/Pyodide, wheel straight from PyPI
(`micropip`, `deps=False`, so drawille stays out of the browser). Pick a preset
(blocks with ports, composite nesting, state machine, activity flow), switch the
routing engine between `sugiyama`, `orthogonal` and `straight`, drag the gap
sliders, and re-render on the fly; the equivalent Python source is shown under
the figure. `elk` stays terminal-only (Node subprocess); `diagramedges` runs in-process.

Run it locally from the repo root:

```bash
poetry build
python -m http.server 8730
# open http://127.0.0.1:8730/docs/  (wheel served from dist/)
```

## Installation

```bash
git clone <this-repo>
cd boxes
poetry install
```

This creates a virtualenv and installs `drawille` (the only Python dependency).
Run scripts with `poetry run` (no `PYTHONPATH` needed):

```bash
poetry run python demo.py
poetry run python stress_test.py
```

**Note:** `diagramboxes` is installed in editable mode, so any changes to the source
are picked up automatically.

### Optional: ELKjs integration

For professional-quality orthogonal routing via the Eclipse Layout Kernel:

```bash
npm install elkjs
```

Then use `routing='elk'` (see §Routing Engines below).

## Tutorial

### 1. Your first diagram

```python
from diagramboxes import Diagram, OPEN, FILLED

d = Diagram()
vehicle = d.add_node('Vehicle', ['block'])
engine  = d.add_node('Engine',  ['part'])
wheel   = d.add_node('Wheel',   ['part'])

d.add_edge(vehicle, engine, source_style=FILLED, target_style=OPEN,
           label='composed of')
d.add_edge(vehicle, wheel,  source_style=FILLED, target_style=OPEN,
           label='composed of')

print(d.render())  # terminal output
```

The `render()` method layouts the diagram and returns a string of Unicode braille
characters. Print it to see the diagram in your terminal.

### 2. Nodes

A `Node` has a **name**, optional **stereotypes** (shown as «stereotype» above the
name), and optional **attributes** (shown below a separator line).

```python
from diagramboxes import Diagram

d = Diagram()

sensor = d.add_node('TemperatureSensor', ['block'],
    attributes=['+ id : int', '+ value : float', '- threshold : float'])
```

The node width auto-sizes to the longest text. Stereotypes are wrapped in
guillemets (`\u00ab...\u00bb`).

#### Named compartments (SysML v1 block notation)

Beyond the unnamed `attributes` compartment, a node can carry any number of
NAMED compartments (e.g. `values`, `parts`, `constraints`, `parameters`,
`flowProperties`), each rendered as a separator line, a centered title, and
its content lines (Delligatti, *SysML Distilled* §3.4, Figure 3.1):

```python
fc = d.add_node('Flight Computer', ['block'],
    compartments=[('constraints', ['sm : Sufficient Memory']),
                  ('values', ['memoryCapacity : Mb', 'dataPerOrbit : Mb'])])
```

#### Per-edge-end labels (SysML v1 §3.5)

In addition to the mid-path `label`, an edge can pin a role name and/or
multiplicity near each end:

```python
d.compose(satellite, eps, target_label='eps 1')       # diamond at whole end
d.add_edge(eps, fc, source_label='2..3', label='Power Cable')
```

#### Diagram-kind frame (SysML v1 §2.4/§3.3)

The whole content can be enclosed in a frame whose header names the diagram
kind, the kind+name of the model element it represents, and the diagram name:

```python
d.add_frame('bdd', element_kind='package', element_name='Structure',
            diagram_name='DellSat-77 Satellite Structure and Properties')
# header renders as:  bdd [package] Structure [DellSat-77 Satellite Structure and Properties]
```

In SVG output these render book-style: proportional font (Helvetica stack),
italic compartment titles, a white halo behind every edge label so lines
don't strike through the text, and the frame header as a dog-eared tag.
The braille renderer keeps the same content model with a header strip.

#### Flow-port glyphs and item flows (SysML v1 §3.4.1.5, §4.9)

Ports accept `direction='in'|'out'|'inout'|'nonatomic'` — the last renders
the `< >` symbol inside the port square (a nonatomic flow port typed by a
flow specification); `in`/`out` render the atomic-flow-direction arrows.

An edge can carry an item flow: a filled triangular arrowhead along the
connector (positionable, default midpoint) with the item's type as a halo
label near it:

```python
d.add_edge(eps, pc, source_port=po, target_port=pi,
           item_flow='° C', item_position=0.5)
```

Item-flow, end-label and compartment content all survive the DI/XMI
round-trips (`to_di`/`from_di`/`to_di_xmi`/`from_di_xmi`).

### 3. Edges

An `Edge` connects two nodes, with optional arrowheads at each end and an
optional label.

```python
from diagramboxes import Diagram, OPEN, TRIANGLE, FILLED, DASHED

d.add_edge(source, target)                                # default: open arrow at target
d.add_edge(source, target, source_style=FILLED,            # filled diamond at source
            target_style=TRIANGLE, label='generalizes')    # triangle at target
d.add_edge(source, target, line_style=DASHED)              # dashed line
```

#### Available arrowhead styles

| Constant | Shape | Usage |
|----------|-------|-------|
| `NONE` | (none) | Plain line end |
| `OPEN` | `>` | Default target arrow, composition |
| `TRIANGLE` | `△` | Generalization / inheritance |
| `DIAMOND` | `◇` | Aggregation (unfilled) |
| `FILLED` | `◆` | Composition (filled) |
| `DEFINITION` | `△⋯` | SysMLv2 definition (triangle + two dots) |
| `REDEFINITION` | `△∣` | SysMLv2 redefinition (triangle + bar) |
| `REFERENCE_SUBSETTING` | `△⋯⋯` | SysMLv2 reference-subsetting (triangle + two dot pairs) |
| `PORTION` | `◐` | Pac-man shape (filled circle with wedge cut from trailing side) |

#### Line styles

| Constant | Appearance |
|----------|-----------|
| `SOLID` | ─── continuous line |
| `DASHED` | ╌╌ dashed line |

#### Convenience methods for common UML relationships

`Diagram` provides three shorthand methods that set the correct arrowhead
and line styles automatically:

```python
d.compose(whole, part, label='contains')     # FILLED diamond, solid line
d.aggregate(whole, part, label='has')         # DIAMOND (empty), solid line
d.generalize(child, parent, label='is a')     # TRIANGLE (open), solid line
d.depend(client, supplier, label='uses')      # OPEN arrow, dashed line
d.annotate(client, supplier, label='spec')    # OPEN arrow, dashed line (SysMLv2)
```

Each accepts the same `**kw` as `add_edge` — pass `label`, `source_port`,
`target_port`, etc. Explicit `source_style`/`target_style` override the
defaults.

Run `poetry run python demo_relations.py` to see all arrowhead styles
and convenience methods in action.

### 4. Ports

Ports are small boxes on a node's boundary, used in UML/SysML for structured
connectors and proxy ports.

```python
sensor = d.add_node('SensorCluster', ['block'])
actuator = d.add_node('ActuatorDriver', ['block'])

out_port = sensor.add_port('out', side='right', direction='out')   # auto-distributed
in_port  = actuator.add_port('in', side='left', direction='in')

d.add_edge(sensor, actuator, source_port=out_port, target_port=in_port,
           target_style=None, label='data')
```

**Auto-distribution:** when `offset=None` (the default), ports on the same side
are automatically spaced evenly with a minimum gap of 8 px. This makes it easy
to add multiple ports:

```python
hub = d.add_node('Hub')
# 3 ports on the left, 2 on the right — all evenly spaced
hub.add_port('L1', side='left')
hub.add_port('L2', side='left')
hub.add_port('L3', side='left')
hub.add_port('R1', side='right')
hub.add_port('R2', side='right')
```

For precise positioning, pass an explicit `offset` (0.0–1.0, proportion along
the side):

```python
port = node.add_port('out', side='right', offset=0.25)  # 25% from top
```

Port-to-port edges use Z-shaped (3-segment) routing with a perpendicular
docking segment into the target port face.

#### Interface symbols on ports (SysML v1 §3.4.1.5)

Standard ports can carry *provided* (lollipop) or *required* (socket)
interfaces — the ball-and-socket notation. Symbols fan out with increasing
stick length per index so stacked interfaces stay readable:

```python
sp = eps.add_port('pow', side='left')
sp.add_interface('Power Generation', kind='provided')   # lollipop
sp.add_interface('Status Reporting', kind='required')   # socket
```

Interfaces serialize through DI (`interfaces` on the port payload) and XMI
(nested `<interface name kind>` elements). Entry/exit points
(`EntryPoint`/`ExitPoint`) render as the half-arrow state-machine boundary
notation.

#### Frame ports (SysML v1 §4.8)
A port can sit ON the diagram-kind frame itself, representing an interaction
point on the header block's boundary (e.g. the satellite's solar panels
reaching the external environment):

```python
d.add_frame('ibd', element_kind='block',
            element_name='DellSat-77 Satellite', diagram_name='Services View')
fp = d.add_frame_port('solarPanel', side='left', offset=0.3)
fp.add_interface('Light Source', kind='required')
d.add_edge(fp, eps_part, source_port=fp, target_style=OPEN)
```

Frame ports are positioned straddling the frame border once layout settles,
and their edges route in a second pass. Both renderers draw them; DI and XMI
round-trip the frame and its ports.

#### Requirements notation (SysML v1 §11)

```python
req = d.add_requirement('Hohmann Transfer', req_id='R-HT',
                        text='The satellite shall...')   # «requirement» + id/text compartments

d.req_derive(derived_req, req)      # «deriveReqt» dashed dependency
d.req_trace(a, b)                   # «trace»
d.req_refine(a, b)                  # «refine»
d.req_satisfy(block, req)           # «satisfy»
d.req_verify(test_case, req)        # «verify»
```

Every relationship is the SysML dependency notation: dashed line with an
open arrowhead, the stereotype keyword at the midline.

#### Package notation (SysML v1 §10)

```python
pkg = d.add_package('Domain')                       # folder symbol with the tab
lib = d.add_package('Libraries', stereotypes=['modelLibrary'])  # «modelLibrary»
d.pkg_contain(pkg, contained)       # crosshair: circled plus on the namespace end
d.pkg_import(client, supplier)      # dashed «import»
d.pkg_conform(view, viewpoint)      # dashed «conform» (§10.7.4)
```

Specialized package kinds render folder tabs with their stereotype keyword:
`«model»`, `«modelLibrary»`, `«profile»`, `«view»`.

### 4b. Sequence diagrams (SysML v1 §7.4–7.7)

Sequence elements are positional: lifelines auto-space their head columns;
messages anchor at explicit `y` rows (time flows downward). The layout engine
does not route them.

```python
d.add_frame('sd', element_kind='interaction', element_name='Initialize MANS')
fc = d.add_lifeline('fc : Flight Computer')
mans = d.add_lifeline('mans : MANS')

d.seq_async(fc, mans, y=30, label='measureAltitude')   # solid, open arrow
d.seq_sync(fc, mans, y=44, label='fireThrusters')       # solid, filled arrow
d.seq_reply(mans, fc, y=56)                             # dashed, open arrow
d.seq_found(fc, y=14, label='e( )')    # enters from the frame border
d.seq_lost(fc, y=58, label='x( ) : r', to_right=False)  # leaves to the border
driver = d.add_lifeline('mansdd : MANS Device Driver', created=True)
d.seq_create(fc, driver, label='initializeMANS')        # lands at the head
d.seq_exec(fc, 44, 60)                                  # thin exec rectangle
d.destroy(driver)                                       # X at the tail end
```

Message ends attach to the *edges* of an execution specification when one
covers the row (§7.7); self-messages draw as a small loop with the name
beside the arrowhead. Lifelines, messages, exec specs and destruction
occurrences all round-trip through DI and XMI.

#### Combined fragments and interaction uses (§7.9–7.10)

```python
d.seq_fragment([fc, mans], y1=40, y2=90, operator='opt',
               guard='isCommandValid == True')
d.seq_fragment([fc, mans], y1=40, y2=140, operator='alt',
               guard='sensorStatus == True',
               operands=[(100, 'sensorStatus == True'), (130, 'else')])
d.seq_fragment([fc, mans], y1=40, y2=120, operator='loop', range='(2, *)')
d.seq_ref([fc, mans], y1=40, y2=80, name='Bring MANS Hardware Online')
```

Each fragment draws the operator in the upper-left pentagon, dashed operand
separators with the operand's guard in square brackets below, and — for
interaction uses — an opaque `ref` rectangle the participating lifelines
disappear behind, with the referenced interaction's name centered inside.

#### Sequence constraints and state invariants (§7.8)

```python
d.add_frame('sd', element_kind='interaction', element_name='Execute Transfer')
fc = d.add_lifeline('fc : Flight Computer')

d.seq_constraint(fc, y=14, text='{2 min .. 5 min}')   # duration float
d.seq_exec(fc, 20, 50)
d.seq_constraint(fc, y=24, text='{executionTime}', dx=-30)  # beside
d.seq_constraint(fc, y=38, text='orbitSet',            # state invariant:
                 state_notation=True)                  # round-cornered
```

Time/duration constraints float as brace text over (or, with `dx`, beside) a
lifeline just above the bound event; state invariants render as round-cornered
rectangles naming the state. All round-trip through DI and XMI.

### 4c. Parametric diagrams (SysML v1 §9.4–9.8)

Constraint properties are rounded nodes; constraint parameters are small
squares docked on the *inside* of their owner's boundary (or on the frame
itself when the frame represents a constraint block); value properties are
plain rectangles; binding connectors are arrowless solid lines routed
straight between the docked boundary points.

```python
d.add_frame('par', element_kind='constraintBlock', element_name='Hohmann Transfer')
tos = d.par_constraint('tos', 'Transfer Orbit Size')
ttof = d.par_constraint('ttof', 'Transfer Time of Flight',)

r1_fr = d.par_param('r1', 'km', side='left', offset=0.25)   # on the frame
r2_tos = d.par_param('r2', 'km', tos, side='right', offset=0.2)
r3_ttof = d.par_param('r3', 'km', ttof, side='left', offset=0.4)
d.bind(r1_fr, r2_tos)                                        # equality
d.bind(r3_ttof, r2_tos)                                      # param ↔ param

vp = d.par_value('timeOfFlight', 'min', default='452.4')     # block frames
vp2 = d.par_value('currentOrbitRadius', 'km', mult='0..1')
```

Constraint parameters, binding flags and the rounded/`par` round-trip all
carry through DI and XMI (`di:ParParam` elements, `binding="true"` edges,
`rounded="true"` shapes). Frame-attached sockets STRADDLE the frame border
(§4.8 frame-port precedent — set `d.frame_pad` so socket labels have a
band inside the border); owner boxes auto-widen to seat their longest
parameter label; `node.set_min_height(h)` reserves room for param rows.
Socket labels print just above the connector leg, inside the frame.

### 4d. Use case diagrams (SysML v1 §5.4–5.11)

Use case ellipses take the verb-phrase name inside; actors draw as stick
figures with the name beneath as a deferred halo label (the association
lines anchor on the figures' sides, never the bottom where the name
hangs); the system boundary nests its use cases as composite children.
Set `d.reanchor_nested = False` so associations reaching into the
boundary touch the ellipses themselves (§5.8), not the boundary rect.

```python
d.add_frame('uc', element_kind='package', element_name='Behavior')
sb = d.subject('DellSat-77 Satellite')
base = sb.add_child(d.usecase('Execute Hohmann transfer'))   # §5.5
fc  = d.actor('Flight Controller')                            # stick figure §5.7
sat = d.actor('DellSat-77 Ground Station', stick_figure=False)

d.association(fc, base, source_label='1..1', target_label='0..*')  # §5.8
inc = sb.add_child(d.usecase('Send command'))
d.include(base, inc)                                          # «include» §5.10
sub = sb.add_child(d.usecase('Send real-time command'))
d.generalize(sub, inc)                                        # §5.5
d.extend(sb.add_child(d.usecase('Abort via safing')), base)   # «extend» §5.11
```

Use cases, actors and the boundary round-trip DI/XMI as their own
`ddKind`s (`UseCase`, `Actor` with `stickFigure`); «include»/«extend»
round-trip through the edge label.

### 4e. Fixed-position pins (v0.14.4): reproducing reference figures

```python
from diagramboxes import Diagram
d = Diagram()
a = d.add_node('Definition', at=(67, 70))
b = d.add_node('PartUsage', at=(455, 70))
d.add_edge(b, a, source_label='0..*',
           target_label='+/partOwningDefinition')
d.render_svg()
```

When EVERY node carries an `at` hint the renderer honors those
coordinates directly and routes the edges as orthogonal channels
between the pinned boxes (facing sides: vertical sides within a row,
top/bottom sides between rows). Partial pinning falls back to
auto-layout, so mixed diagrams are unaffected. This is the mechanism
behind `sysml-v2-repro/fig2diagram.py`, which converts the SysML v2
release metamodel SVGs (`doc/images/sysml/*.svg`) into pinned
diagramboxes renders — the ladder-family figures verified 10/10 and
9/10 under gemma vision scoring.

### 4f. Activity diagrams (SysML v1 §6.5–6.9)

```python
d = Diagram()
st = d.add_start('Start', at=(0, 0))
cb = d.call_behavior('ma', 'Measure altitude', at=(120, 0))   # rake + 'ma : Measure altitude'
wt = d.add_wait_time('after (2 s)', at=(280, 0))              # hourglass (§6.8.5)
ev = d.add_accept_event('Orbit Radius Updated', at=(280, 120))# notched pentagon (§6.8.4)
sn = d.add_send_signal('Orbit Radius Updated', at=(120, 240)) # signpost (§6.8.3)
fin = d.add_done('Done', at=(280, 240))                       # activity final
d.control_flow(st, cb)                       # dashed, open arrowhead (§6.7.2)
d.control_flow(cb, wt, guard='sample ready') # guards print as [ .. ] (§6.9.3)
d.object_flow(wt, ev)                        # solid, open arrowhead (§6.7.1)
d.control_flow(ev, fin)
d.render_svg()
```

Activity control nodes: `add_start` (filled circle), `add_done`
(activity final — bullseye), `add_terminate` (flow final — circled X),
`add_decision` / `add_merge` (hollow diamonds), `add_fork` / `add_join`
(synchronization bars). All accept `at=...` hints: when every node AND
every top-level activity carries a hint, the whole diagram renders at
those coordinates and flows route as orthogonal channels between the
shapes (token anchors land on the glyph, not on a hanging expression).

### 5. Rendering to SVG

```python
svg = d.render_svg(routing='orthogonal', node_gap=60)
with open('/tmp/diagram.svg', 'w') as f:
    f.write(svg)
```

The SVG uses vector lines, polygons for arrowheads, and `<text>` elements.
Open the result in any browser or vector-editing tool. The `scale` parameter
(default 1.5) controls the output size.

### 6. Full workflow example

```python
from diagramboxes import Diagram, OPEN, TRIANGLE, FILLED, DASHED

d = Diagram()

# Layer 0
ecu = d.add_node('ECU', ['block'],
    attributes=['+ voltage : float', '+ temp : float'])

# Layer 1
sensor   = d.add_node('SensorCluster', ['block'])
actuator = d.add_node('ActuatorDriver', ['block'],
    attributes=['+ apply()'])
display  = d.add_node('DisplayUnit', ['block'])

# Ports (direction: in = arrow toward node, out = arrow away from node)
sns_out  = sensor.add_port('out', side='right', offset=0.3, direction='out')
act_in   = actuator.add_port('in', side='left', offset=0.3, direction='in')
act_out  = actuator.add_port('out', side='right', offset=0.5, direction='out')
disp_in  = display.add_port('in', side='left', offset=0.5, direction='in')

# Traditional top-down edges
d.add_edge(ecu, sensor,   source_style=FILLED, target_style=OPEN, label='reads')
d.add_edge(ecu, actuator, source_style=FILLED, target_style=OPEN, label='commands')
d.add_edge(ecu, display,  source_style=FILLED, target_style=OPEN, label='updates')

# Lateral port-to-port edges (port direction arrows suffice, no edge arrowheads)
d.add_edge(sensor, actuator, source_port=sns_out, target_port=act_in,
           target_style=None, label='data')
d.add_edge(actuator, display, source_port=act_out, target_port=disp_in,
           target_style=None, label='output')

# Terminal output
print(d.render(routing='orthogonal', node_gap=60))

# SVG output
svg = d.render_svg(routing='orthogonal', node_gap=60)
with open('/tmp/diagram.svg', 'w') as f:
    f.write(svg)
```

---

## Routing Engines

Composite (nested) nodes — v0.4.0:

```python
from diagramboxes import Diagram, FILLED

d = Diagram()
vehicle = d.add_node('Vehicle', ['part def'], rounded=True)
engine = d.add_node('Engine', ['part'], parent=vehicle)  # drawn inside
d.add_edge(engine, gearbox, target_style=FILLED)         # internal edge
```

Ports with inside labels (`add_port(..., label_inside=True)`) get
their own vertical band — the marker and label sit clear of the box
text (used by structured interconnection views).

### Port-aware routing (v0.5.0)

The sugiyama layering positions nodes without regard for the sides
their ports face; port-to-port edges are therefore routed
**obstacle-aware**: candidate paths are validated against every
foreign node body and port box, and side-facing ports get
wrap-around bypasses through free bands (leave the source port, run
through the gap between node rows, descend outside the target box,
approach the port from its own side). Edges with a single ported end
are anchored at the port boundary instead of the node centre. The
plain Z-shape is kept unchanged whenever it is already clear.

Decision / merge diamonds and fork/join bars now accept
`parent=` (nest inside composites), matching `add_start` /
`add_done`:

Children are packed in rows under the title/attribute area; internal
(same-parent) edges route inside the composite; cross-boundary edges
re-anchor to the outermost ancestor. Pseudostates nest too:
`d.add_final_state(parent=composite)`. Decision diamonds nest:
`d.add_decision('guard?', parent=composite)`.

diagramboxes provides five routing engines, selectable via the `routing` parameter:

```python
d.render(routing='orthogonal')    # or 'straight', 'sugiyama', 'elk', 'diagramedges'
d.render_svg(routing='sugiyama')
```

### `straight`

**File:** `layout.py:Drawing._route_straight()` (line 99)

Center-to-center straight lines. For adjacent layers, ports are distributed
evenly along the node boundary using `_distribute_ports()`. For non-adjacent
layers or same-layer edges, falls back to direct center-to-center diagonals.

Best for: quick sketches, small diagrams (≤10 edges).

### `orthogonal` (homegrown)

**File:** `layout.py:Drawing._route_orthogonal()` (line 191)

Three-segment Manhattan paths (down → across → down) with:
- **Distributed boundary ports** via `_get_port()` / `_distribute_ports()`
- **Gap y-level candidates** between layers, tested for obstacle intersection
  via `_segment_hits()`
- **Edge-edge avoidance** via `gap_used` counter — each edge sharing a gap
  gets a 3 px vertical offset
- **Reverse-edge handling** (source below target) — routes upward from the
  source's top port to the target's bottom port
- **Port-to-port routing** via `_port_route()` — Z-shaped (3-segment) paths
  with a 4 px perpendicular docking segment into the target port face

Best for: medium diagrams (10–30 edges), SysML block diagrams, UML
composite structure.

### `sugiyama` (pure-Python)

**File:** `sugiyama.py` (410 lines)

Full 5-stage Sugiyama framework:

| Stage | Function | Lines | Description |
|-------|----------|-------|-------------|
| 1. Cycle removal | `remove_cycles()` | ~40 | Greedy DFS: reverses back-edges |
| 2. Layer assignment | `assign_layers()` | ~50 | Longest-path from roots to sinks |
| 3. Crossing minimization | `minimize_crossings()` | ~120 | Barycenter layer sweep (forward + backward, up to 24 passes) |
| 4. Node positioning | `position_nodes()` | ~80 | X/Y assignment within layers, centered |
| 5. Edge routing | `route_edges()` | ~200 | Orthogonal with obstacle avoidance |

**Key properties:**
- Correctly handles non-adjacent edges (unlike the homegrown `orthogonal`
  which uses BFS-shortest-path layering)
- Crossing minimization can get stuck in local minima
- Ports: the layered positioning itself does not model port sides,
  but port edges are routed **obstacle-aware** after positioning
  (wrap-around bypasses; single-ported edges anchor at the port
  boundary) — see `Port-aware routing` above

Best for: directed graphs, flow charts, diagrams with non-adjacent
edges.

### `elk` (ELKjs subprocess)

**File:** `elk.py` (211 lines)

Bridges to the [Eclipse Layout Kernel](https://www.eclipse.org/elk/) via a
Node.js subprocess. The pipeline:

1. `to_elk_json()` — converts Diagram → ELK JSON graph format with
   `elk.algorithm: layered`, `elk.edgeRouting: ORTHOGONAL`, port constraints,
   and label placement options
2. `elk_layout()` — spawns `node -e`, pipes JSON via stdin, reads result
   from stdout (30-second timeout)
3. `apply_elk_result()` — maps ELK positions/waypoints back to Diagram nodes
   and edges

**Requirements:**
```bash
npm install elkjs
node --version  # v16+
```

**Layout options configured** (`elk.py` lines 136–148):

| Option | Value | Effect |
|--------|-------|--------|
| `elk.algorithm` | `layered` | Layered (Sugiyama-based) |
| `elk.direction` | `DOWN` | Top-to-bottom |
| `elk.edgeRouting` | `ORTHOGONAL` | Right-angle bends |
| `elk.layered.spacing.nodeNodeBetweenLayers` | `60` | Vertical layer gap |
| `elk.spacing.nodeNode` | `20` | Horizontal node gap |
| `elk.portConstraints` | `FIXED_SIDE` | Ports stay on assigned side |
| `elk.layered.nodePlacement.strategy` | `SIMPLE` | Basic node positioning |

Best for: production-quality layouts, large diagrams (30+ nodes),
when visual polish matters more than startup time (~500 ms subprocess
spawn overhead).

### `diagramedges` (pure-Python ELK port)

**File:** `diagramedges_layout.py` (thin wrapper over `elk.py`'s JSON conversion)

Bridges to the Eclipse Layout Kernel via
[diagramedges](https://github.com/mycr0ft/diagramedges), a pure-Python port
of elkjs (the successor of depetrol's dormant `pyelk` package).  Where
the `elk` engine shells out to Node.js, the `diagramedges` routing mode runs the
layout in-process: **no Node.js, no JVM, no subprocess**, which makes it a
natural fit for a pythonic project like diagramboxes.  Because
diagramedges speaks the same ELK JSON format as elkjs, this
engine reuses the exact same `to_elk_json()` / `apply_elk_result()` pipeline
as `elk`; only the layout backend is swapped.

**Requirements:**
```bash
pip install diagramedges   # or: poetry install --extras diagramedges
```

**Usage:**
```python
d.render(routing='diagramedges')   # terminal output
d.render_svg(routing='diagramedges')  # or the deprecated 'pyelk' alias
```

Best for: getting ELK-quality layouts without a Node.js runtime, and for
pure-Python environments where spawning a subprocess is undesirable.

> **Maturity note:** the engine's lineage is long (the ELK Java project, then
> elkjs, then pyelk, now diagramedges), but the 0.x Python package itself is
> young.  It's worth trying for the zero-runtime ergonomics, but
> verify its output against `elk` (elkjs) on non-trivial graphs, and fall back
> to `elk` or `sugiyama` if you hit layout-quality or option-coverage gaps.

---

## Renderers

### Terminal renderer (drawille)

**File:** `primitives.py` (219 lines)

The terminal renderer uses the [drawille](https://github.com/asciimoo/drawille)
library to convert vector primitives to Unicode braille characters
(U+2800–U+28FF). Each braille character represents a 2×4 pixel grid.

**Architecture:**

1. `drawille.Canvas.set(x, y)` — sets a pixel at (x, y)
2. `drawille.line(x1, y1, x2, y2)` — Bresenham line iterator returning
   pixel coordinates
3. `drawille.Canvas.set_text(x, y, text)` — writes ASCII text at a pixel
   position (converted to character row/col via `x//2, y//4`)
4. `drawille.Canvas.frame()` — produces the output string

**Drawing functions** (all in `primitives.py`):

| Function | Lines | What it draws |
|----------|-------|---------------|
| `draw_line()` | 74–82 | Single line segment (solid or dashed) |
| `draw_arrowhead()` | 85–87 | Dispatches to `_draw_open`, `_draw_triangle`, `_draw_diamond` |
| `draw_relation()` | 92–107 | Straight line + arrowheads + perpendicular label |
| `draw_polyline()` | 112–177 | Multi-segment polyline + arrowheads + Manhattan-midpoint label with collision avoidance |
| `draw_class_box()` | 199–219 | Rectangular box + centered text + optional separator + attributes |
| `draw_port_box()` | 267–305 | Small rectangle (8×12 px) with optional direction arrow and label |

**Label collision avoidance** (`draw_polyline()` lines 162–176):
Uses a shared `used_labels` set. When a label position is already occupied
(within a 10×5 px window), it tries a spiral of offsets:

```
(0,0) → (0,12) → (12,0) → (0,-8) → (-12,0) → (0,20) → ...
```

### SVG renderer

**File:** `svg_canvas.py` (252 lines)

The SVG renderer produces W3C-standard SVG 1.1 output. It mirrors the structure
of the terminal renderer but operates at the vector level.

**`SvgCanvas` class** (`svg_canvas.py` lines 41–146):

| Method | SVG element |
|--------|-------------|
| `add_line()` | `<line>` with optional `stroke-dasharray` |
| `add_rect()` | `<rect>` with fill and stroke |
| `add_text()` | `<text>` with `text-anchor`, `font-family="monospace"` |
| `add_polygon()` | `<polygon>` for arrowheads |
| `add_polyline()` | `<polyline>` for multi-segment edges |
| `add_group()` / `close_group()` | `<g>` for grouping |
| `output()` | Wraps all elements in `<svg>` with computed viewBox |

All coordinates are scaled by a configurable `scale` factor (default 1.5)
via `SvgCanvas.s()`. Text labels use `text-anchor="middle"` for automatic
centering.

**SVG drawing functions:**

| Function | What it draws |
|----------|---------------|
| `svg_draw_edge()` | Edge polylines with arrowhead polygons at endpoints and label text |
| `svg_draw_node()` | Rect + centered text lines + optional separator line |
| `svg_draw_port()` | Small rect + centered label |

Arrowheads are computed as `(<polygon> ...)` vectors via `_arrow_polygon()`
(lines 44–81), scaled to `ARROW_SIZE` for better SVG visibility.

---

## Diagram interchange (OMG DD/DI)

Diagrams serialize to and restore from the element shapes of the OMG
Diagram Definition specification, v1.1 — Diagram Interchange
(https://www.omg.org/spec/DD/1.1): `DI::Diagram`, `DI::Shape` (bounds),
`DI::Edge` (source, target, waypoints), `DC::Point`/`DC::Bounds`, with
diagramboxes-specific details (ports, pseudostates, arrow styles)
carried as language-specific DI properties, the extension mechanism DD
defines for modeling languages.

```python
from diagramboxes import Diagram, to_di, from_di

d = Diagram()
a = d.add_node('A', ['block'])
b = d.add_node('B')
d.add_edge(a, b, label='conn')
d.layout()

payload = to_di(d)        # JSON-ready dict
json.dump(payload, open('model.di.json', 'w'))

d2 = from_di(json.load(open('model.di.json')))
assert d2.render() == d.render()
```

The same payload projects into an `xmi:XMI` document using the DD DI/DC
namespaces (`to_di_xmi` / `from_di_xmi`) — the form DI-reading tools
consume:

```python
from diagramboxes import to_di_xmi, from_di_xmi

xml = to_di_xmi(payload, name='MyDiagram')   # xmi:XMI text
d3 = from_di(from_di_xmi(xml))               # same exact restore
```

Round trips are exact: ids, styles, ports, waypoints, geometry, and
composite nesting (view children, state substates) all survive. Call
`layout()` before `to_di` if you want computed coordinates in the file.

## API Reference

### Package exports (`__init__.py`)

```python
from diagramboxes import (
    # Arrowhead styles
    NONE, OPEN, TRIANGLE, DIAMOND, FILLED, DEFINITION, REDEFINITION, REFERENCE_SUBSETTING, PORTION,
    # Line styles
    SOLID, DASHED,
    # Drawing primitives
    draw_line, draw_arrowhead, draw_relation, draw_polyline,
    draw_class_box, draw_port_box, PORT_W, PORT_H, ARROW_SIZE,
    # Core classes
    Diagram, Node, Edge, Port,
    # Routing engines
    sugiyama_layout, layout_with_elk, layout_with_diagramedges,
    # SVG renderer
    SvgCanvas, svg_draw_edge, svg_draw_node, svg_draw_port,
)
```

### `class Node`

| Method / Attribute | Description |
|-------------------|-------------|
| `Node(name, stereotypes=None, attributes=None)` | Create a node |
| `.add_port(label, side='left', offset=None)` | Add a port; `None` = auto-distribute; returns `Port` |
| `.add_attribute(text)` | Add an attribute line |
| `.x, .y, .w, .h` | Position and size (set by layout) |
| `.cx, .cy` | Center coordinates (properties) |
| `.box()` | Returns `(x1, y1, x2, y2)` |
| `.contains(px, py)` | Point-in-rect test |

### `class Port`

| Attribute | Description |
|-----------|-------------|
| `.label` | Port label text |
| `.side` | One of `'left'`, `'right'`, `'top'`, `'bottom'` |
| `.offset` | Proportional position along side (0.0–1.0) or `None` for auto-distribution |
| `.parent` | The owning `Node` |
| `.x, .y, .w, .h` | Position and size (8×12 px) |
| `.cx, .cy` | Center coordinates |
| `.box()` | Returns `(x1, y1, x2, y2)` |
| `.update_pos()` | Recompute position from parent's current bounds |

### `class Edge`

| Parameter | Description |
|-----------|-------------|
| `Edge(source, target, ...)` | `source`/`target` are `Node` objects |
| `source_style` | Arrowhead at source: `NONE`, `OPEN`, `TRIANGLE`, `DIAMOND`, `FILLED`, `DEFINITION`, `REDEFINITION`, `REFERENCE_SUBSETTING`, `PORTION` |
| `target_style` | Arrowhead at target (default: `OPEN`) |
| `line_style` | `SOLID` or `DASHED` |
| `label` | Text label at midpoint (optional) |
| `source_port` | `Port` object for source connection (optional) |
| `target_port` | `Port` object for target connection (optional) |
| `.waypoints` | List of `(x, y)` tuples set by routing |
| `.route(*points)` | Set waypoints |

### `class Diagram`

| Method | Description |
|--------|-------------|
| `add_node(name, stereotypes=None, attributes=None)` | Create and register a `Node` |
| `add_edge(source, target, **kw)` | Create and register an `Edge` |
| `compose(whole, part, **kw)` | Composition: `source_style=FILLED`, `target_style=NONE` |
| `aggregate(whole, part, **kw)` | Aggregation: `source_style=DIAMOND`, `target_style=NONE` |
| `generalize(child, parent, **kw)` | Generalization: `source_style=NONE`, `target_style=TRIANGLE` |
| `depend(client, supplier, **kw)` | Dependency: `line_style=DASHED`, `target_style=OPEN` |
| `annotate(client, supplier, **kw)` | SysMLv2 annotation (same style as `depend`) |
| `layout(routing='orthogonal', layer_gap=50, node_gap=12, margin=8)` | Compute positions and waypoints |
| `render(routing='orthogonal', ...)` | Layout + return terminal braille string |
| `render_svg(routing='orthogonal', ..., scale=1.5)` | Layout + return SVG string |

---

## Architecture overview

```
                    ┌──────────────────────────┐
                    │     Diagram (layout.py)   │
                    │  Node, Edge, Port classes  │
                    │  Layer assignment, routing │
                    └──────┬──────────┬─────────┘
                           │          │
              ┌────────────┘          └────────────┐
              ↓                                    ↓
     ┌─────────────────┐                 ┌──────────────────┐
     │   primitives.py  │                 │   svg_canvas.py   │
     │  drawille-based   │                 │  SVG 1.1 output   │
     │  raster drawing   │                 │  vector drawing   │
     └────────┬─────────┘                 └────────┬─────────┘
              ↓                                    ↓
     ┌─────────────────┐                 ┌──────────────────┐
     │ drawille.Canvas  │                 │   <svg> string   │
     │ braille chars    │                 │   XML elements   │
     └─────────────────┘                 └──────────────────┘

      Routing engines (all feed into Diagram):
        layout._route_orthogonal()   — homegrown 3-segment
        layout._route_straight()     — center-to-center
        sugiyama.sugiyama_layout()   — 5-stage Sugiyama
        elk.layout_with_elk()        — ELKjs subprocess (Node.js)
        diagramedges_layout.layout_with_diagramedges() — diagramedges (pure-Python ELK port)
```

---

## Known limitations

- **Label-over-line overwrite:** drawille's `set_text()` replaces braille
  characters with ASCII text at the target position. Labels falling on bus
  lines break the line visually. The SVG renderer does not have this issue.
- **Sugiyama crossing minimization** can get stuck in local minima on
  complex graphs.
- **Sugiyama layering does not model port sides:** port edges are
  routed obstacle-aware after positioning (wrap-around bypasses,
  port-boundary anchoring) but the layering heuristic itself does not
  know about them.
- **ELKjs subprocess overhead** (~500 ms per layout). Not suitable for
  interactive use.
- **ELKjs produces wider diagrams** with different spacing than our Python
  routers — may exceed terminal width.
## License

MPL-2.0. See `LICENSE`.

Note on dependencies: `drawille` (the braille canvas) is licensed
AGPL-3.0-or-later. MPL-2.0 is compatible with the AGPL through its secondary-licence clause, and
the network clause of AGPL section 13 applies to the combined work, so a network
service built on diagramboxes must offer the corresponding source of the
combination. Replacing drawille with an in-tree canvas would remove that
constraint.

# boxes
