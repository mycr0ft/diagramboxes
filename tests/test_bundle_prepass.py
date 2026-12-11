# SPDX-License-Identifier: MPL-2.0
"""Behavioural tests for the bundle pre-pass (ortho's graph transform, our router).

A group of four or more leaves that each feed one box used to take one rank slot
each, which is how a wide tree reaches thousands of points across.  The pre-pass
collapses the group into one block, lets the router place and route that, then puts
the members back inside it with their lines spliced out through the block gutter.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from diagramboxes.layout import Diagram, Node  # noqa: E402


def _size(node, w, h):
    """Nodes size themselves from their text; the pre-pass only cares about the box."""
    node.w, node.h = w, h
    return node


def _fan_out(n_members=6):
    """One hub and N leaves that each carry a single edge to it."""
    d = Diagram()
    hub = _size(d.add_node('Hub', stereotypes=['part def']), 120, 60)
    leaves = [_size(d.add_node('L%d' % i), 80, 40) for i in range(n_members)]
    for leaf in leaves:
        d.add_edge(leaf, hub)
    return d, hub, leaves


def test_group_of_four_or_more_is_collapsed_into_one_block():
    d, hub, leaves = _fan_out(6)
    blocks = d._bundle_candidates()
    assert len(blocks) == 1, blocks
    _foreign, outgoing, members = blocks[0]
    assert outgoing is True
    assert [m for m, _e in members] == leaves


def test_three_members_are_left_alone():
    d, hub, leaves = _fan_out(3)
    assert d._bundle_candidates() == []


def test_layout_leaves_no_block_behind_and_places_every_member():
    d, hub, leaves = _fan_out(6)
    d.layout(routing='orthogonal')
    assert not any(getattr(n, '_bundle_block', False) for n in d.nodes)
    # every member keeps its own position and is not left stacked on the others
    positions = {(n.x, n.y) for n in leaves}
    assert len(positions) == len(leaves), positions
    for leaf in leaves:
        assert leaf.w > 0 and leaf.h > 0


def test_the_rank_is_narrower_than_one_slot_per_member():
    """The point of the pre-pass: the rank holds one block, not N boxes."""
    d, hub, leaves = _fan_out(6)
    d.layout(routing='orthogonal')
    width = max(n.x + n.w for n in leaves) - min(n.x for n in leaves)
    one_slot_per_member = sum(n.w for n in leaves) + 5 * 30     # widest possible spread
    assert width < one_slot_per_member, (width, one_slot_per_member)


def test_every_edge_still_reaches_its_own_member():
    d, hub, leaves = _fan_out(6)
    d.layout(routing='orthogonal')
    for leaf in leaves:
        edges = [e for e in d.edges if e.source is leaf or e.target is leaf]
        assert len(edges) == 1, leaf.label
        e = edges[0]
        # the route begins (or ends) on the member's own wall, not the hub's
        pts = list(e.waypoints)
        assert pts, leaf.label
        touching = [p for p in (pts[0], pts[-1])
                    if leaf.x - 2 <= p[0] <= leaf.x + leaf.w + 2
                    and leaf.y - 2 <= p[1] <= leaf.y + leaf.h + 2]
        assert touching, (leaf.label, pts)


def test_pinned_groups_are_never_bundled():
    d = Diagram()
    hub = _size(d.add_node('Hub', at=(0, 400)), 120, 60)
    for i in range(6):
        leaf = _size(d.add_node('L%d' % i, at=(i * 100, 0)), 80, 40)
        d.add_edge(leaf, hub)
    assert d._bundle_candidates() == []


def test_the_switch_turns_the_pre_pass_off():
    """`bundle=False` must be the pre-pass-free layout, not a partial one."""
    d, hub, leaves = _fan_out(6)
    d.layout(routing='orthogonal', bundle=False)
    assert d._bundle_candidates(), "the group is still detectable on this diagram"
    # no block was ever created, so the members keep the plain rank placement
    assert not any(n.bundle_block for n in d.nodes)


def test_bundle_mode_is_recorded_per_diagram():
    d, hub, leaves = _fan_out(6)
    d.layout(routing='orthogonal')
    bundled_width = max(n.x + n.w for n in leaves) - min(n.x for n in leaves)
    d2, hub2, leaves2 = _fan_out(6)
    d2.layout(routing='orthogonal', bundle=False)
    plain_width = max(n.x + n.w for n in leaves2) - min(n.x for n in leaves2)
    assert bundled_width < plain_width, (bundled_width, plain_width)


def test_a_final_state_endpoint_does_not_crash_the_candidate_pass():
    """A state machine's ``done`` bullseye is an activity primitive, not a Node.

    It carries no ``bundle_block`` attribute; the candidate pass must treat it
    as a plain (non-bundle) endpoint instead of raising AttributeError —
    exposed by sysmlpy state-machine views that fan several ``then done``
    transitions into one shared bullseye (2026-12-11).
    """
    from diagramboxes.layout import FinalState, Edge

    d = Diagram()
    hub = _size(d.add_node('Machine', stereotypes=['state def']), 120, 60)
    leaves = [_size(d.add_node('S%d' % i), 80, 40) for i in range(5)]
    final = FinalState('final')
    d.activities.append(final)
    for leaf in leaves:
        e = Edge(leaf, final)
        d.edges.append(e)
    groups = d._bundle_candidates()   # must not raise
    # The pass may still collapse the leaves against the bullseye (it is a
    # legal foreign endpoint); the pinned defect is only the AttributeError.
    assert groups and [m for m, _e in groups[0][2]] == leaves
