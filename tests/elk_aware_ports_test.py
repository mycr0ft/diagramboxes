"""ELK port-awareness: EVERY user Port must exist in the ELK graph —
including ports no edge references — so the engine routes to docking
sites and keeps foreign edges off the port glyphs.

Gallery-review context: fig3_1 marks the EPS with one dataOut port and
the Flight Computer with a dataIn port.  The homegrown renderer draws
them, but the ELK export only minted ELK ports for edges that explicitly
bound source_port/target_port; unreferenced ports never became ELK
graph ports at all.
"""
import unittest

from diagramboxes import Diagram
from diagramboxes.elk import to_elk_json, layout_with_elk


class TestElkAwarePorts(unittest.TestCase):
    def _diagram(self):
        d = Diagram()
        a = d.add_node('Alpha', ['block'], at=None)
        b = d.add_node('Beta', ['block'], at=None)
        # an explicit port pair with NO edge bound to them
        a.add_port('out : ~Housekeeping Data', side='right', direction='out')
        b.add_port('in : Housekeeping Data', side='left', direction='in')
        d.add_edge(a, b)
        return d, a, b

    def test_unbound_user_ports_still_become_elk_ports(self):
        d, a, b = self._diagram()
        graph, id_map = to_elk_json(d)
        kid = {c['id']: c for c in graph['children']}
        self.assertIn('Alpha', kid)
        pids = [p['id'] for p in kid['Alpha'].get('ports', [])]
        self.assertTrue(pids, 'user port never entered the ELK graph')
        sides = [p['properties']['port.side']
                 for p in kid['Alpha'].get('ports', [])]
        self.assertIn('EAST', sides, 'right-side port lost its side')

    def test_unbound_port_site_left_free_by_routed_edge(self):
        d, a, b = self._diagram()
        layout_with_elk(d)
        bport = b.ports[0]
        e = d.edges[0]
        # the routed edge must not pass through the port rect on arrival:
        # its final waypoint is the docking site, which must NOT be the
        # port's rect (a foreign edge never touches a foreign glyph)
        (lx, ly) = e.waypoints[-1]
        through = (abs(ly - bport.cy) < 6 and abs(lx - bport.cx) < 5)
        self.assertFalse(through,
                         'edge docked on the unbound port rect %s,%s'
                         % (bport.cx, bport.cy))

    def test_bound_edge_routes_via_its_ports(self):
        d, a, b = self._diagram()
        d.edges.clear()
        d.add_edge(a, b, source_port=a.ports[0], target_port=b.ports[0],
                   label='hk')
        graph, _ = to_elk_json(d)
        kid = {c['id']: c for c in graph['children']}
        edge = graph['edges'][0]
        apids = {p['id'] for p in kid['Alpha'].get('ports', [])}
        bpids = {p['id'] for p in kid['Beta'].get('ports', [])}
        self.assertTrue(edge['sources'][0] in apids,
                        'source not bound to the Alpha port')
        self.assertTrue(edge['targets'][0] in bpids,
                        'target not bound to the Beta port')
        layout_with_elk(d)
        e = d.edges[0]
        bport = b.ports[0]
        (lx, ly) = e.waypoints[-1]
        self.assertTrue(
            abs(ly - bport.cy) < 8 and abs(lx - bport.cx) < 8,
            'bound edge did not dock at its target port (%s,%s vs %s,%s)'
            % (round(lx, 1), round(ly, 1), bport.cx, bport.cy))


if __name__ == '__main__':
    unittest.main()