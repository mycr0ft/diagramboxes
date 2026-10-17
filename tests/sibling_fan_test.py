"""Same-source ladder fan: several compositions leaving one block's
same wall get distinct exits and distinct channel rows (the fig3_1 cdhs
block composes fc x2, mod and tx — identical exits drew a merged bundle
of lines; the book fans them)."""
import unittest

from diagramboxes import Diagram


class TestSiblingFan(unittest.TestCase):
    def _built(self):
        d = Diagram()
        whole = d.add_node('Communications and Data Handling', ['block'],
                           at=(200, 60))
        p1 = d.add_node('Modulator', ['block'], at=(100, 300))
        p2 = d.add_node('Transmitter', ['block'], at=(300, 300))
        p3 = d.add_node('Reserve', ['block'], at=(500, 300))
        d.compose(whole, p1)
        d.compose(whole, p2)
        d.compose(whole, p3)
        d.render(routing='orthogonal')
        return d, whole

    def test_same_source_ladders_exit_at_distinct_points(self):
        d, whole = self._built()
        exits = [tuple(e.waypoints[0]) for e in d.edges]
        self.assertEqual(len(set(exits)), 3,
                         'same-source compositions share one exit: %s'
                         % exits)

    def test_same_source_ladders_run_in_distinct_rows(self):
        d, whole = self._built()
        hys = []
        for e in d.edges:
            for (x1, y1), (x2, y2) in zip(e.waypoints, list(e.waypoints)[1:]):
                if y1 == y2 and abs(x2 - x1) > 20:
                    hys.append(round(y1, 1))
        self.assertEqual(len(set(hys)), 3,
                         'composition horizontals share rows: %s' % hys)


if __name__ == '__main__':
    unittest.main()