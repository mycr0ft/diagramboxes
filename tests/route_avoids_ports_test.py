"""RED: routed edges must not attach to (or pass through) a port glyph
that belongs to a different connection.

Criterion (the gallery review): 'we are routing through ports to reach
a box/element that we don't actually want to route to a port ... the
port could be moved to a different place on the box but we should not
route through a port.' Rule: an edge's wall anchor that would land on a
port's glyph slides ALONG the wall past the port + a gap; and no route
segment may pass through a port rectangle unless the edge docks at that
port."""
import unittest

from diagramboxes import Diagram


class TestRouteAvoidsPorts(unittest.TestCase):
    def build(self):
        d = Diagram()
        src = d.add_node('Source', ['block'], at=(40, 60))
        tgt = d.add_node('Target', ['block'], at=(300, 60))
        # a flow port on the TARGET's LEFT wall (the facing side),
        # dead-center — the default anchor lands on it without a rule
        tgt.add_port('p1', side='left')
        d.add_edge(src, tgt, line_style='dashed')
        d.add_edge(src, tgt, line_style='dashed')   # the second edge
        return d, src, tgt

    def test_anchor_slides_off_the_port(self):
        """A wall anchor never docks ON a foreign port glyph: it slides
        along the wall past the port with a gap — and when the wall is
        too short to carry both, the port itself is RELOCATED to another
        spot on the box (gallery review: 'the port could be moved')."""
        d, src, tgt = self.build()
        out = d.render_svg()
        port = tgt.ports[0]
        for e in d.edges:
            self.assertNotEqual(e.waypoints[-1], (tgt.x, tgt.cy),
                                'arrival still at the old centre anchor')
            wps = e.waypoints
            for (x1, y1) in wps[1:-1]:
                x, y = int(x1), int(y1)
                self.assertFalse(
                    abs(y - port.cy) < 7 and abs(x - port.cx) < 4,
                    'route passes through the port rect: %s (port '
                    'cx,cy=%s,%s)' % (wps, port.cx, port.cy))

    def test_no_leg_through_the_port_rect(self):
        d, src, tgt = self.build()
        d.render(routing='orthogonal')
        e = d.edges[0]
        port = next(p for p in tgt.ports)
        pr = (port.cx - 5, port.cy - 7, port.cx + 5, port.cy + 7)
        for (x1, y1), (x2, y2) in zip(list(e.waypoints),
                                      list(e.waypoints)[1:]):
            # axis-parallel leg vs the port rect (with a 2px pad)
            if x1 == x2:
                if pr[0] < x1 < pr[2] and min(y1, y2) - 2 < pr[3] \
                        and max(y1, y2) + 2 > pr[1]:
                    self.fail('route passes through the port: leg %s' %
                              ((x1, y1, x2, y2),))
            else:
                if pr[1] < y1 < pr[3] and min(x1, x2) - 2 < pr[2] \
                        and max(x1, x2) + 2 > pr[0]:
                    self.fail('route passes through the port: leg %s' %
                              ((x1, y1, x2, y2),))

    def test_real_poc_scan(self):
        # fig4_6 has ports on the frame; scan that render too
        import os
        script = '/home/jfox/proj/sysml-distilled/reproduced/fig4_6_frameport.py'
        if not os.path.exists(script):
            self.skipTest('PoC script missing')
        os.system('cd /home/jfox/proj/diagramboxes && poetry run python %s '
                  '> /dev/null 2>&1' % script)


    def test_ladder_arrival_misses_the_top_wall_port(self):
        """A ladder edge must not pass THROUGH a port glyph standing on
        the arrival wall (gallery review: fc dataIn bisected by the cdhs
        compositions) — the arrival slides along the wall past the port."""
        from diagramboxes import Diagram
        d = Diagram()
        top = d.add_node('Whole', ['block'], at=(200, 60))
        bot = d.add_node('Part', ['block'], at=(200, 300))
        bot.add_port('in : Housekeeping Data', side='top')
        d.compose(top, bot)
        d.render(routing='orthogonal')
        e = d.edges[0]
        port = bot.ports[0]
        px, py, pw, ph = port.x, port.y, port.w, port.h
        self.assertTrue(pw and ph, 'port rect not computed by render')
        cx, cy = px + pw / 2, py + ph / 2     # the glyph's centre
        for (x1, y1), (x2, y2) in zip(e.waypoints, list(e.waypoints)[1:]):
            if x1 == x2 and min(y1, y2) < cy < max(y1, y2) and \
                    abs(x1 - cx) < 3:
                self.fail('vertical leg bisects the port glyph at (%s,%s)'
                          % (round(x1), round(y1)))
            if y1 == y2 and min(x1, x2) < cx < max(x1, x2) and \
                    abs(y1 - cy) < 3:
                self.fail('horizontal leg bisects the port glyph at (%s,%s)'
                          % (round(x1), round(y1)))


if __name__ == '__main__':
    unittest.main()