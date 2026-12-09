"""Browser render target (PyScript/Pyodide): the SVG path must work with
drawille absent — AGPL, sdist-only, and excluded from browser builds.
Each test runs a subprocess whose 'drawille' stub raises ImportError."""

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

PRELUDE = """\
import sys
sys.path.insert(0, {stub!r})   # a drawille.py that raises ImportError
sys.path.insert(0, {repo!r})   # repo source
"""


def test_svg_renders_without_drawille(tmp_path):
    (tmp_path / 'drawille.py').write_text(
        "raise ImportError('simulated: drawille absent')\n")
    code = PRELUDE.format(stub=str(tmp_path), repo=str(REPO)) + """\
from diagramboxes import Diagram, FILLED, OPEN

d = Diagram()
a = d.add_node('A', ['block'], attributes=['+ x : int'])
b = d.add_node('B', ['block'], attributes=['+ y : int'])
d.add_edge(a, b, source_style=FILLED, target_style=OPEN, label='flow')
svg = d.render_svg(routing='orthogonal', node_gap=60)
assert '<svg' in svg and 'flow' in svg, svg[:300]
print('svg-ok', len(svg))
"""
    r = subprocess.run([sys.executable, '-c', code],
                       capture_output=True, text=True, cwd=str(REPO))
    assert r.returncode == 0, r.stderr
    assert 'svg-ok' in r.stdout


def test_braille_render_reports_drawille_without_import_error_leak(tmp_path):
    (tmp_path / 'drawille.py').write_text(
        "raise ImportError('simulated: drawille absent')\n")
    code = PRELUDE.format(stub=str(tmp_path), repo=str(REPO)) + """\
from diagramboxes import Diagram

d = Diagram()
d.add_node('A', ['block'])
d.add_node('B', ['block'])
try:
    d.render()
except ImportError as e:
    assert 'braille' in str(e), str(e)
    print('braille-guard-ok')
else:
    raise AssertionError('render() must fail loudly without drawille')
"""
    r = subprocess.run([sys.executable, '-c', code],
                       capture_output=True, text=True, cwd=str(REPO))
    assert r.returncode == 0, r.stderr
    assert 'braille-guard-ok' in r.stdout
