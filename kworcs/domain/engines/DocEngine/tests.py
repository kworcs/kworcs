def test_workbook_adds_heading_on_every_open():

    document = create_workbook()

    manager.open_document(document)

    first_content = read_document(document)

    manager.open_document(document)

    second_content = read_document(document)

    assert count_headings(
        second_content
    ) == count_headings(first_content) + 1

def test_reference_does_not_modify_content_on_open():

    document = create_reference()

    original = read_document(document)

    manager.open_document(document)

    updated = read_document(document)

    assert updated == original

