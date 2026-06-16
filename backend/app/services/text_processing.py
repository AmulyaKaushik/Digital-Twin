import re

from app.schemas.chunks import TextChunk

SENTENCE_PATTERN = re.compile(r"(?<=[.!?])\s+")


def clean_extracted_text(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    paragraphs = []

    for paragraph in re.split(r"\n\s*\n+", normalized):
        cleaned = re.sub(r"[ \t\f\v]+", " ", paragraph)
        cleaned = re.sub(r" *\n *", " ", cleaned).strip()
        if cleaned:
            paragraphs.append(cleaned)

    return "\n\n".join(paragraphs)


def split_text_into_chunks(
    text: str,
    *,
    document_id: str,
    target_tokens: int = 500,
    overlap_tokens: int = 100,
) -> list[TextChunk]:
    tokens = text.split()
    if not tokens:
        return []

    paragraphs = text.split("\n\n")
    sentences = []
    for paragraph in paragraphs:
        paragraph_sentences = [sentence.strip() for sentence in SENTENCE_PATTERN.split(paragraph) if sentence.strip()]
        sentences.extend(paragraph_sentences or [paragraph.strip()])

    chunks: list[str] = []
    current_sentences: list[str] = []
    current_token_count = 0

    for sentence in sentences:
        sentence_token_count = len(sentence.split())

        if current_sentences and current_token_count + sentence_token_count > target_tokens:
            chunks.append(" ".join(current_sentences).strip())
            overlap = _last_tokens(" ".join(current_sentences), overlap_tokens)
            current_sentences = [overlap] if overlap else []
            current_token_count = len(overlap.split()) if overlap else 0

        if sentence_token_count > target_tokens:
            chunks.extend(_split_long_sentence(sentence, target_tokens, overlap_tokens))
            current_sentences = []
            current_token_count = 0
            continue

        current_sentences.append(sentence)
        current_token_count += sentence_token_count

    if current_sentences:
        chunks.append(" ".join(current_sentences).strip())

    return [
        TextChunk(chunk_id=f"{document_id}:{index}", text=chunk, chunk_index=index)
        for index, chunk in enumerate(chunks)
        if chunk
    ]


def _last_tokens(text: str, token_count: int) -> str:
    tokens = text.split()
    return " ".join(tokens[-token_count:])


def _split_long_sentence(sentence: str, target_tokens: int, overlap_tokens: int) -> list[str]:
    words = sentence.split()
    chunks = []
    start = 0
    step = max(target_tokens - overlap_tokens, 1)

    while start < len(words):
        chunk = words[start : start + target_tokens]
        chunks.append(" ".join(chunk))
        start += step

    return chunks
