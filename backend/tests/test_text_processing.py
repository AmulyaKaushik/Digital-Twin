from app.services.text_processing import clean_extracted_text, split_text_into_chunks


def test_clean_extracted_text_preserves_paragraph_boundaries() -> None:
    raw_text = "First   paragraph.\nwith line wrap.\n\n\nSecond\t\tparagraph."

    cleaned = clean_extracted_text(raw_text)

    assert cleaned == "First paragraph. with line wrap.\n\nSecond paragraph."


def test_split_text_into_chunks_adds_stable_metadata() -> None:
    text = " ".join([f"Sentence {index}." for index in range(80)])

    chunks = split_text_into_chunks(
        text,
        document_id="document-1",
        target_tokens=40,
        overlap_tokens=10,
    )

    assert len(chunks) > 1
    assert chunks[0].chunk_id == "document-1:0"
    assert chunks[1].chunk_index == 1
    assert chunks[0].text
