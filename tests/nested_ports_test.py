"""Port-connected edges between nested siblings route inside the composite.

Repro of the PumpStation defect (2026-12-10): with ``reanchor_nested``
off (the boxes-view interconnection setting), the orthogonal router
anchored in stale coordinates because ``_update_port_positions`` ran
before ``_place_nested_tree`` moved the children into their composite,
and ``_route_clear`` treated the shared composite as a foreign obstacle:
every candidate was rejected and the degenerate Z fallback won, drawing
the pipe off-canvas and touching neither port.  These tests pin the fix:
anchor in the final frame, and treat the *shared* composite interior
(as opposed to a foreign tree) as free routing space.
"""

import pytest

from diagramboxes import Diagram, PORT_W


def _pump_station():
    d = Diagram()
    station = d.add_node('station', ['part'])
    pump = d.add_node('pump', ['part'], parent=station)
    tank = d.add_node('tank', ['part'], parent=station)
    sp = pump.add_port('outflow', side='right')
    tp = tank.add_port('inflow', side='left')
    e = d.add_edge(pump, tank, source_port=sp, target_port=tp, label='pipe')
    d.reanchor_nested = False
    return d, station, pump, tank, e


def _inside(child, parent):
    return (parent.x <= child.x
            and child.x + child.w <= parent.x + parent.w
            and parent.y <= child.y
            and child.y + child.h <= parent.y + parent.h)


def _touching(pt, port, tol=3):
    x, y = pt
    return (port.x - tol <= x <= port.x + port.w + tol
            and port.cy - tol <= y <= port.cy + tol)


def _no_degenerate(wp):
    return all(a != b for a, b in zip(wp, wp[1:]))


class TestNestedPortRoutingOrthogonal:
    def test_endpoints_come_back_on_their_ports_in_the_final_frame(self):
        d, station, pump, tank, e = _pump_station()
        d.layout(routing='orthogonal', margin=8)
        wp = e.waypoints
        assert _no_degenerate(wp), wp
        assert _touching(wp[0], pump.ports[0]), wp
        assert _touching(wp[-1], tank.ports[0]), wp

    def test_route_runs_inside_the_shared_composite(self):
        d, station, pump, tank, e = _pump_station()
        d.layout(routing='orthogonal', margin=8)
        assert _inside(pump, station) and _inside(tank, station)
        pad = PORT_W + 4
        for (x, y) in e.waypoints:
            assert station.x - pad <= x <= station.x + station.w + pad, (x, y)
            assert station.y - pad <= y <= station.y + station.h + pad, (x, y)


class TestSharedCompositeClearance:
    def _placed(self, decoy=False):
        d, station, pump, tank, e = _pump_station()
        station.x, station.y, station.w, station.h = 0, 0, 100, 140
        pump.x, pump.y, pump.w, pump.h = 10, 10, 60, 30
        tank.x, tank.y, tank.w, tank.h = 10, 80, 60, 30
        if decoy:
            dec = d.add_node('decoy', ['part'])
            dec.x, dec.y, dec.w, dec.h = 60, 40, 40, 30
        d._update_port_positions()
        d.reanchor_nested = False
        return d, station, pump, tank, e

    def _vertical_z(self, pump, tank, e):
        """Z-candidate down the corridor between pump, tank and the
        composite's right wall, crossing the composite interior only."""
        src_b = self._boundary(e.source_port)
        tgt_b = self._boundary(e.target_port)
        mid = max(src_b[0], pump.x + pump.w + PORT_W) + 6
        return [src_b, (mid, src_b[1]), (mid, tgt_b[1]), tgt_b]

    @staticmethod
    def _boundary(p):
        if p.side == 'right':
            return (p.x + PORT_W, p.cy)
        return (p.x, p.cy)

    def test_shared_composite_interior_is_free(self):
        d, station, pump, tank, e = self._placed()
        pts = self._vertical_z(pump, tank, e)
        assert d._route_clear(pts, e), 'composite interior wrongly blocked'

    def test_a_foreign_node_in_the_leg_still_blocks(self):
        d, station, pump, tank, e = self._placed(decoy=True)
        pts = self._vertical_z(pump, tank, e)
        assert not d._route_clear(pts, e), 'foreign obstacle not enforced'


class TestNestedPortRoutingDiagramedges:
    def test_ported_sibling_edge_is_re_anchored_in_the_final_frame(self):
        d, station, pump, tank, e = _pump_station()
        pytest.importorskip('diagramedges')
        d.layout(routing='diagramedges', margin=8)
        wp = e.waypoints
        assert _no_degenerate(wp), wp
        assert _touching(wp[0], pump.ports[0]), wp
        assert _touching(wp[-1], tank.ports[0]), wp
        pad = PORT_W + 4
        for (x, y) in wp:
            assert station.x - pad <= x <= station.x + station.w + pad, (x, y)
            assert station.y - pad <= y <= station.y + station.h + pad, (x, y)


def _on_box(pt, node, tol=3):
    x, y = pt
    return (node.x - tol <= x <= node.x + node.w + tol
            and node.y - tol <= y <= node.y + node.h + tol)


class TestPortlessCrossComposite:
    """A bare ``ref`` usage inside a composite linked to a top-level ref.

    Repro of the Powertrain defect (2026-12-11): ``levelSignal`` links
    ``vehicle.fuelLevel`` (nested, portless) to a top-level ref.  Engines
    that route in a flat frame (diagramedges/elk) placed fuelLevel next
    to the composite and routed from there; no post-pass rebuilt the
    route after ``_place_nested_tree`` moved the child, so the line left
    from where fuelLevel *used* to be — empty canvas.  Pin the fix: the
    route must be rebuilt in the final frame.
    """

    @staticmethod
    def _model(routing):
        d = Diagram()
        tm = d.add_node('telematicsUnit', ['ref'])
        vehicle = d.add_node('vehicle', ['part'])
        level = d.add_node('fuelLevel', ['ref'], parent=vehicle)
        e = d.add_edge(level, tm, label='levelSignal')
        d.reanchor_nested = False
        d.layout(routing=routing, margin=8)
        return d, vehicle, level, tm, e

    def test_diagramedges_leaves_the_nested_child(self):
        d, vehicle, level, tm, e = self._model('diagramedges')
        wp = e.waypoints
        assert _no_degenerate(wp), wp
        assert _on_box(wp[0], level), (wp, (level.x, level.y, level.w, level.h))
        assert _on_box(wp[-1], tm), (wp, (tm.x, tm.y, tm.w, tm.h))

    def test_orthogonal_stays_pinned(self):
        d, vehicle, level, tm, e = self._model('orthogonal')
        wp = e.waypoints
        assert _no_degenerate(wp), wp
        assert _on_box(wp[0], level), wp
        assert _on_box(wp[-1], tm), wp
