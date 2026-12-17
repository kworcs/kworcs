from pathlib import Path

import pytest

from test.scenario import Scenario

# =============================================================
# INITIAL KNOWLEDGEBASE FOLDER STRUCTURE
#
# C1
# ├── C1a
# └── C1b
#
# ACTION: delete knowledgebase_folder A
#
# RESULT
#
# C1
# └── C1a
# C1b
#
# =============================================================

class TestMoveKnowledgebaseFolderUp:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .add_knowledgebase_folder_simple()
            .create_C1ab_documents()
            .add_C1ab_test_wikilinks()
            .assert_knowledgebase_folder_count(3)
        )
        yield

    @pytest.mark.parametrize(
        "knowledgebase_folder_name, expected_logical_path",
        [
            ("C1", "C1"),
            ("C1a", "C1/C1a"),
            ("C1b", "C1/C1b"),
        ]
    )
    def test_initial_state__expected_knowledgebase_folder_logical_path(self, knowledgebase_folder_name, expected_logical_path):
        knowledgebase_folder_id = self.s.app_query.get_knowledgebase_folder_id_from_name(knowledgebase_folder_name)
        self.s.assert_knowledgebase_folder_logical_path(
            knowledgebase_folder_id,
            Path(expected_logical_path)
        )

    def test_act_move_knowledgebase_folder_up(self):
        self.s.move_knowledgebase_folder_up_from_name("C1b")

    def test_total_knowledgebase_folder_count(self):
        self.s.assert_knowledgebase_folder_count(3)

    def test_domain_X_knowledgebase_folder_count(self):
        self.s.assert_knowledgebase_folder_count(3)

    @pytest.mark.parametrize(
        "knowledgebase_folder_name, expected_logical_path",
        [
            ("C1", "C1"),
            ("C1a", "C1/C1a"),
            ("C1b", "C1b"),
        ]
    )
    def test_after_move__expected_knowledgebase_folder_logical_path(self, knowledgebase_folder_name, expected_logical_path):
        knowledgebase_folder_id = self.s.app_query.get_knowledgebase_folder_id_from_name(knowledgebase_folder_name)
        self.s.assert_knowledgebase_folder_logical_path(
            knowledgebase_folder_id,
            Path(expected_logical_path)
        )

    @pytest.mark.parametrize(
        "knowledgebase_folder_name, expected_domain_name, expected_parent_name",
        [
            ("C1", None, None),
            ("C1a", None, "C1"),
            ("C1b", None, None),
        ]
    )
    def test_knowledgebase_folder_domain_ids_parents(self, knowledgebase_folder_name, expected_domain_name, expected_parent_name):
        knowledgebase_folder_id = self.s.app_query.get_knowledgebase_folder_id_from_name(knowledgebase_folder_name)

        expected_domain_id = self.s.app_query.get_domain_id_from_name(expected_domain_name)
        expected_parent_id = self.s.app_query.get_knowledgebase_folder_id_from_name(expected_parent_name)

        actual_domain_id = self.s.app_query.knowledgebase_repo.get_scalar_where_id("projection_id", knowledgebase_folder_id)
        actual_parent_id = self.s.app_query.knowledgebase_repo.get_scalar_where_id("parent_id", knowledgebase_folder_id)

        assert actual_parent_id == expected_parent_id
        assert actual_domain_id == expected_domain_id

        #self.s.assert_knowledgebase_folder_domain_id(knowledgebase_folder_id, expected_domain_id)
        #self.s.assert_knowledgebase_folder_parent_id(domain_id, expected_knowledgebase_folder_parent_id)



    def test_C1a(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/C1/C1a/Reference.md"
        )

    def test_orig_C1b_moved(self):
        assert not self.s.vault_file_exists(
            "Knowledgebase/C1/C1b/Reference.md"
        )

    def test_C1b(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/C1b/Reference.md"
        )

    def test_orig_contents_no_longer_exists(self):
        content = self.s.read_vault_file(
            "Knowledgebase/C1/C1a/Reference.md"
        )
        assert not "[[Knowledgebase/C1/C1b/Reference.md" in content

    def test_wikilinks_updated(self):
        content = self.s.read_vault_file(
            "Knowledgebase/C1/C1a/Reference.md"
        )
        assert "[[Knowledgebase/C1b/Reference.md" in content

