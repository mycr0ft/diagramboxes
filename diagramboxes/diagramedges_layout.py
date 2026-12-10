"""Diagram layout via the ``diagramedges`` package (pure-Python ELK).

Bridges to the Eclipse Layout Kernel (ELK) layered algorithm without any
Node.js or JVM subprocess.  ``diagramedges`` is a pure-Python port of elkjs
(a fork of depetrol's dormant ``pyelk``, now maintained by Jon R. Fox), so the
graph format and result format are identical, and this module reuses the
ELK-JSON conversion (``to_elk_json``) and result-mapping (``apply_elk_result``)
from :mod:`diagramboxes.elk` and only swaps the layout backend.

The pipeline:

1. ``to_elk_json(diagram)``  — converts Diagram -> ELK JSON  (from ``elk.py``)
2. ``ELK().layout(graph)``   — pure-Python layout via diagramedges
3. ``apply_elk_result(...)`` — maps positions/waypoints back (from ``elk.py``)

Requires
--------
pip install diagramedges

Routing-mode note: the canonical routing string is ``'diagramedges'``.
``'pyelk'`` is still accepted as a deprecated alias for the mode the package
inherited (it used to name depetrol's ``pyelk`` package, now superseded by
``diagramedges``).

See also
--------
elk.py        : ELKjs subprocess variant (needs Node.js + ``npm install elkjs``)
sugiyama.py   : pure-Python Sugiyama alternative
layout.py     : homegrown orthogonal router (default)
"""

from diagramboxes.elk import to_elk_json, apply_elk_result


def layout_with_diagramedges(diagram):
    """Full pipeline: convert Diagram -> ELK JSON -> run the engine -> apply results.

    Like :func:`diagramboxes.elk.layout_with_elk` but uses the pure-Python
    ``diagramedges`` package instead of spawning a Node.js subprocess.  No
    external runtime is required: only ``pip install diagramedges``.

    Raises
    ------
    ImportError
        If ``diagramedges`` is not installed.
    """
    try:
        from diagramedges import ELK
    except ImportError as exc:
        raise ImportError(
            "diagramedges is required for routing='diagramedges'.  Install it with:\n"
            "    pip install diagramedges\n"
            "    (or: poetry install --extras diagramedges)"
        ) from exc

    graph, id_map = to_elk_json(diagram)
    result = ELK().layout(graph)
    apply_elk_result(diagram, result, id_map=id_map)
    return diagram


def layout_with_pyelk(diagram):
    """Deprecated alias of :func:`layout_with_diagramedges`.

    Kept so that user code importing the old name keeps working; prefer
    ``layout_with_diagramedges`` (or ``routing='diagramedges'``) in new code.
    """
    return layout_with_diagramedges(diagram)
