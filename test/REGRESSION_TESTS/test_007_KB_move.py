import pytest

from test.scenario import Scenario

class TestKbFolderMove:
    """
    post conditions of a kb move are the same as a task move
    """
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .dataset_KB_ABC123()

        )
        yield

    def test_orig_folder_KB_A1_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_A1/Reference.md")
    def test_orig_folder_KB_A1a_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_A1/KB_A1a/Reference.md")
    def test_orig_folder_KB_A1b_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_A1/KB_A1b/Reference.md")

    def test_orig_folder_KB_B1_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_B1/Reference.md")
    def test_orig_folder_KB_B1a_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_B1/KB_B1a/Reference.md")
    def test_orig_folder_KB_B1b_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_B1/KB_B1b/Reference.md")

    def test_orig_folder_KB_C1_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_C1/Reference.md")
    def test_orig_folder_KB_C1a_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_C1/KB_C1a/Reference.md")
    def test_orig_folder_KB_C1b_before_move(self):
        self.s.assert_document_exists(f"Knowledgebase/KB_C1/KB_C1b/Reference.md")

    # -------------------------------------------------
    # Regression: moving a KB folder did not synchronize
    # the corresponding vault path.
    #
    # Before:
    #   Knowledgebase/Active/A/A1/Reference.md
    #
    # Move A1 onto root_a.
    #
    # After:
    #   Knowledgebase/A/root_a/A1/Reference.md
    # -------------------------------------------------
    def test_move_kb_folder(self):
        # A/A1 is completed, vault contains Completed/A/A1
        self.s.select_domain("A")

        domain_A_id = self.s.app_query.get_domain_id_from_name("A")
        # create root level task "root_a"
        self.s.add_knowledgebase_folder(
            name="root_a",
            parent_id=None,
        )

        # Now do the set parent id to "move" A1 onto root_a
        a1_id = self.s.app_query.get_knowledgebase_folder_id_from_name("KB_A1")
        root_a = self.s.app_query.get_knowledgebase_folder_id_from_name("root_a")

        self.s.set_knowledgebase_folder_parent_id(
            knowledgebase_folder_ids=[a1_id],
            new_parent_id=root_a
        )

    def test_orig_folder_moved(self):
        # Vault should not contain Active/A/A1
        self.s.assert_not_document_exists(
            f"Knowledgebase/KB_A1/KB_A1/Reference.md"
        )

    def test_moved_folder_correctly(self):
        # Vault should contain Active/A/root_a/A1
        self.s.assert_document_exists(
            f"Knowledgebase/root_a/KB_A1/Reference.md"
        )
