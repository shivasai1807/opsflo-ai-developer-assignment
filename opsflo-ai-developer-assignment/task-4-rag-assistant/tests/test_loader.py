from document_loader import load_documents


def test_all_documents_load_with_source_names():
    documents = load_documents()

    assert sorted(document.metadata["source"] for document in documents) == [
        "conveyor_belt.txt",
        "electric_motor.txt",
        "hydraulic_pump.txt",
        "safety.txt",
        "sensors.txt",
    ]
    assert all(document.page_content.strip() for document in documents)
