"""sysmlpy live playground: parse SysML v2 text, project to a boxes view, render.

Runs under PyScript/Pyodide. Three wheels are pulled from PyPI with micropip:
diagramboxes (deps=False: drawille stays out of the browser), diagramedges
(the pure-Python ELK port), and sysmlpy itself (deps=True: its parser needs
antlr4-python3-runtime, arrow, pint and pyyaml — all pure Python). The model
is parsed to a model tree on the fly and projected to an interconnection
boxes view; layout + edge routing run in the browser.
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
_sysmlpy = None     # resolved sysmlpy module (None if it failed to load)
_source = ''


def status_text():
    return js.document.querySelector('#status').textContent


def status(msg, err=False):
    el = js.document.querySelector('#status')
    el.textContent = msg
    el.classList.toggle('err', err)


# ------------------------------------------------------------------ model text

POWERTRAIN_SOURCE = """\
package VehiclePowertrain {
    item def Fuel;
    port def FuelSupply { out item fuel : Fuel; }
    port def FuelDemand { in item fuel : Fuel; }
    part def FuelTank {
        port supply : FuelSupply;
        attribute capacity : Real;
    }
    part def Engine {
        in port demand : FuelDemand;
        attribute power : Real;
    }
    part vehicle {
        part tank : FuelTank;
        part engine : Engine;
        ref fuelLevel;
        connection feed : FuelLine connect tank.supply to engine.demand;
    }
    ref telematicsUnit;
    connection levelSignal connect vehicle.fuelLevel to telematicsUnit;
}
"""

PUMP_SOURCE = """\
package PumpStation {
    part def Pump {
        port outflow : Flange;
        attribute ratedHead : Real;
    }
    part def Tank {
        port inflow : Flange;
        attribute capacity : Real;
    }
    part station {
        part pump : Pump;
        part tank : Tank;
        connection pipe connect pump.outflow to tank.inflow;
    }
}
"""


def current_model_text():
    return js.document.querySelector('#model').value


# ---------------------------------------------------------------- render

def read_opts():
    doc = js.document
    return {
        'routing': doc.querySelector('#routing').value,
        'preset': int(doc.querySelector('#preset').value),
    }


def render(event=None):
    if _sysmlpy is None:
        return
    from sysmlpy.boxes_view import as_interconnection_view_boxes
    try:
        opts = read_opts()
        if opts['routing'] == 'diagramedges' and _de is None:
            raise RuntimeError("routing='diagramedges' did not load in this browser")
        t0 = time.time()
        d = as_interconnection_view_boxes(current_model_text())
        t_parse = time.time() - t0
        t0 = time.time()
        svg = d.render_svg(routing=opts['routing'], scale=1.6)
        t_layout = time.time() - t0
        js.document.querySelector('#figure').innerHTML = svg
        stats = ('parse {0} ms · layout+svg {1} ms · {2} nodes · {3} edges'
                 .format(int(t_parse * 1000), int(t_layout * 1000),
                         len(d.nodes), len(d.edges)))
        status('rendered · {0} · {1} chars of SVG'.format(stats, len(svg)))
        js.document.querySelector('#stats').textContent = stats
    except Exception as exc:  # keep the page alive, surface the failure
        status('render failed: {0}: {1}'.format(type(exc).__name__, exc), err=True)


# ------------------------------------------------------------- wheel loading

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
        return 'diagramedges v{0} (micropip)'.format(ver)
    except Exception as exc:
        return 'diagramedges failed ({0}: {1})'.format(type(exc).__name__, exc)


DEPENDENCY_CHAIN = [
    'sysmlpy',
    'antlr4-python3-runtime',
    'arrow', 'python-dateutil', 'typing-extensions',
    'pint', 'flexcache', 'flexparser', 'platformdirs',
]


async def load_sysmlpy():
    """sysmlpy + every parser dependency, one explicit deps=False install per
    package. pyyaml is NOT installed here: micropip stalls indefinitely on
    that name (it resolves to the Pyodide-bundled package) and cancelling the
    stalled install wedges the interpreter. sysmlpy's parser path does not
    touch yaml, so the render spike runs without it."""
    global _sysmlpy, _source
    status('fetching sysmlpy + parser deps (one-by-one, deps=False)…')
    import micropip
    for pkg in DEPENDENCY_CHAIN:
        status('installing {0} (deps=False)…'.format(pkg))
        try:
            await micropip.install(pkg, deps=False)
        except Exception as exc:
            status('{0} — {1}: {2}'.format(pkg, type(exc).__name__, exc), err=True)
    import importlib.metadata as md
    import sysmlpy
    from sysmlpy import dfa_cache
    # The ANTLR DFA cache save (pickle of ~1M-deep recursion) overflows the
    # wasm stack and kills the tab at the first parse; disable for this page.
    _dfa_state = dfa_cache.set_dfa_cache(False)
    _sysmlpy = sysmlpy
    _source = 'sysmlpy v{0} (dfa_cache enabled={1})'.format(
        md.version('sysmlpy'), _dfa_state.get('enabled'))


async def load_wheels():
    global _db, _source

    # primary: straight from PyPI (deps=False keeps drawille out of the browser)
    _micropip_err = None
    try:
        status('fetching diagramboxes + diagramedges wheels from PyPI…')
        import micropip
        await micropip.install(['diagramboxes', 'diagramedges'], deps=False)
        import importlib.metadata as md
        ver = tuple(int(x) for x in md.version('diagramboxes').split('.')[:3])
        if ver >= MIN_VERSION:
            import diagramboxes as db
            global _de
            import diagramedges as de
            _db, _de = db, de
            _source = ('PyPI wheel v{0} (micropip) + diagramedges v{1} (micropip)'
                       ).format(md.version('diagramboxes'), md.version('diagramedges'))
            await load_sysmlpy()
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
            if de_result and 'failed' not in de_result:
                pass
            try:
                await load_sysmlpy()
            except Exception:
                pass
            return
    raise RuntimeError('no wheel: PyPI failed ({0}) and none of {1} served locally'.format(_micropip_err, WHEEL_FALLBACKS))


async def main():
    doc = js.document
    doc.querySelector('#render').onclick = render
    doc.querySelector('#routing').onchange = render
    doc.querySelector('#preset').onchange = fill_model
    doc.querySelector('#model').onchange = render

    try:
        await load_wheels()
        fill_model(None)
        render()
        extra = status_text()
        status('wheels from: {0} · {1}'.format(_source, extra))
    except Exception as exc:
        status('boot failed: {0}: {1}'.format(type(exc).__name__, exc), err=True)


def fill_model(event=None):
    i = int(js.document.querySelector('#preset').value)
    src = [POWERTRAIN_SOURCE, PUMP_SOURCE][i]
    js.document.querySelector('#model').value = src
    render()


await main()
