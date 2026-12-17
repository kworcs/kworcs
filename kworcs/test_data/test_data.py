
def create_dataset_ABC123(use_cases, app_query):

    use_cases.add_domain(None, "A")
    use_cases.add_domain(None, "B")
    use_cases.add_domain(None, "C")
    domain_A = app_query.domain_repo.get_scalar_where("id", "name", "A")
    domain_B = app_query.domain_repo.get_scalar_where("id", "name", "B")
    domain_C = app_query.domain_repo.get_scalar_where("id", "name", "C")
    use_cases.add_task("A1", None, domain_A)
    use_cases.add_task("A2", None, domain_A)
    use_cases.add_task("A3", None, domain_A)


    use_cases.add_task("B1", None, domain_B)
    use_cases.add_task("B2", None, domain_B)
    use_cases.add_task("B3", None, domain_B)

    use_cases.add_task("C1", None, domain_C)
    use_cases.add_task("C2", None, domain_C)
    use_cases.add_task("C3", None, domain_C)
    use_cases.set_selected_domain(domain_A)

    A1 = app_query.get_task_id_from_task_name("A1")
    A2 = app_query.get_task_id_from_task_name("A2")
    A3 = app_query.get_task_id_from_task_name("A3")
    B1 = app_query.get_task_id_from_task_name("B1")
    B2 = app_query.get_task_id_from_task_name("B2")
    B3 = app_query.get_task_id_from_task_name("B3")
    C1 = app_query.get_task_id_from_task_name("C1")
    C2 = app_query.get_task_id_from_task_name("C2")
    C3 = app_query.get_task_id_from_task_name("C3")

    use_cases.create_task_documents(domain_A, A1)
    use_cases.create_task_documents(domain_A, A2)
    use_cases.create_task_documents(domain_A, A3)

    use_cases.create_task_documents(domain_B, B1)
    use_cases.create_task_documents(domain_B, B2)
    use_cases.create_task_documents(domain_B, B3)

    use_cases.create_task_documents(domain_C, C1)
    use_cases.create_task_documents(domain_C, C2)
    use_cases.create_task_documents(domain_C, C3)

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_A,
        document_task_id=A1,
        referenced_domain_id=domain_A,
        referenced_task_id=A2,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_A,
        document_task_id=A2,
        referenced_domain_id=domain_A,
        referenced_task_id=A3,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_A,
        document_task_id=A3,
        referenced_domain_id=domain_B,
        referenced_task_id=B1,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_B,
        document_task_id=B1,
        referenced_domain_id=domain_B,
        referenced_task_id=B2,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_B,
        document_task_id=B2,
        referenced_domain_id=domain_B,
        referenced_task_id=B3,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_B,
        document_task_id=B3,
        referenced_domain_id=domain_C,
        referenced_task_id=C1,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_C,
        document_task_id=C1,
        referenced_domain_id=domain_C,
        referenced_task_id=C2,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_C,
        document_task_id=C2,
        referenced_domain_id=domain_C,
        referenced_task_id=C3,
    )

    use_cases.simple_add_task_wikilink(
        document_domain_id=domain_C,
        document_task_id=C3,
        referenced_domain_id=domain_A,
        referenced_task_id=A1,
    )

    ###################
    # KnowledgebaseFolder Domain A
    ###################
    use_cases.add_knowledgebase_folder(
        name="KB_A1",
        parent_id=None,
    )
    kb_A1 = app_query.get_knowledgebase_folder_id_from_name("KB_A1")

    use_cases.add_knowledgebase_folder(
        name="KB_A1a",
        parent_id=kb_A1,
    )

    use_cases.add_knowledgebase_folder(
        name="KB_A1b",
        parent_id=kb_A1,
    )

    ###################
    # KnowledgebaseFolder Domain B
    ###################
    use_cases.add_knowledgebase_folder(
        name="KB_B1",
        parent_id=None,
    )
    kb_B1 = app_query.get_knowledgebase_folder_id_from_name("KB_B1")

    use_cases.add_knowledgebase_folder(
        name="KB_B1a",
        parent_id=kb_B1,
    )

    use_cases.add_knowledgebase_folder(
        name="KB_B1b",
        parent_id=kb_B1,
    )
    ###################
    # KnowledgebaseFolder Domain C
    ###################
    use_cases.add_knowledgebase_folder(
        name="KB_C1",
        parent_id=None,
    )
    kb_C1 = app_query.get_knowledgebase_folder_id_from_name("KB_C1")

    use_cases.add_knowledgebase_folder(
        name="KB_C1a",
        parent_id=kb_C1,
    )

    use_cases.add_knowledgebase_folder(
        name="KB_C1b",
        parent_id=kb_C1,
    )

    # get the kb folder ids
    kb_A1a = app_query.get_knowledgebase_folder_id_from_name("KB_A1a")
    kb_A1b = app_query.get_knowledgebase_folder_id_from_name("KB_A1b")
    kb_B1a = app_query.get_knowledgebase_folder_id_from_name("KB_B1a")
    kb_B1b = app_query.get_knowledgebase_folder_id_from_name("KB_B1b")
    kb_C1a = app_query.get_knowledgebase_folder_id_from_name("KB_C1a")
    kb_C1b = app_query.get_knowledgebase_folder_id_from_name("KB_C1b")

    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_A1)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_A1a)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_A1b)

    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_B1)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_B1a)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_B1b)

    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_C1)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_C1a)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_C1b)
    # add wikilinks
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_A1,
        referenced_knowledgebase_folder_id=kb_A1a
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_A1a,
        referenced_knowledgebase_folder_id=kb_A1b
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_A1b,
        referenced_knowledgebase_folder_id=kb_B1
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_B1,
        referenced_knowledgebase_folder_id=kb_B1a
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_B1a,
        referenced_knowledgebase_folder_id=kb_B1b
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1b,
        referenced_knowledgebase_folder_id=kb_C1
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1,
        referenced_knowledgebase_folder_id=kb_C1a
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1a,
        referenced_knowledgebase_folder_id=kb_C1b
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1b,
        referenced_knowledgebase_folder_id=kb_A1
    )

def create_dataset_KB_ABC123(use_cases, app_query):

    ###################
    # KnowledgebaseFolder A
    ###################
    use_cases.add_knowledgebase_folder(
        name="KB_A1",
        parent_id=None,
    )
    kb_A1 = app_query.get_knowledgebase_folder_id_from_name("KB_A1")

    use_cases.add_knowledgebase_folder(
        name="KB_A1a",
        parent_id=kb_A1,
    )

    use_cases.add_knowledgebase_folder(
        name="KB_A1b",
        parent_id=kb_A1,
    )

    ###################
    # KnowledgebaseFolder B
    ###################
    use_cases.add_knowledgebase_folder(
        name="KB_B1",
        parent_id=None,
    )
    kb_B1 = app_query.get_knowledgebase_folder_id_from_name("KB_B1")

    use_cases.add_knowledgebase_folder(
        name="KB_B1a",
        parent_id=kb_B1,
    )

    use_cases.add_knowledgebase_folder(
        name="KB_B1b",
        parent_id=kb_B1,
    )
    ###################
    # KnowledgebaseFolder C
    ###################
    use_cases.add_knowledgebase_folder(
        name="KB_C1",
        parent_id=None,
    )
    kb_C1 = app_query.get_knowledgebase_folder_id_from_name("KB_C1")

    use_cases.add_knowledgebase_folder(
        name="KB_C1a",
        parent_id=kb_C1,
    )

    use_cases.add_knowledgebase_folder(
        name="KB_C1b",
        parent_id=kb_C1,
    )

    # get the kb folder ids
    kb_A1a = app_query.get_knowledgebase_folder_id_from_name("KB_A1a")
    kb_A1b = app_query.get_knowledgebase_folder_id_from_name("KB_A1b")
    kb_B1a = app_query.get_knowledgebase_folder_id_from_name("KB_B1a")
    kb_B1b = app_query.get_knowledgebase_folder_id_from_name("KB_B1b")
    kb_C1a = app_query.get_knowledgebase_folder_id_from_name("KB_C1a")
    kb_C1b = app_query.get_knowledgebase_folder_id_from_name("KB_C1b")

    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_A1)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_A1a)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_A1b)

    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_B1)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_B1a)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_B1b)

    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_C1)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_C1a)
    use_cases.test__create_knowledgebase_folder_reference_document(knowledgebase_folder_id=kb_C1b)
    # add wikilinks
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_A1,
        referenced_knowledgebase_folder_id=kb_A1a
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_A1a,
        referenced_knowledgebase_folder_id=kb_A1b
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_A1b,
        referenced_knowledgebase_folder_id=kb_B1
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_B1,
        referenced_knowledgebase_folder_id=kb_B1a
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_B1a,
        referenced_knowledgebase_folder_id=kb_B1b
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1b,
        referenced_knowledgebase_folder_id=kb_C1
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1,
        referenced_knowledgebase_folder_id=kb_C1a
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1a,
        referenced_knowledgebase_folder_id=kb_C1b
    )
    use_cases.simple_add_knowledgebase_reference_wikilink(
        document_knowledgebase_folder_id=kb_C1b,
        referenced_knowledgebase_folder_id=kb_A1
    )