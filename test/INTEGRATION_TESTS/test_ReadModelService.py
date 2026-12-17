import pytest

from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime

#@covers(StartSelectedTimebox)
class TestStartSelectedTimebox:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks_3_projections()
            .select_task("A1")
            .assert_fsm_state("IDLE")
            .assert_timebox_record_count(0)
            .assert_time(utc_datetime(2026, 1, 1, 9, 0))
        )
        yield

    def test_recent_projection_includes_ancestors(self):

        task_hierarchy = self.s.get_projected_task_hierarchy(self.s.ctx.projection_recent_id)
        ids = collect_ids(task_hierarchy)
        # Expected:
        # Root, A, A1, B, B1
        assert ids == [1, 2, 3, 5, 6]

    def test_recent_marks_match_and_path_correctly(self):


        task_hierarchy = self.s.get_projected_task_hierarchy(self.s.ctx.projection_recent_id)

        root = find_node(task_hierarchy, 1)
        a = find_node(task_hierarchy, 2)
        a1 = find_node(task_hierarchy, 3)

        assert root.is_match is False
        assert root.has_match_in_sub_hierarchy is True

        assert a.is_match is False
        assert a.has_match_in_sub_hierarchy is True

        assert a1.is_match is True
        assert a1.has_match_in_sub_hierarchy is True

    def test_backlog_projection_prunes_children(self):
        tree = self.s.get_projected_task_hierarchy(self.s.ctx.projection_backlog_id)

        ids = collect_ids(tree)

        # Only nodes that match backlog (no need for children)
        assert ids == [1, 2, 5]

    def test_done_projection(self):
        task_hierarchy = self.s.get_projected_task_hierarchy(self.s.ctx.projection_done_id)

        ids = collect_ids(task_hierarchy)

        # Root, A, A2, C
        assert ids == [1, 2, 4, 7]

    # def test_all_projection_returns_full_tree(self):
    #     tree = self.s.get_projected_task_tree( "all")
    #
    #     ids = collect_ids(tree)
    #
    #     assert ids == [1, 2, 3, 4, 5, 6, 7]

    def test_no_match_returns_none(self):
        # change all node_types so nothing matches
        for task_id in [1,2,3,4,5,6,7]:
            self.s.set_task_domain(task_id, self.s.ctx.projection_backlog_id)

        task_hierarchy = self.s.get_projected_task_hierarchy(self.s.ctx.projection_recent_id)

        assert task_hierarchy is None

    def test_single_leaf_match(self):
        # Only one deep node matches
        for task_id in [1,2,3,4,5,6,7]:
            self.s.set_task_domain(task_id, self.s.ctx.projection_backlog_id)
        self.s.set_task_domain(6, self.s.ctx.projection_recent_id)

        task_hierarchy = self.s.get_projected_task_hierarchy(self.s.ctx.projection_recent_id)

        ids = collect_ids(task_hierarchy)

        # path to B1 must be preserved
        assert ids == [1, 5, 6]

# -----------------------------
# HELPERS
# -----------------------------

def _collect_ids(node):
    result = [node.id]

    for child in node.children:
        result.extend(_collect_ids(child))

    return result

def collect_ids(roots):
    result = []

    for node in roots:
        result.extend(_collect_ids(node))

    return result

def _find_node(node, target_id):
    if node.id == target_id:
        return node
    for c in node.children:
        result = _find_node(c, target_id)
        if result:
            return result
    return None


def find_node(roots, target_id):
    for node in roots:
        result = _find_node(node, target_id)
        if result is not None:
            return result
    return None