"""diagramboxes in the browser: load the wheel into Pyodide, render SVG
in the DOM.  No drawille — braille output is terminal-only."""
import sys

from pyodide.http import pyfetch

WHEEL = '/dist/diagramboxes-0.18.5-py3-none-any.whl'


def status(text):
    import js
    js.document.getElementById('status').textContent = text


async def main():
    status('checkpoint: inside main()')
    resp = await pyfetch(WHEEL)
    status('checkpoint: wheel fetched')
    data = await resp.bytes()
    status('checkpoint: wheel bytes read')
    with open('/tmp/diagramboxes.whl', 'wb') as f:
        f.write(data)
    # a wheel is a zip with the package at its root: importable as-is
    sys.path.insert(0, '/tmp/diagramboxes.whl')

    from diagramboxes import Diagram, OPEN, FILLED
    status('checkpoint: diagramboxes imported')

    d = Diagram()

    ecu = d.add_node('ECU', ['block'],
                     attributes=['+ voltage : float', '+ temp : float'])
    sensor = d.add_node('SensorCluster', ['block'],
                        attributes=['+ calibrate()', '+ read()'])
    actuator = d.add_node('ActuatorDriver', ['block'],
                          attributes=['+ apply()', '- limit()'])

    sns_out = sensor.add_port('out', side='right', offset=0.25, direction='out')
    sns_cfg = sensor.add_port('cfg', side='right', offset=0.75, direction='out')
    act_data = actuator.add_port('data', side='left', offset=0.25, direction='in')
    act_cfg = actuator.add_port('cfg', side='left', offset=0.75, direction='in')

    d.add_edge(ecu, sensor, source_style=FILLED, target_style=OPEN, label='reads')
    d.add_edge(ecu, actuator, source_style=FILLED, target_style=OPEN, label='commands')
    d.add_edge(sensor, actuator, source_port=sns_out, target_port=act_data,
               target_style=OPEN, label='data')
    d.add_edge(sensor, actuator, source_port=sns_cfg, target_port=act_cfg,
               target_style=OPEN, label='config', line_style='dashed')

    svg = d.render_svg(routing='orthogonal', node_gap=60)

    import js
    js.document.getElementById('figure').innerHTML = svg
    status('done: wrote %d chars of SVG' % len(svg))


await main()  # PyScript executes top-level code; it does not call a main fn
