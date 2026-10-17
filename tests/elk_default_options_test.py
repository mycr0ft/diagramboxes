"""The bundled ELK default is BRANDES node placement (sweep 2026-10-17:
BRANDES/KOZEN 0 foreign-port touches on fig3_1 vs SIMPLE's 1)."""
import unittest

from diagramboxes.elk import to_elk_json


class TestElkDefaults(unittest.TestCase):
    def test_defaults(self):
        d = self._tiny()
        graph, _ = to_elk_json(d)
        o = graph['layoutOptions']
        self.assertEqual(o['elk.layered.nodePlacement.strategy'], 'BRANDES')
        self.assertEqual(o['elk.edgeRouting'], 'ORTHOGONAL')
        self.assertEqual(o['elk.algorithm'], 'layered')

    def test_override_still_wins(self):
        d = self._tiny()
        graph, _ = to_elk_json(
            d, options={'elk.layered.nodePlacement.strategy': 'KOZEN'})
        o = graph['layoutOptions']
        self.assertEqual(o['elk.layered.nodePlacement.strategy'], 'KOZEN')

    def _tiny(self):
        from diagramboxes import Diagram
        d = Diagram()
        d.add_node('A', at=None)
        d.add_node('B', at=None)
        d.add_edge(d.nodes[0], d.nodes[1])
        return d


if __name__ == '__main__':
    unittest.main()
