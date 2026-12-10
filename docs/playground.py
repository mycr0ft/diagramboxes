"""diagramboxes live playground: build a diagram, lay it out, inject the SVG.

Runs under PyScript/Pyodide. The diagramboxes wheel is pulled from PyPI with
micropip (deps=False: drawille stays out of the browser; braille output is
terminal-only). Fallback for local development: fetch the freshly built wheel
from the repo's dist/ directory and zipimport it.
"""

import time

import js

WHEEL_FALLBACKS = [
    '/dist/diagramboxes-0.18.6-py3-none-any.whl',
    '/dist/diagramboxes-0.18.5-py3-none-any.whl',
]

MIN_VERSION = (0, 18, 6)

_db = None          # resolved diagramboxes module
_de = None          # resolved diagramedges module (None if it failed to load)
_source = 'PyPI (micropip)'


def status_text():
    return js.document.querySelector('#status').textContent


def status(msg, err=False):
    el = js.document.querySelector('#status')
    el.textContent = msg
    el.classList.toggle('err', err)


# ---------------------------------------------------------------- diagrams

BLOCKS_SOURCE = """\
from diagramboxes import Diagram, FILLED, OPEN, DASHED

d = Diagram()
ecu = d.add_node('ECU', ['block'],
    attributes=['+ voltage : float', '+ temp : float', '# state : int'])
sensor = d.add_node('SensorCluster', ['block'],
    attributes=['- calibrate()', '+ read()'])
actuator = d.add_node('ActuatorDriver', ['block'],
    attributes=['+ apply()', '- limit()'])
display = d.add_node('DisplayUnit', ['block'])

sns_out = sensor.add_port('out', side='right', offset=0.25, direction='out')
sns_cfg = sensor.add_port('cfg', side='right', offset=0.75, direction='out')
act_data = actuator.add_port('data', side='left', offset=0.25, direction='in')
act_cfg = actuator.add_port('cfg', side='left', offset=0.75, direction='in')
act_out = actuator.add_port('out', side='right', offset=0.5, direction='out')
disp_in = display.add_port('in', side='left', offset=0.5, direction='in')

d.add_edge(ecu, sensor, source_style=FILLED, target_style=OPEN, label='reads')
d.add_edge(ecu, actuator, source_style=FILLED, target_style=OPEN, label='commands')
d.add_edge(ecu, display, source_style=FILLED, target_style=OPEN, label='updates')
d.add_edge(sensor, actuator, source_port=sns_out, target_port=act_data,
           target_style=OPEN, label='data')
d.add_edge(sensor, actuator, source_port=sns_cfg, target_port=act_cfg,
           line_style=DASHED, target_style=OPEN, label='config')
d.add_edge(actuator, display, source_port=act_out, target_port=disp_in,
           target_style=OPEN, label='output')
"""

COMPOSITES_SOURCE = """\
from diagramboxes import Diagram, FILLED

d = Diagram()
vehicle = d.add_node('Vehicle', ['part def'], rounded=True)
engine = d.add_node('Engine', ['part'], parent=vehicle, rounded=True)
gearbox = d.add_node('Gearbox', ['part'], parent=vehicle, rounded=True)
pump = d.add_node('Pump', ['part'], parent=vehicle, rounded=True)
tank = d.add_node('Tank', ['part'], rounded=True)

d.add_edge(pump, tank, label='supply')                            # cross-boundary
d.add_edge(engine, gearbox, target_style=FILLED, label='drives')  # internal
d.add_edge(tank, pump, label='feed', line_style=DASHED)
"""

STATE_SOURCE = """\
from diagramboxes import Diagram

d = Diagram()
off = d.add_state('Off', attributes=['entry / powerOn()', 'exit / powerOff()'])
run = d.add_state('Running', attributes=['do / spin()'])
standby = d.add_state('Standby', substates=[run])
fail = d.add_state('Failed')
on = d.add_state('On', attributes=['entry / ignite()', 'exit / quench()'])

init = d.add_initial()
choice = d.add_choice('audit?')
final = d.add_final_state()

d.add_edge(init, off, target_style=None)
d.add_edge(off, on, target_style=None, label='START')
d.add_edge(on, choice, target_style=None, label='tick')
d.add_edge(choice, run, target_style=None, label='ok')
d.add_edge(choice, fail, target_style=None, label='bad')
d.add_edge(fail, on, target_style=None, label='reset')
d.add_edge(run, final, target_style=None)
"""

ACTIVITY_SOURCE = """\
from diagramboxes import Diagram, OPEN

d = Diagram()
start = d.add_start('go')
fork = d.add_fork('fork', w=36, h=4)
a1 = d.add_node('DoThis', ['action'], rounded=True)
a2 = d.add_node('DoThat', ['action'], rounded=True)
join = d.add_join('join', w=36, h=4)
dec = d.add_decision('ok?', size=28)
a3 = d.add_node('WrapUp', ['action'], rounded=True)
merge = d.add_merge('merge', size=28)
done = d.add_done('done')
term = d.add_terminate('kill')

d.add_edge(start, fork, source_style=None, target_style=None)
d.add_edge(fork, a1, source_style=None, target_style=OPEN)
d.add_edge(fork, a2, source_style=None, target_style=OPEN)
d.add_edge(a1, join, source_style=None, target_style=OPEN)
d.add_edge(a2, join, source_style=None, target_style=OPEN)
d.add_edge(join, dec, source_style=None, target_style=OPEN)
d.add_edge(dec, a3, label='yes', source_style=None, target_style=OPEN)
d.add_edge(dec, term, label='no', source_style=None, target_style=OPEN)
d.add_edge(a3, merge, source_style=None, target_style=OPEN)
d.add_edge(merge, done, source_style=None, target_style=OPEN)
"""


def build_blocks(d, opts):
    from diagramboxes import Diagram, FILLED, OPEN, DASHED  # noqa: F401
    ecu = d.add_node('ECU', ['block'],
        attributes=['+ voltage : float', '+ temp : float', '# state : int'])
    sensor = d.add_node('SensorCluster', ['block'],
        attributes=['- calibrate()', '+ read()'])
    actuator = d.add_node('ActuatorDriver', ['block'],
        attributes=['+ apply()', '- limit()'])
    display = d.add_node('DisplayUnit', ['block'])
    sns_out = sensor.add_port('out', side='right', offset=0.25, direction='out')
    sns_cfg = sensor.add_port('cfg', side='right', offset=0.75, direction='out')
    act_data = actuator.add_port('data', side='left', offset=0.25, direction='in')
    act_cfg = actuator.add_port('cfg', side='left', offset=0.75, direction='in')
    act_out = actuator.add_port('out', side='right', offset=0.5, direction='out')
    disp_in = display.add_port('in', side='left', offset=0.5, direction='in')
    d.add_edge(ecu, sensor, source_style=FILLED, target_style=OPEN, label='reads')
    d.add_edge(ecu, actuator, source_style=FILLED, target_style=OPEN, label='commands')
    d.add_edge(ecu, display, source_style=FILLED, target_style=OPEN, label='updates')
    d.add_edge(sensor, actuator, source_port=sns_out, target_port=act_data,
               target_style=OPEN, label='data')
    d.add_edge(sensor, actuator, source_port=sns_cfg, target_port=act_cfg,
               line_style=DASHED, target_style=OPEN, label='config')
    d.add_edge(actuator, display, source_port=act_out, target_port=disp_in,
               target_style=OPEN, label='output')


def build_composites(d, opts):
    from diagramboxes import FILLED, DASHED
    vehicle = d.add_node('Vehicle', ['part def'], rounded=True)
    engine = d.add_node('Engine', ['part'], parent=vehicle, rounded=True)
    gearbox = d.add_node('Gearbox', ['part'], parent=vehicle, rounded=True)
    pump = d.add_node('Pump', ['part'], parent=vehicle, rounded=True)
    tank = d.add_node('Tank', ['part'], rounded=True)
    d.add_edge(pump, tank, label='supply')
    d.add_edge(engine, gearbox, target_style=FILLED, label='drives')
    d.add_edge(tank, pump, label='feed', line_style=DASHED)


def build_state(d, opts):
    off = d.add_state('Off', attributes=['entry / powerOn()', 'exit / powerOff()'])
    run = d.add_state('Running', attributes=['do / spin()'])
    standby = d.add_state('Standby', substates=[run])
    fail = d.add_state('Failed')
    on = d.add_state('On', attributes=['entry / ignite()', 'exit / quench()'])
    init = d.add_initial()
    choice = d.add_choice('audit?')
    final = d.add_final_state()
    d.add_edge(init, off, target_style=None)
    d.add_edge(off, on, target_style=None, label='START')
    d.add_edge(on, choice, target_style=None, label='tick')
    d.add_edge(choice, run, target_style=None, label='ok')
    d.add_edge(choice, fail, target_style=None, label='bad')
    d.add_edge(fail, on, target_style=None, label='reset')
    d.add_edge(run, final, target_style=None)


def build_activity(d, opts):
    from diagramboxes import OPEN
    start = d.add_start('go')
    fork = d.add_fork('fork', w=36, h=4)
    a1 = d.add_node('DoThis', ['action'], rounded=True)
    a2 = d.add_node('DoThat', ['action'], rounded=True)
    join = d.add_join('join', w=36, h=4)
    dec = d.add_decision('ok?', size=28)
    a3 = d.add_node('WrapUp', ['action'], rounded=True)
    merge = d.add_merge('merge', size=28)
    done = d.add_done('done')
    term = d.add_terminate('kill')
    d.add_edge(start, fork, source_style=None, target_style=None)
    d.add_edge(fork, a1, source_style=None, target_style=OPEN)
    d.add_edge(fork, a2, source_style=None, target_style=OPEN)
    d.add_edge(a1, join, source_style=None, target_style=OPEN)
    d.add_edge(a2, join, source_style=None, target_style=OPEN)
    d.add_edge(join, dec, source_style=None, target_style=OPEN)
    d.add_edge(dec, a3, label='yes', source_style=None, target_style=OPEN)
    d.add_edge(dec, term, label='no', source_style=None, target_style=OPEN)
    d.add_edge(a3, merge, source_style=None, target_style=OPEN)
    d.add_edge(merge, done, source_style=None, target_style=OPEN)


PRESETS = [
    ('Blocks with ports', BLOCKS_SOURCE, build_blocks),
    ('Composite nesting', COMPOSITES_SOURCE, build_composites),
    ('State machine', STATE_SOURCE, build_state),
    ('Activity control flow', ACTIVITY_SOURCE, build_activity),
]


# ---------------------------------------------------------------- render

def read_opts():
    doc = js.document
    return {
        'routing': doc.querySelector('#routing').value,
        'node_gap': int(doc.querySelector('#node_gap').value),
        'layer_gap': int(doc.querySelector('#layer_gap').value),
        'preset': int(doc.querySelector('#preset').value),
    }


def render(event=None):
    if _db is None:
        return
    try:
        opts = read_opts()
        if opts['routing'] == 'diagramedges' and _de is None:
            raise RuntimeError("routing='diagramedges' did not load in this browser")
        name, source, build = PRESETS[opts['preset']]
        d = _db.Diagram()
        build(d, opts)
        t0 = time.time()
        svg = d.render_svg(routing=opts['routing'],
                           node_gap=opts['node_gap'],
                           layer_gap=opts['layer_gap'],
                           scale=1.4)
        dt = time.time() - t0
        js.document.querySelector('#figure').innerHTML = svg
        js.document.querySelector('#source').textContent = (
            source.rstrip()
            + "\n\nsvg = d.render_svg(routing='{routing}', "
              "node_gap={node_gap}, layer_gap={layer_gap})".format(**opts)
        )
        status('rendered {0} · {1} chars of SVG · {2} ms · layout = diagramboxes on Pyodide'
               .format(name, len(svg), dt * 1000))
    except Exception as exc:  # keep the page alive, surface the failure
        status('render failed: {0}: {1}'.format(type(exc).__name__, exc), err=True)


# ------------------------------------------------------------- diagramedges

def _enable_diagramedges_option(ver):
    """Un-mute the diagramedges routing option and label it with the version."""
    opt = js.document.querySelector('#routing option[value="diagramedges"]')
    if opt is not None:
        opt.removeAttribute('disabled')
        opt.text = 'diagramedges (pure-Python ELK port, v{0})'.format(ver)

async def load_diagramedges():
    """Pull the pure-Python ELK port into Pyodide; failure just leaves the
    diagramedges option disabled, the other routings keep working."""
    global _de
    try:
        status('fetching diagramedges wheel from PyPI…')
        import micropip
        await micropip.install('diagramedges', deps=False)
        import importlib.metadata as md
        import diagramedges as de
        _de = de
        ver = md.version('diagramedges')
        _enable_diagramedges_option(ver)
        return 'diagramedges v{0} (micropip)'.format(ver)
    except Exception as exc:
        opt = js.document.querySelector('#routing option[value="diagramedges"]')
        if opt is not None:
            opt.text = 'diagramedges — not in this browser ({0})'.format(type(exc).__name__)
        return None


async def load_wheel():
    global _db, _source

    # primary: straight from PyPI (deps=False keeps drawille out of the browser)
    _micropip_err = None
    try:
        status('fetching diagramboxes wheel from PyPI…')
        import micropip
        await micropip.install('diagramboxes', deps=False)
        import importlib.metadata as md
        ver = tuple(int(x) for x in md.version('diagramboxes').split('.')[:3])
        if ver >= MIN_VERSION:
            import diagramboxes as db
            _db, _source = db, 'PyPI wheel v{0} (micropip)'.format(md.version('diagramboxes'))
            de_result = await load_diagramedges()
            if de_result:
                _source = '{0} + {1}'.format(_source, de_result)
            return
        _micropip_err = 'PyPI has v{0}, want ≥ {1}'.format(ver, MIN_VERSION)
    except Exception as exc:
        _micropip_err = '{0}: {1}'.format(type(exc).__name__, exc)
    status('PyPI wheel unavailable ({0}) — trying local dist wheel'.format(_micropip_err))

    # fallback: repo-local build (python -m http.server from the repo root)
    import sys
    from pyodide.http import pyfetch
    for path in WHEEL_FALLBACKS:
        r = await pyfetch(path)
        if r.ok:
            bytes_ = await r.bytes()
            status('writing {0} bytes to /tmp/diagramboxes.whl…'.format(len(bytes_)))
            open('/tmp/diagramboxes.whl', 'wb').write(bytes_)  # Pyodide maps /tmp
            sys.path.insert(0, '/tmp/diagramboxes.whl')
            import diagramboxes as db
            _db, _source = db, 'local wheel {0} (zipimport)'.format(path)
            de_result = await load_diagramedges()
            if de_result:
                _source = '{0} + {1}'.format(_source, de_result)
            return
    raise RuntimeError('no wheel: PyPI failed ({0}) and none of {1} served locally'.format(_micropip_err, WHEEL_FALLBACKS))


async def main():
    if len(js.document.querySelector('#preset').options) == 0:
        for i, (name, _src, _build) in enumerate(PRESETS):
            opt = js.document.createElement('option')
            opt.value, opt.text = str(i), name
            js.document.querySelector('#preset').appendChild(opt)

    doc = js.document
    doc.querySelector('#render').onclick = render
    for ctl in ('#preset', '#routing'):
        doc.querySelector(ctl).onchange = render
    for slider in ('#node_gap', '#layer_gap'):
        doc.querySelector(slider).oninput = render

    try:
        await load_wheel()
        render()
        extra = status_text()
        status('wheels from: {0} · {1}'.format(_source, extra))
    except Exception as exc:
        status('boot failed: {0}: {1}'.format(type(exc).__name__, exc), err=True)


await main()
